#!/usr/bin/env python3
"""MausHub — lightweight read-only dashboard for OpenMausBot bots' files and activity.
Stack: FastAPI + vanilla JS (Tailwind/marked/highlight.js via CDN). No build step.
Run: maushub.service (systemd user unit) → 0.0.0.0:8790."""
import json, os, re, time, html, zipfile
from pathlib import Path
from fastapi import FastAPI, Query, HTTPException
from fastapi.responses import HTMLResponse, FileResponse

HOME = Path(os.environ.get('MAUSHUB_HOME', str(Path.home())))
OMB = Path(os.environ.get('OMB_HOME', str(HOME / '.openmausbot')))
PORT = int(os.environ.get('MAUSHUB_PORT', '8790'))
PROJECT = Path(__file__).parent

SKIP_DIRS = {'.git', 'node_modules', '__pycache__', '.venv', '.cache', '.lock'}
TEXT_EXT = {'.md', '.txt', '.py', '.sh', '.json', '.yaml', '.yml', '.js', '.ts', '.html',
            '.css', '.csv', '.log', '.ndjson', '.xml', '.toml', '.cfg', '.ini', '.sql',
            '.service', '.conf', '.env.example', '.ps1', '.bat'}
CODE_EXT = {'.py', '.sh', '.js', '.ts', '.json', '.yaml', '.yml', '.html', '.css', '.sql',
            '.csv', '.toml', '.ini', '.cfg', '.conf', '.service', '.ps1', '.bat', '.xml', '.log'}
MAX_TEXT = 512 * 1024          # refuse to inline text beyond this
MAX_WALK = 30000               # total files per bot scan
MAX_TREE_CHILDREN = 400

app = FastAPI(title='ForgeHub')

# ---------- discovery ----------
def load_bots():
    out = []
    try:
        raw = json.load(open(OMB / 'bots.json'))
    except Exception:
        return out
    for b in raw:
        if b.get('hidden'):
            continue
        bid = b.get('id')
        roots, threads = [], []
        main_thread = b.get('threadId')
        if main_thread:
            threads.append(main_thread)
        ws = OMB / 'workspaces' / bid
        if ws.exists():
            roots.append(('workspace', str(ws)))
        tw = OMB / 'task-workspaces' / bid
        if tw.exists():
            roots.append(('task workspaces', str(tw)))
            try:
                threads += [d.name for d in tw.iterdir() if d.is_dir()]
            except OSError:
                pass
        out.append({'id': bid, 'name': b.get('name'), 'title': b.get('title') or '',
                    'roots': roots, 'threads': threads})
    # extra well-known roots, attributed by name
    extras = [('business folder', str(HOME / 'Business'), 'BizBot'),
              ('shared skill library', str(OMB / 'skills-for-all-bots'), None)]
    for label, path, owner in extras:
        if Path(path).exists():
            if owner:
                for bot in out:
                    if bot['name'] == owner:
                        bot['roots'].append((label, path))
            else:
                out.append({'id': 'shared', 'name': 'Shared', 'title': 'shared library',
                            'roots': [(label, path)], 'threads': []})
    return out

BOTS = load_bots()
ALLOWED = [p for bot in BOTS for _, p in bot['roots']]

def guard(path_str):
    real = os.path.realpath(path_str)
    for root in ALLOWED:
        if real == root or real.startswith(root.rstrip('/') + '/'):
            return real
    raise HTTPException(403, 'path outside bot workspaces')

def bot_by_id(bid):
    for b in BOTS:
        if b['id'] == bid:
            return b
    raise HTTPException(404, 'unknown bot')

def owner_bot(path):
    """Which bot owns a given file path (provenance)."""
    try:
        real = os.path.realpath(path)
    except OSError:
        return None
    for b in BOTS:
        for _, root in b['roots']:
            r = os.path.realpath(root)
            if real == r or real.startswith(r.rstrip('/') + '/'):
                return b['name']
    return None

def walk_files(roots):
    n, out = 0, []
    for _, root in roots:
        for dirpath, dirnames, filenames in os.walk(root):
            dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
            for f in filenames:
                fp = os.path.join(dirpath, f)
                try:
                    st = os.stat(fp)
                except OSError:
                    continue
                out.append((fp, st.st_mtime, st.st_size))
                n += 1
                if n > MAX_WALK:
                    return out
    return out

# ---------- docx → html (stdlib, no mammoth) ----------
W_TAG = re.compile(r'<[^>]+>')
def docx_to_html(path):
    try:
        z = zipfile.ZipFile(path)
        xml = z.read('word/document.xml').decode('utf-8', 'replace')
    except Exception as e:
        return f'<p><em>docx read failed: {html.escape(str(e))}</em></p>'
    paras = []
    for p in xml.split('</w:p>'):
        text = W_TAG.sub('', p.replace('<w:br/>', '\n').replace('<w:tab/>', '\t'))
        text = html.escape(text)
        if text.strip():
            style = re.search(r'w:pStyle w:val="Heading(\d)"', p)
            if style:
                lvl = min(int(style.group(1)) + 1, 6)
                paras.append(f'<h{lvl}>{text}</h{lvl}>')
            else:
                paras.append(f'<p>{text}</p>')
    body = '\n'.join(paras) or '<p><em>(empty document)</em></p>'
    return f'<div class="docx-body">{body}</div>'

# ---------- endpoints ----------
@app.get('/health')
def health():
    return {'status': 'ok', 'bots': len(BOTS)}

@app.get('/api/bots')
def api_bots():
    out = []
    for b in BOTS:
        files = walk_files(b['roots'])
        last_file = max((m for _, m, _ in files), default=0)
        last_ev = 0
        for t in b['threads']:
            ev = OMB / 'events' / f'{t}.ndjson'
            if ev.exists():
                last_ev = max(last_ev, ev.stat().st_mtime)
        out.append({'id': b['id'], 'name': b['name'], 'title': b['title'],
                    'file_count': len(files),
                    'last_active': max(last_file, last_ev),
                    'roots': [{'label': l, 'path': p} for l, p in b['roots']]})
    return out

def roots_for(scope):
    if scope == 'all':
        return [r for b in BOTS for r in b['roots']]
    return bot_by_id(scope)['roots']

@app.get('/api/tree')
def api_tree(scope: str = Query('all')):
    def node(path):
        try:
            entries = sorted(os.scandir(path), key=lambda e: (not e.is_dir(), e.name.lower()))
        except OSError:
            return None
        children = []
        for e in entries[:MAX_TREE_CHILDREN]:
            if e.name in SKIP_DIRS or e.name.startswith('.'):
                continue
            if e.is_dir(follow_symlinks=False):
                children.append({'name': e.name, 'path': e.path, 'type': 'dir',
                                 'children': [], 'lazy': True})
            else:
                children.append({'name': e.name, 'path': e.path, 'type': 'file',
                                 'ext': os.path.splitext(e.name)[1].lower()})
        return {'name': os.path.basename(path) or path, 'path': path,
                'type': 'dir', 'children': children}

    roots = []
    for label, p in roots_for(scope):
        n = node(p)
        if n:
            n['name'] = f'{label}: {n["name"]}'
            roots.append(n)
    return roots

@app.get('/api/dir')
def api_dir(path: str = Query(...)):
    real = guard(path)
    if not os.path.isdir(real):
        raise HTTPException(400, 'not a directory')
    return _dir_node(real)

def _dir_node(real):
    try:
        entries = sorted(os.scandir(real), key=lambda e: (not e.is_dir(), e.name.lower()))
    except OSError as e:
        raise HTTPException(400, str(e))
    children = []
    for e in entries[:MAX_TREE_CHILDREN]:
        if e.name in SKIP_DIRS:
            continue
        if e.is_dir(follow_symlinks=False):
            children.append({'name': e.name, 'path': e.path, 'type': 'dir',
                             'children': [], 'lazy': True})
        else:
            try:
                st = e.stat()
            except OSError:
                continue
            children.append({'name': e.name, 'path': e.path, 'type': 'file',
                             'ext': os.path.splitext(e.name)[1].lower(),
                             'size': st.st_size, 'mtime': st.st_mtime})
    return {'name': os.path.basename(real), 'path': real, 'type': 'dir', 'children': children}

@app.get('/api/recent')
def api_recent(scope: str = Query('all'), limit: int = Query(60, le=200)):
    """Recent files with bot attribution: scope 'all' walks bots individually to tag each file."""
    if scope == 'all':
        tagged = []
        for b in BOTS:
            for p, m, s in walk_files(b['roots']):
                tagged.append((p, m, s, b['name']))
        tagged.sort(key=lambda x: -x[1])
        return [{'path': p, 'mtime': m, 'size': s, 'bot': bn} for p, m, s, bn in tagged[:limit]]
    files = walk_files(bot_by_id(scope)['roots'])
    files.sort(key=lambda x: -x[1])
    return [{'path': p, 'mtime': m, 'size': s, 'bot': bot_by_id(scope)['name']}
            for p, m, s in files[:limit]]

@app.get('/api/overview')
def api_overview():
    """Homepage stats: per-bot today counts + status derived from event recency."""
    day_ago = time.time() - 86400
    out = []
    for b in BOTS:
        if b['id'] == 'shared':
            continue
        files = walk_files(b['roots'])
        today = [m for _, m, _ in files if m > day_ago]
        last_ev = 0
        turns_today = 0
        for t in b['threads']:
            f = OMB / 'events' / f'{t}.ndjson'
            if not f.exists():
                continue
            last_ev = max(last_ev, f.stat().st_mtime)
            try:
                for line in f.read_text(errors='replace').splitlines():
                    if '"turn.completed"' in line and '"2026' in line:
                        try:
                            ev = json.loads(line)
                        except Exception:
                            continue
                        ts = ev.get('createdAt') or ''
                        t_iso = ts[:19]
                        try:
                            if time.mktime(time.strptime(t_iso, '%Y-%m-%dT%H:%M:%S')) > day_ago:
                                turns_today += 1
                        except ValueError:
                            pass
            except OSError:
                pass
        last_active = max(max((m for _, m, _ in files), default=0), last_ev)
        status = 'active' if time.time() - last_active < 1800 else ('recent' if time.time() - last_active < 86400 else 'idle')
        out.append({'id': b['id'], 'name': b['name'], 'title': b['title'],
                    'file_count': len(files), 'today': len(today),
                    'turns_today': turns_today, 'last_active': last_active,
                    'status': status})
    out.sort(key=lambda x: -x['last_active'])
    return out

@app.get('/api/file')
def api_file(path: str = Query(...)):
    real = guard(path)
    if not os.path.isfile(real):
        raise HTTPException(404, 'not a file')
    ext = os.path.splitext(real)[1].lower()
    st = os.stat(real)
    meta = {'path': real, 'name': os.path.basename(real), 'size': st.st_size,
            'mtime': st.st_mtime, 'ext': ext, 'bot': owner_bot(real)}
    if ext == '.docx':
        return {**meta, 'kind': 'docx', 'html': docx_to_html(real)}
    if ext == '.pdf':
        return FileResponse(real, media_type='application/pdf')
    if ext in {'.png', '.jpg', '.jpeg', '.webp', '.gif', '.svg', '.ico'}:
        return FileResponse(real)
    if ext in TEXT_EXT and st.st_size <= MAX_TEXT:
        content = open(real, 'r', errors='replace').read()
        return {**meta, 'kind': 'markdown' if ext in ('.md',) else 'text',
                'code': ext in CODE_EXT, 'content': content}
    return {**meta, 'kind': 'binary'}

@app.get('/api/raw')
def api_raw(path: str = Query(...)):
    """Raw file download (any type) — FileResponse(filename=…) sets attachment disposition."""
    real = guard(path)
    if not os.path.isfile(real):
        raise HTTPException(404, 'not a file')
    return FileResponse(real, filename=os.path.basename(real))

@app.get('/api/search')
def api_search(q: str = Query(..., min_length=2), scope: str = Query('all')):
    ql = q.lower()
    results = []
    for p, m, s in walk_files(roots_for(scope)):
        name_hit = ql in os.path.basename(p).lower()
        snippet, line_no = None, None
        ext = os.path.splitext(p)[1].lower()
        if not name_hit and ext in TEXT_EXT and s <= MAX_TEXT:
            try:
                for i, line in enumerate(open(p, errors='replace'), 1):
                    if ql in line.lower():
                        snippet = line.strip()[:160]
                        line_no = i
                        break
            except OSError:
                continue
        if name_hit or snippet:
            results.append({'path': p, 'name_hit': name_hit, 'mtime': m,
                            'line': line_no, 'snippet': snippet,
                            'bot': owner_bot(p)})
            if len(results) >= 80:
                break
    return results

@app.get('/api/activity')
def api_activity(scope: str = Query('all'), limit: int = Query(80, le=300)):
    threads = []
    if scope == 'all':
        for b in BOTS:
            for t in b['threads']:
                threads.append((b['name'], t))
    else:
        b = bot_by_id(scope)
        threads = [(b['name'], t) for t in b['threads']]
    items = []
    for bot_name, t in threads:
        f = OMB / 'events' / f'{t}.ndjson'
        if not f.exists():
            continue
        try:
            lines = f.read_text(errors='replace').strip().splitlines()[-400:]
        except OSError:
            continue
        for line in lines:
            try:
                ev = json.loads(line)
            except Exception:
                continue
            et = ev.get('type')
            if et == 'item.completed' and ev.get('itemType') in ('assistant_text', 'user_text'):
                txt = (ev.get('text') or '').strip()
                if txt:
                    items.append({'bot': bot_name, 'thread': t, 'ts': ev.get('createdAt'),
                                  'kind': ev['itemType'], 'text': txt[:240]})
            elif et == 'turn.completed':
                items.append({'bot': bot_name, 'thread': t, 'ts': ev.get('createdAt'),
                              'kind': 'turn', 'text': ('completed' if ev.get('ok') else 'failed')})
    items.sort(key=lambda x: x.get('ts') or '', reverse=True)
    return items[:limit]

@app.get('/', response_class=HTMLResponse)
def index():
    return (PROJECT / 'index.html').read_text()

if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host='0.0.0.0', port=PORT, log_level='warning')
