# hermes-bot-dashboard (deployed on forge as ForgeHub) — reusable multi-agent file & activity visualiser

A lightweight, read-only web dashboard for OpenMausBot deployments: browse every
bot's workspace, task workspaces and files, preview documents, search content,
and read a live activity feed from the event logs. Built for a low-power
always-on host (no Node, no build step).

## Stack
- Backend: Python 3 + FastAPI + uvicorn (single `app.py`)
- Frontend: single `index.html`, Tailwind CSS + marked.js + highlight.js via CDN
- docx preview via a stdlib zipfile/XML extractor (no mammoth needed)
- Everything read-only, all file paths guarded to the bot workspaces

## What it shows
- **Home**: today's stats, per-agent status cards (active/recent/idle from event
  recency), and a timeline of latest changes with bot attribution
- **Files**: lazy folder tree per bot (system dirs like `skills/`, `.claude/`
  grouped and collapsed by default), previewer for Markdown, code (line numbers
  + copy), docx, PDF (native embed) and images
- **Activity**: recent turns and messages per bot, parsed from `~/.openmausbot/events/*.ndjson`
- **Search**: filename + content search across all workspaces
- Mobile-first: bottom navigation, collapsible panels; responsive up to desktop
  three-pane

## Configuration (env vars)
- `OMB_HOME` — OpenMausBot data dir (default `~/.openmausbot`)
- `MAUSHUB_HOME` — home base for the data dir default (default `$HOME`)
- `MAUSHUB_PORT` — listen port (default `8790`)

## Run
```bash
python app.py            # needs fastapi + uvicorn in the interpreter's env
# or via systemd user unit; deploy notes in the forge mausbot skill
```

## Access (forge deployment, 1 Dec 2026)
- Tailnet HTTPS (memorable, no IP): `https://forge-laptop.tail3e3e87.ts.net/maushub`
  (via `tailscale serve --set-path /maushub http://127.0.0.1:8790`)
- Direct: `http://100.83.185.5:8790` (tailnet) or `http://192.168.55.111:8790` (LAN)
- Health: `/health`

Security: bind is 0.0.0.0 (LAN + tailnet reachable), unauthenticated but strictly
read-only and path-guarded. For tailnet-only binding, set the host in `app.py`
or front it with `tailscale serve`.
