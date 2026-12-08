# Local LLM — AMD RDNA2 Playbook

**GPU:** AMD Radeon RX 6800 XT — 16 GB VRAM (RDNA2)  
**CPU:** AMD Ryzen 7 5800X — 8 cores / 16 threads (Zen 3)  
**RAM:** 80 GB (2x 32 GB + 2x 8 GB, 3200 MT/s, four slots full)  
**Runtime:** llama.cpp (Vulkan backend, WinGet) — no ROCm, no Docker needed  
**Updated:** 2026-12-08  
**Status:** Verified ✓ — Vulkan present, binary installed; **no model files currently on disk**, see Models below

---

## Binary

Already installed via WinGet — Vulkan-capable (v9310):

```
C:\Users\Username\AppData\Local\Microsoft\WinGet\Packages\ggml.llamacpp_Microsoft.Winget.Source_8wekyb3d8bbwe\llama-server.exe
```

Shortcut path — add to PATH or use the script at `scripts/start-llama-server.bat`.

**Do not use Docker for AMD GPU on Windows.** `--gpus all` is NVIDIA-only. Vulkan runs natively on Windows without ROCm.

---

## Models

### Model A — Already downloaded (use now)

**Qwen3-14B Q4_K_M**  
Path: `C:\Users\Username\.cache\huggingface\hub\models--Qwen--Qwen3-14B-GGUF\snapshots\530227a7d994db8eca5ab5ced2fb692b614357fd\Qwen3-14B-Q4_K_M.gguf`  
VRAM: ~9 GB — full GPU inference, no tricks needed  
Speed: ~40-60 tok/s estimated

### Model B — MoE (download when ready)

**Qwen3-30B-A3B Q4_K_M** (35B total params, 3B active per token)  
HuggingFace: `bartowski/Qwen3-30B-A3B-GGUF` or `Qwen/Qwen3-30B-A3B-GGUF`  
Download: ~20 GB  
VRAM: ~5-6 GB for attention layers; experts in RAM (80 GB RAM covers this with ~60 GB to spare)  
Speed: ~35-50 tok/s estimated (vs video's 17 tok/s on 6 GB GTX 1060)

```bash
# Download (run in PowerShell or Git Bash)
pip install huggingface_hub
huggingface-cli download bartowski/Qwen3-30B-A3B-GGUF \
  --include "Qwen3-30B-A3B-Q4_K_M.gguf" \
  --local-dir "C:\Users\Username\models"
```

### Why MoE for security research

The 30B-A3B thinks in longer chains than 14B — better for multi-step reasoning (exploit analysis, CTF, protocol reversal, code audits). Running locally means no cloud provider logging your queries. No specific "hacker model" exists; capability = reasoning depth, and the MoE wins on complex tasks.

---

## Run Commands

### 14B — Simple (works now)

```bat
llama-server.exe ^
  --model "C:\Users\Username\.cache\huggingface\hub\models--Qwen--Qwen3-14B-GGUF\snapshots\530227a7d994db8eca5ab5ced2fb692b614357fd\Qwen3-14B-Q4_K_M.gguf" ^
  --host 0.0.0.0 ^
  --port 8033 ^
  -ngl 99 ^
  --ctx-size 32768
```

### 30B MoE — Full trick stack (after download)

```bat
llama-server.exe ^
  --model "C:\Users\Username\models\Qwen3-30B-A3B-Q4_K_M.gguf" ^
  --host 0.0.0.0 ^
  --port 8033 ^
  -ngl 999 ^
  --n-cpu-moe 12 ^
  --no-mmap ^
  --mlock ^
  --cache-type-k q8_0 ^
  --cache-type-v q8_0 ^
  --ctx-size 131072
```

**Flag explanations:**
- `-ngl 999` — all layers to GPU (attention etc; experts redirected by `--n-cpu-moe`)
- `--n-cpu-moe 12` — put 12 expert layers in RAM instead of VRAM; tune this up/down to balance speed vs context
- `--no-mmap` — load full 20 GB into RAM upfront (80 GB RAM handles this fine); eliminates disk reads mid-inference
- `--mlock` — pins RAM so OS never pages experts to disk; required for stable multi-day uptime
- `--cache-type-k/v q8_0` — 8-bit KV cache; nearly lossless, halves KV VRAM vs f16
- `--ctx-size 131072` — 128K context; increase or decrease to trade VRAM vs context

**TurboQuant** (`--cache-type-k turbo4 --cache-type-v turbo3`): available in a custom llama.cpp fork (see video source). The standard WinGet build uses `q8_0` which is the safe baseline. Try `turbo4`/`turbo3` — if the build supports it, you gain 256K context; if not, it errors out harmlessly.

---

## Tailscale Access

Port 8033 must be allowed through Windows Firewall for the Tailscale interface:

```powershell
# Run once in elevated PowerShell
New-NetFirewallRule `
  -DisplayName "llama-server Tailscale" `
  -Direction Inbound `
  -Protocol TCP `
  -LocalPort 8033 `
  -Action Allow `
  -InterfaceAlias "Tailscale"
```

After that, any Tailnet device can reach the API at:

```
http://100.95.236.2:8033/v1/chat/completions
```

In Hermes agents: set `OPENAI_BASE_URL=http://100.95.236.2:8033/v1`

---

## Video vs Your Hardware

| Factor | Video (GTX 1060) | Your PC (RX 6800 XT) |
|--------|-----------------|----------------------|
| VRAM | 6 GB | 16 GB |
| CPU | i3 8100 (4c/4t) | Ryzen 7 5800X (8c/16t, Zen 3) |
| RAM | 24 GB | 80 GB |
| PCIe | Gen 3 | Gen 4 (5800X platform) |
| `--n-cpu-moe` needed | 35-36 | 10-15 (more experts on GPU) |
| `--mlock` risk | Would evict under pressure | No risk — 44 GB free after model |
| Expert RAM fetch speed | Limited by old DDR4 + i3 | Fast — Zen 3 memory controller |
| Speed estimate | 17 tok/s | 40-60 tok/s |
| Max context (q8_0) | 64K | 131K+ |
| Max context (turbo quant) | 256K | 256K+ |

---

## Tuning Guide

If you want **more speed**: lower `--n-cpu-moe` (e.g. 8) — more experts on GPU = fewer PCIe transfers  
If you want **more context**: raise `--n-cpu-moe` (e.g. 18) — frees VRAM for KV cache  
If the server **OOMs at startup**: raise `--n-cpu-moe` by 2-3 until it loads  

---

## VRAM Budget (Qwen3-14B Q4_K_M at 32K context)

| Item | VRAM |
|------|------|
| Model weights | ~8.5 GB |
| KV cache at 32K context (f16) | ~5.0 GB |
| MTP draft head cache | ~0.5 GB |
| **Total under load** | **~14 GB of 16 GB** |
| Headroom | ~2 GB |

Fully GPU-bound — no CPU offload, no mmap spill. Stable at current config.

**If you increase context beyond 32K:** KV cache grows linearly. At 48K it needs ~7.5 GB, pushing total to ~16.5 GB — exceeds VRAM, causes CPU spill or OOM. Safe ceiling without KV quantization is ~40K tokens.

**To push past 40K:** use KV quantization (`--cache-type-k q8_0 --cache-type-v q8_0`) to halve the KV cache cost — allows ~64K context within 16 GB.

---

## Context Window — Why 32K

| Context | KV Cache | Total VRAM | Verdict |
|---------|----------|------------|---------|
| 8K | 1.3 GB | ~10.3 GB | Fast, cramped for dev work |
| 16K | 2.5 GB | ~11.5 GB | Good balance |
| **32K** | **5.0 GB** | **~14.0 GB** | **Max without KV quantization** |
| 48K | 7.5 GB | ~16.5 GB | Exceeds VRAM |
| 64K | 10.0 GB | ~19.0 GB | Impossible without KV quantization |

8K is too cramped for agent routing: a system prompt + current file + 5 turns of debugging easily exceeds it, causing silent truncation where the model "forgets" code it was just looking at.

---

## Speculative Decoding

| Method | Flag | Requires | Status |
|--------|------|----------|--------|
| `draft-mtp` | `--spec-type draft-mtp` | MTP head baked into GGUF | Not available — no current GGUF includes MTP layers |
| `ngram-mod` | `--spec-type ngram-mod` | Nothing — pattern matching | **Currently running** |

Both `gpt-oss-20b` and `Qwen3-14B` exit immediately with `--spec-type draft-mtp` — GGUF exports don't include MTP layers even when the base model was trained with them. `ngram-mod` is the reliable fallback: works on any GGUF, good gains on repetitive code output.

When attempting `--spec-type draft-mtp` on any current GGUF:
```
W llama_init_from_model: context type MTP requested but model doesn't contain MTP layers
E srv    load_model: failed to create MTP context
```

When MTP GGUFs appear, switch to: `--spec-type draft-mtp,ngram-mod --spec-draft-n-max 3`

---

## Health Check

```bash
curl http://localhost:8033/health
# Expected: {"status":"ok"}

# Test inference
curl http://localhost:8033/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"model":"local","messages":[{"role":"user","content":"Hello"}],"max_tokens":50}'
```
