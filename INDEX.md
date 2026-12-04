# Index — What's Curated Here & the Front Burner

> The map of this repo plus the standing checklist of things worth attention. Skim this
> when returning to the repo; refresh the Front Burner when priorities shift.
> Last reviewed: 2026-12-03.

## Content map

### Local AI development — the active hub

| Where | What |
|---|---|
| `local-llm/` | llama.cpp serving toolkit on this PC (Windows/Vulkan): install guide, model table (Qwen3-14B, Gemma4-12B, Qwen3.6-35B MoE), one-click `.bat` scripts, LAN/API serving on :8033 |
| `local-llm/hardware-targets.md` | Rig reality, VRAM-tier table, upgrade ladder (floor = used 3090 → ideal = 2× RTX PRO 6000 192 GB), what *not* to buy |
| `local-llm/cloud-gpu-options.md` | Rent CUDA instead of buying it: Kaggle (free ~30 GPU-h/wk), RunPod, vast.ai, Colab — mapped to our blocked experiments |
| `local-llm/experiments.md` | Measured-results log + open experiment ideas |
| `sources/videos/` | Canonical deep captures from local-AI creators (Codacus ×2 so far) — see its README for the captured→distilled lifecycle |
| `playbooks/local-llm-amd-rdna2.md` | AMD RDNA2-specific local-LLM playbook |

### Build foundation — how we build software

| Where | What |
|---|---|
| `foundation/stacks/` | Preferred stacks (Next.js, Laravel+Vue, other) + decision tree |
| `foundation/tools/` | Approved tools (MCP servers, security scanning, AI pentesting agents) |
| `foundation/scaffolds/` | Project-init template/checklist |
| `foundation/conventions/` | Security, philosophy, coding conventions |

### UI/UX audit skill suite (installed 2026-10-30)

| Where | What |
|---|---|
| `uiux/README.md` | Implementation doc: the 7-skill mastepanoski audit bundle (Nielsen / Don Norman / cognitive walkthrough / IA / UI review / UX rethink / WCAG) + rejected-repo rationale (uxuiprinciples unlicensed+paywalled, sergek out-of-scope, arvindand reference-only — its SKILL.md carries a live hooks.Stop block, stripped in the vendored copy); install map (Claude Code / ZCode `~/.agents` / openclaude), source pin `ac30238` |
| `uiux/skills/ux/` | Canonical vendored copy: the single `ux` skill (router + 7 absorbed modes — mastepanoski/claude-skills @ `ac30238`, MIT) |

### Jev — decision-model layer (installed 2026-10-28)

| Where | What |
|---|---|
| `jev/README.md` | Implementation doc: what Jev (TypeSafe decision model) is, what each of the 14 skills is used for, install map (Claude Code / ZCode / Claude Desktop / `jg` + `jev` CLIs), auth, update/uninstall |
| `jev/skills/` | Canonical vendored copies: 13 `jev-*` skills (hermes-jev-skills `8316358`) + `jevgrep` (jevgrep `9971e04`) |
| `jev/claude-code/` | Lane subagents (`jev-lane-small/medium/high/escalate`) + managed CLAUDE.md block |
| `jev/claude-desktop/` | `jev-skills.zip` upload bundle + INSTALL steps |
| `AGENT.md` | Agent-facing rules: when to use `jg` repo search, browser/computer step-picking, triage, lane routing |

### Playbooks & principles — how-we-do-X recipes

| Where | What |
|---|---|
| `playbooks/selfhosted-gha-runners.md` | Per-repo self-hosted GHA runners on ja VPS via Dokploy (canonical infra: `selfhosted-runner` repo) |
| `playbooks/meetstream-voice-bridge.md` | Live meeting voice-agent bridge on cih (MeetStream WS ↔ VAD/STT/LLM/TTS) — wire protocol, fresh-VPS runbook, provider stack, T1–T6 evidence (canonical repo: `meetstream-voice-bridge`; realtime-stack swap research in its `docs/REALTIME-STACK-RESEARCH.md`) |
| `playbooks/repo-self-documentation-checklist.md` | Checklist for keeping repos self-documenting |
| `principles/narrate-record-generate.md` | Narrate → record → generate working principle |

### Harvest list — reusable bits still living in project repos

When a repo produces a hook, skill, script, config pattern, or gate that would work
across repos or agents, vendor/document it here. Open candidates:

- **credential-guard hook** (blocks agents writing into `~/.secrets`) — global AGENTS.md / agent settings
- **min-release-age supply-chain config** (`.npmrc` / `bunfig.toml` patterns) — global AGENTS.md + project repos → belongs in `foundation/conventions/security.md`
- **design-token linter** — LANStreamer CI check
- **pressure-checklist gate + enforce-PRs-on-main** — LANStreamer / devops practices
- **append-only versioning rule** — devops practices schema

2026-12-03, meetstream-voice-bridge — harvested into `playbooks/meetstream-voice-bridge.md`
(runbook + wire protocol + provider-swappability pattern + Silero/bare-array/restart gotchas).
Still in-repo candidates: `scripts/push.sh` git-archive deploy pattern; PEP 723 uv CLI with
absolute-shebang for non-interactive ssh.

2026-11-07, dotunroy-blog (headless WP → CF Pages migration) — candidates:
- **wsrv.nl image loader** (`src/lib/wsrv-loader.ts` + `next.config` loader wiring) — free next/image optimization for static-export sites; drop-in
- **strip-router-data script** (`scripts/strip-router-data.mjs` + `build:deploy`) — keeps Next static exports under Cloudflare Pages' 20,000-file cap; router degrades to MPA nav cleanly
- **WP deploy-hook + CORS mu-plugins** (`infra/wp-mu-plugins/`) — publish→rebuild webhook and origin-CORS with late-override for legacy `.htaccess` header fights
- **resilient SSG build-fetch pattern** (`src/lib/wp/client.ts`) — disk-shared warm cache across forked build workers, cursor pagination under `first:100` caps, retry+backoff+pacing for 503-prone shared hosts, per-build cache-bust stamps vs stale edge caches
- **CF Pages 20k/2-build-worker/preset-reset gotchas** — `docs/developer-guide.md` §5 incident log; worth distilling into a cloudflare-pages playbook note

2026-10-30: UI/UX audit suite harvested direct from upstream (mastepanoski/claude-skills); same evening consolidated into ONE `ux` router skill (7 modes absorbed, originals removed from live skill dirs) — see `uiux/README.md`.

Already harvested here: `security-audit` + `benchmark-practices` skills, incident-log
system (`.claude/`), Jev skills (`jev/skills/`).

### Knowledge pipeline (convention)

Radar (perishable: releases, shorts) → **Google Keep**, never the repo. An item is
promoted to a repo only when (a) actionable for a project → one line in that project's
docs, or (b) deep-dived → a capture in `sources/videos/`. Deep notes are canonical here;
project repos (ls2 etc.) keep thin pointers + project-specific takeaways.

### Root docs

`README.md` (vision/structure) · `AGENT.md` (agent working notes) · `IDEAS.md` (strategy) · `QUICKSTART.md` ·
`Role-Modelname-...csv` (model picks) · `docs/` (legacy) · `.claude/` (agent skills)

### Empty by design (fill when needed)

`evaluators/` · `mcp/` · `schemas/` · `sources/{articles,notes,threads}`

---

## Front burner

- [ ] **Benchmark the current rig** — fill the backfill table in `local-llm/experiments.md` (t/s for the 3 scripted models; `--n-cpu-moe` sweep on the 35B; KV-cache `q8_0` vs `q4_0` max-context)
- [ ] **First cloud-GPU session** — Kaggle notebook (free): Whistle STT vs whisper-base, or KittenTTS 2 / Phonon-2; RunPod if a ComfyUI/Flux trial
- [ ] **Micro-turn LoRA attempt** — Codacus recipe fits Kaggle's weekly quota; script lives in the capture at `sources/videos/2026-10-14-codacus-microturn-full-duplex-voice-ai.md`
- [ ] **Harvest the reuse list** — credential-guard hook + min-release-age configs first (see Harvest list above)
- [ ] **Keep watching** Codacus + theAIsearch — radar in Keep; promote via the pipeline above
- [ ] **Hardware gate** — no GPU purchase until a project demands *daily* CUDA or 24/7 big-model serving; rent first (`cloud-gpu-options.md`)

*Review cadence: glance when opening the repo; full refresh monthly or after any capture lands.*
- scripts/hermes-bot-dashboard/ — hermes-bot-dashboard (ForgeHub on forge): reusable read-only OpenMausBot visualiser (FastAPI + single-page frontend, env-configurable OMB_HOME/PORT); deployed on forge at ts.net/maushub, built 1 Dec 2026
