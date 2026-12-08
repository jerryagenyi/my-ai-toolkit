# Local-AI PC: Target Specs & Upgrade Path

> A reminder note, not a purchase order. First distilled 2026-10-14. Hardware re-measured
> on ja-w11 on 2026-12-08 after the RAM upgrade; see Version history below.
> Sources: direct measurements on ja-w11 (CIM/PowerShell for the Windows side, WSL probes
> for the Linux side), the ls2 design doc (section 9 minimum requirements), the Codacus
> captures in `sources/videos/`, and Jerry's upgrade notes taken at different moments,
> which ranged from reality-checked ("used RTX 3090") to max-ambition ("2x RTX PRO 6000,
> 192GB VRAM"). Those are not contradictions; read them as the floor and the ceiling of the
> same axis. Nothing here is a decision: focus shifts as knowledge grows.

## Version history

| Version | Date | Change |
|---|---|---|
| v1 | 2026-10-14 | First distillation |
| v2 | 2026-12-08 | RAM re-measured at 79.9 GB (was recorded as 64 GB) after adding 2x 8 GB sticks. Storage figures replaced with measured free space. Added the WSL section: GPU confirmed unreachable from WSL by Vulkan enumeration, not by assumption. |

---

## Where I am, measured on 2026-12-08

| Component | Spec | Local-AI consequence |
|---|---|---|
| GPU | AMD RX 6800 XT, 16 GB (RDNA2, gfx1030) | **Vulkan only.** No CUDA, no ROCm on Windows or in WSL for this chip. llama.cpp inference works well; PyTorch training, ComfyUI, CTranslate2 GPU, most diffusion tooling are CUDA-first and effectively blocked |
| CPU | Ryzen 7 5800X (8c/16t, AVX2, no AVX-512) | Fine. MoE experts in RAM, tokenisation. CPU is never the bottleneck worth spending on |
| RAM | **80 GB DDR4-3200**: 2x 32 GB + 2x 8 GB, **all four slots full** | The star of the rig. A 35B MoE at Q4 needs roughly 17 GB of RAM for the CPU-resident experts, which now leaves about 60 GB free for everything else |
| PSU | Corsair CX 750 (budget tier) | Blocks any big-GPU add, see PSU note below |
| Board | B550 (PCIe 4.0 x16) | A used RTX 3090 runs fine in this slot; the AM4 box does **not** need replacing for the floor target |
| Storage | C: 930 GB NVMe, 313 GB free. D: 465 GB, 269 GB free | Fine. Each GGUF model is 5 to 25 GB; D: is a good home for a model library |

Note on the GPU reading: Windows reports `AdapterRAM = 4 GB` for the RX 6800 XT through
`Win32_VideoController`. That is a known 32-bit counter overflow in that API, not a real
spec. The card is 16 GB, confirmed by the driver and by llama.cpp running a 14B model
entirely in VRAM.

### What is actually installed, and what is not

- **llama.cpp is installed and Vulkan-capable.** WinGet package
  `ggml.llamacpp_Microsoft.Winget.Source_8wekyb3d8bbwe`, `vulkan-1.dll` present. The
  launcher scripts in this folder point at it correctly.
- **No model files are on disk.** Checked 2026-12-08: `C:\Users\Username\models` does not
  exist, the HuggingFace cache does not exist, there is no Ollama. The `.bat` scripts are
  ready but the GGUF files they point at are absent, so `start-server*.bat` fails at the
  model path. **Download a model before expecting anything to serve.**
- Nothing is listening on port 8033, so no server is currently running.
- Docker Desktop is up with three containers: `churchafrica-postgres`, `postgres`,
  `cloudflared-tunnel`, all `restart=unless-stopped`, all healthy at last check.

---

## WSL2: what it can and cannot do here (verified 2026-12-08)

WSL 2.5.7.0, Ubuntu 22.04, kernel 6.6.87.1, memory cap 24 GB (raised to 32 GB on
2026-12-08, see the `.wslconfig` note below).

- **The GPU cannot be used from WSL.** `/dev/dxg` exists and the D3D12 bridge libraries
  (`libd3d12.so`, `libdxcore.so`) are mounted, which makes it look promising, but there is
  no `/dev/dri` node and no Vulkan driver that can bind the RX 6800 XT. After installing
  `mesa-vulkan-drivers` and `vulkan-tools` on 2026-12-08, `vulkaninfo --summary` enumerated
  exactly one device: `llvmpipe` (LLVM 15.0.7), the CPU software rasteriser. Mesa 23.2 in
  Ubuntu 22.04 ships no `libvulkan_dzn.so` (the Vulkan-on-D3D12 "Dozen" driver), and AMD
  publish no ROCm for gfx1030 at all. Conclusion, now evidence-backed rather than assumed:
  **run LLM and diffusion work on Windows, not inside WSL.**
- **The WSL memory cap does not gate local model serving.** llama.cpp here is native
  Windows `llama-server.exe`, so it draws on the full 80 GB rather than the WSL VM's share.
  The cap only limits Docker Desktop containers and Linux-side development.
- Docker Desktop uses the WSL2 backend, so the `docker-desktop` and `Ubuntu-22.04` distros
  share one VM and one memory cap.

---

## The one rule

**VRAM is the currency of local AI. RAM is the MoE runway. NVIDIA buys ecosystem breadth.**

- Rule of thumb: Q4_K_M is about 0.6 GB per billion parameters, plus KV cache, which grows
  with context. 14B is about 9 GB, 32B about 19 GB, 70B about 42 GB, a 100B MoE about 60 GB.
- MoE models activate only a small fraction of weights per token, so `--n-cpu-moe` trades
  speed for RAM instead of VRAM. That is how a 16 GB card serves a 35B model today, and the
  80 GB upgrade is exactly what makes this comfortable rather than marginal.
- Everything beyond llama.cpp inference (training, diffusion, Whisper GPU paths) assumes
  CUDA. An AMD card caps you at "serve quantised text models well", which the current rig
  already does.

| VRAM tier | Unlocks (Q4-ish) |
|---|---|
| 12 GB | 14B dense tight; 35B MoE offloaded (Codacus's 3060 demo) |
| **16 GB (now)** | 14B with large context; 35B MoE via RAM offload; Flux-class image gen tight |
| **24 GB, the floor** | 32B dense; 35B MoE fully on GPU; QLoRA training 7 to 14B; Flux comfortable; full duplex voice stack (STT + 35B LLM + TTS concurrent) |
| 32 GB | 32B at Q6/Q8; 70B Q4 with partial offload |
| 96 GB | 70B Q8; 100B+ MoE Q4 fully resident |
| 192 GB | about 200B+ MoE class (Q3/Q4); frontier open weights at practical quants; huge context |

---

## The target ladder

### 1. The Floor: "run the bulk of what we've always wished to try"

**Used RTX 3090 24 GB + a quality 850 to 1000 W PSU, in the current AM4 box.** RAM is
already at 80 GB, so the old "64 to 128 GB" step is done and the remaining move is the GPU.

- The 741 pound Gainward 3090 note was the reality-checked version of this; it is the right call.
- Unlocks, mapped to the wishlist: CUDA (LoRA training, ComfyUI, Flux 3 image), 32B dense
  serving, 35B MoE fully on GPU with full context and better speed, the full local duplex
  voice stack for the Lanstreamer-2 direction (GPT-Live/Moshi/PersonaPlex-class experiments,
  including training a micro-turn LoRA per Codacus's recipe), KittenTTS/Whisper/Phonon-2
  experiments with room to spare.
- Does not unlock: 70B dense comfortable, heavy local video gen (Flux 3 Video class). Those
  wait for tier 2/3, or accept offload slowness.
- **PSU caveat:** a 3090 spikes well above its 350 W TDP and the CX 750 is a budget unit.
  Budget the PSU replacement into the same purchase; this is the silent constraint.
- Keep the RX 6800 XT as a second display or inference card if convenient. llama.cpp mixes
  Vulkan and CUDA backends fine for *serving*; training wants matched cards.

### 2. Comfortable: RTX 5090 32 GB (plus the 3090 as helper)

70B Q4 with partial offload, 32B at high quant, video-gen experiments become possible.
A new AM5 platform starts making sense here, mainly for the RAM ceiling and PCIe lanes.

### 3. The Ideal: 2x RTX PRO 6000 Max-Q (96 GB each = 192 GB VRAM) + 256 GB RAM

The max-ambition note, and it holds up: X870E + Ryzen 9 + 1600 W PSU (two native 12V-2x6)
+ Define 7 XL. Runs essentially everything open-weights at practical quants, 70B at Q8,
100B+ MoE resident, large-context work without cache anxiety. Max-Q variant because 300 W
cards fit standard tower cooling. This is the "stop wishing" machine; buy it when a real
project demands it, not before.

### What NOT to spend on

- **The old 7900X + RX 7900 XTX plan.** That is the gaming-era plan. The XTX adds zero CUDA
  and repeats the current AMD ceiling with more VRAM. Every local-AI-era note correctly
  drifted to NVIDIA.
- **CPU/platform upgrades for inference speed.** They buy almost nothing. Memory bandwidth
  helps CPU-offloaded layers, and a 5800X already feeds them fine.
- **ls2's own floor** (section 9 of its design doc: 8 GB VRAM / 16 GB RAM / AVX2 quad-core)
  is the *event-team-machine* floor, a different axis from this experimentation rig.

---

## Upgrade order (when it happens)

0. **First, rent:** before any purchase, check [cloud-gpu-options.md](cloud-gpu-options.md).
   Kaggle's free GPU quota alone covers occasional training runs; buying makes sense only
   for daily-use convenience, 24/7 serving, or privacy needs
1. GPU: used 3090 24 GB
2. PSU: quality 850 to 1000 W (same time as the GPU)
3. RAM: **done, 80 GB.** All four slots are full, so the next step is a 128 GB kit
   (4x 32 GB) rather than an add-on. That doubles the MoE runway and helps 70B offload
4. Storage: a dedicated 2 to 4 TB drive for models; D: has 269 GB free today
5. Platform rebuild (X870E etc.) only at tier 2/3

Related: [experiments.md](experiments.md) logs what each rig actually achieves; the measured
numbers here should be updated as experiments land.
