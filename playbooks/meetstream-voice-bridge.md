# Playbook — Live meeting voice agent bridge (meetstream-voice-bridge)

**Canonical repo:** `C:\Users\Username\Documents\github\meetstream-voice-bridge` → deployed to
cih VPS (`~/projects/meetstream-voice-bridge`, no git on the box — `scripts/push.sh` is
`git archive HEAD | ssh tar`). Full evidence + ops detail lives in that repo's
`docs/REPORT.md`; this playbook records the reusable decisions.

## What & why

- A meeting bot that *speaks*: MeetStream bots join Zoom/Meet/Teams calls and stream
  48 kHz PCM16 over one WebSocket; the bridge runs VAD → STT → wake gate → LLM → TTS and
  speaks back over a second WebSocket. Wake-word gated ("Ray", "Maus"), barge-in aware.
- Two consumers from one bridge: Ray (Hermes on the VPS, via a patched `meetstream`
  plugin hitting loopback endpoints) and MausBot (forge laptop, via a token-authed
  `/api/*` proxy — **the MeetStream API key never leaves the VPS**).
- Provider chain is env-var swappable (BYO-keys): Groq STT → z.ai glm-5.3-flash →
  DeepSeek fallback → ElevenLabs `eleven_flash_v2_5`. Silero VAD is free/open source on
  CPU. MeetStream is the only paid part (~$0.35/h per bot) — and T1 proves the whole
  voice loop runs with zero bots, so demos are free.

## Architecture

```
MeetStream bot ──wss /ws/audio-in (0x01 frames)──► FastAPI bridge (cih :8788)
                ◄─wss /ws/control (JSON cmds)────   VAD→STT→wake gate→LLM→TTS
Hermes Ray (cih) ──loopback /api/* + plugin patch──┘
maus-meet CLI (forge) ──https /api/* (x-bridge-token)──► Traefik (ja) ──► cih :8788
```

- Sessions keyed by `bot_id`; either socket may connect first; teardown only when both
  are gone. `resume_audio` before every spoken turn; `sendaudio` paced at 0.8× chunk
  duration; `interrupt` aborts within one 100 ms chunk.
- Hermes-side plugin patch (`plugin-patch/` in the repo) adds loopback use + a post-call
  webhook → chat loop; backups kept as `*.pre-voice-20261201`.

## MeetStream wire protocol (the part docs hide)

- Audio frame (binary): `0x01 | u16LE sid_len | speaker_id | u16LE sname_len |
  speaker_name | PCM16 48 kHz mono`. `0x04` frames exist too — branch on `byte[0]`,
  resample **per frame** from `frame.sample_rate`/`frame.channels`.
- Control commands (JSON): `sendaudio` (b64 pcm, 48 kHz, 100 ms chunks),
  `interrupt`, `resume_audio` (fresh uuid), `sendmsg` (chat).
- Transcript/chats API returns **bare JSON arrays** (sometimes `{"message": [...]}`) —
  normalize before `.get()`.
- WS keepalive: uvicorn pings every 20 s (Traefik/Cloudflare otherwise cut idle sockets).

## Fresh-VPS runbook

1. Repo + venv: `git archive` push, then `python -m venv .venv` and **CPU-only torch**
   (`pip install torch --index-url https://download.pytorch.org/whl/cpu`), silero-vad,
   scipy, fastapi, uvicorn, httpx.
2. systemd **user** unit with `EnvironmentFile=%h/.hermes/.env` (keys arrive with the
   Hermes env, not in the repo). Restart:
   `XDG_RUNTIME_DIR=/run/user/$(id -u) systemctl --user restart meetstream-voice-bridge`.
3. Token: bridge generates `bridge_token` (600) at first start; rotate with
   `head -c 32 /dev/urandom | xxd -p`.
4. Traefik file-provider yml on the ja box routing the public hostname → cih:8788, and
   a ufw rule allowing the docker bridge (`172.17.0.1 8788/tcp ALLOW 172.16.0.0/12`).
5. Patch the Hermes meetstream plugin and restart that gateway (plugin/skill changes are
   startup-read; `MEETSTREAM_ALLOWED_USERS` edits in `.env` are per-turn-live, no restart —
   team/guest allowlist design: the bridge repo's `docs/ALLOWLIST.md`).
6. Laptop client: PEP 723 `uv` script (httpx only — no torch on laptops). Gotcha: non-
   interactive ssh PATH lacks `~/.local/bin`, so the shebang pins the absolute uv path.
   Fleet skill in `~/.hermes/skills/productivity/` + gateway restart to load it.

## Env vars

| Var | Role |
|---|---|
| `MEETSTREAM_API_KEY` | bots create/remove/status (VPS only) |
| `ZAI_API_KEY` (+ `BRIDGE_LLM_MODEL=glm-5.3-flash`) | primary LLM |
| `DEEPSEEK_API_KEY` | LLM fallback |
| `STT_API_KEY` / `STT_BASE_URL` | Groq whisper-large-v3-turbo, OpenAI-compatible |
| `ELEVENLABS_API_KEY` / voice id | TTS flash_v2_5 |
| `BRIDGE_TOKEN` (or token file) | auth for /api + both WS routes |
| `BRIDGE_PUBLIC_BASE` | https base embedded in bot join payloads |

## Cost model (measured 2026-12)

Bot ~$0.35/h + tokens. STT Groq ~$0.04/h (daily free tier), LLM flash-tier pennies,
TTS 0.5 credits/char (~10k free credits/mo ≈ 10 min speech). Zero-bot mode (T1) costs
nothing but the tokens — the demo path. Pitch-ready cost inputs are stored with BizBot on
forge (`~/.openmausbot/workspaces/d1752d76-…/memory/payments.md`; source in the bridge repo
`deploy/bizbot-payments.md`).

**Swap-path research (2026-12):** hosted speech-to-speech APIs, self-host S2S models, and
LiveKit priced and fit-ranked in the bridge repo's `docs/REALTIME-STACK-RESEARCH.md` —
verdict: no hosted S2S beats the pipeline on listening-dominated cost (Gemini Live =
parity, 15-min sessions); realistic swap target is TTS only; single-exe future =
Sophon-Realtime 4B (Apache-2.0, OpenAI-Realtime-compatible) on the 24 GB floor-tier GPU.

## Test suite (T1–T6)

T1 local e2e voice loop (PASS 3.66 s, budget 2.0 s — LLM dominates) · T2 public TLS +
token probe (PASS) · T3 provider smoke (PASS: STT 197–263 ms, TTS 336 ms, LLM ~1.5 s) ·
T4 webhook chat loop (PASS) · T5 laptop dry run (PASS: 0.44 s / 39.5 MB CLI, live
transcript, wss ack) · T6 live human meeting (pending). 45 unit tests on mocked
providers cover the contracts. Adversarial verification PASS; its one MAJOR —
a single corrupt PCM frame closed the audio loop (deaf bot) — became a per-frame
drop + 1008-clean handshake hardening.

## Findings that bit us

1. Silero VAD wants a **float32 array at int16 scale** — raw bytes TypeError, /32768
   normalization gives erratic probabilities.
2. VAD closes utterances on **≥640 ms of actual silence** — TTS-generated test audio
   needs trailing silence appended, and fixed-stride replays need uniform frame lengths.
3. MeetStream's transcript endpoint returns bare arrays (500s if you assume dicts).
4. Allowlist + skills are startup-read — edit then restart the gateway.
5. z.ai is the latency bottleneck (~1.5 s); flash model applied, DeepSeek is the next
   lever if 2.0 s matters.
