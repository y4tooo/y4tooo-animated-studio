# 01 — PC Hardware & Software Capability Report (`@y4toooo`)

> **Audit Date:** 2026-12-31  
> **Scope:** Read-only hardware & installed-tool audit for planning `studio_v3` (zero installs performed).  
> **Goal:** Match the real `studio_v3` anime pipeline to **actual hardware limits** — zero fake hype, zero bloated installs.

---

## 1. Exact Measured Hardware Specs

| Component | Measured Spec | Practical Impact |
| :--- | :--- | :--- |
| **CPU** | **AMD Ryzen 5 4600H** with Radeon Graphics (12 logical processors, ~3.0 GHz base) | Solid multi-core laptop CPU for Blender viewport prep, Python tooling, and `ffmpeg` encoding. |
| **System RAM** | **8 GB installed (`7.37 GB` usable)** *(snapshot: `2.64 GB` free / `64%` load)* | **#1 bottleneck.** Closing browser tabs before rendering and keeping Blender scenes lightweight is mandatory. |
| **Discrete GPU** | **NVIDIA GeForce GTX 1650 — `4,096 MiB` (`4 GB`) VRAM** *(`3,934 MiB` free at snapshot; driver `621.24`)* | Strong enough for **real-time Blender EEVEE cel-shading**, Grease Pencil, and fast `1080×1920` animation renders. **Too small** for modern local AI video models. |
| **Storage (`C:\`)** | `237.28 GB` total / **`140.35 GB` free** (NTFS) | Plenty of room for lean tools (`Blender`, `Krita`, `Git`) and project renders. |
| **Storage (`D:\`)** | `238.12 GB` total / **`128.33 GB` free** (NTFS) | Great archive drive for raw `.blend` projects, reference boards, and rendered masters. |
| **OS** | Windows Home Single Language (`DisplayVersion: 26H2`, `Build 26300.10253`) | Standard modern Windows environment. *(Registry `ProductName` reports legacy `Windows 10 Home Single Language` string.)* |

---

## 2. Installed Creative & Dev Tools Check

| Tool | Status | Notes |
| :--- | :--- | :--- |
| **`python`** | **INSTALLED** | `Python 3.12.10` (`C:\Users\harsh\AppData\Local\Programs\Python\Python312\python.exe`) |
| **`ffmpeg`** | **INSTALLED** | `ffmpeg 9.1-full_build` (ready for audio mastering, muxing, encoding) |
| **`winget`** | **FOUND in PATH** | Available for clean, one-line installs outside sandbox (`C:\Users\harsh\AppData\Local\Microsoft\WindowsApps\winget.exe`) |
| **`blender`** | **NOT FOUND** | Checked PATH + `C:\Program Files\Blender Foundation` |
| **`krita`** | **NOT FOUND** | Checked PATH + `C:\Program Files\Krita (x64)` |
| **`opentoonz`** | **NOT FOUND** | Checked PATH + `C:\Program Files\OpenToonz` |
| **`godot`** | **NOT FOUND** | Checked PATH + `C:\Program Files\Godot` |
| **`unity`** | **NOT FOUND** | Checked PATH + `C:\Program Files\Unity` |
| **`git`** | **NOT FOUND** | Checked PATH + `C:\Program Files\Git\cmd\git.exe` |

---

## 3. Honest Pipeline Verdicts

### A. Blender 3D + EEVEE NPR Anime Cel-Shading + Grease Pencil
**Verdict: YES — Recommended Primary Local Pipeline ($0).**

- The **GTX 1650 (4 GB VRAM)** + **Ryzen 5 4600H (12 threads)** can run **Blender EEVEE** stylized anime cel-shading, dynamic 3D camera orbits, toon shaders, Grease Pencil linework, and subtle volumetric fog **comfortably** for `1080×1920` Shorts (`5–30s`).
- **Practical guardrails for `8 GB RAM` / `4 GB VRAM`:**
  - Keep **one hero character + minimal clean props** in the foreground; use low-poly silhouettes in the distance.
  - Use **procedural NPR toon shaders** (`Shader to RGB` + `ColorRamp`) instead of heavy 4K PBR texture sets.
  - Use **EEVEE**, not Cycles, for multi-second animated renders (Cycles will bottleneck fast on 4 GB VRAM).
  - Close heavy Chrome/Electron apps while rendering so you keep >4 GB free RAM.
  - Render shot-by-shot to **PNG frames** (`05_output/frames/`), then encode with existing `ffmpeg 9.1` — zero wasted re-renders if a shot crashes or gets tweaked.

### B. Local Open-Source AI Video Models (Wan 2.1/2.2, LTX-Video, ComfyUI)
**Verdict: NO — Do Not Run Locally on This PC.**

- Modern open-source video diffusion models (**Wan 2.1/2.2**, **LTX-Video**, **HunyuanVideo**) typically need **12–24+ GB VRAM** and **16–32+ GB RAM** even with quantization.
- Attempting local AI video generation on **`4 GB VRAM` + `8 GB RAM`** leads straight to **CUDA Out-Of-Memory (OOM)** crashes, swap thrashing, and wasted hours.
- **If you ever want optional AI stylization later:** Do **100% of 3D blocking, camera choreography, and lighting locally in Blender for $0**, then test cloud GPUs (free-tier Kaggle/Colab notebooks or low-cost RunPod burst rentals) strictly as a *secondary* experiment.

---

## 4. Exact Lean Free Tool List (No Bloat)

### Worth Installing Now
| Tool | Approx. Size | Why It Earns Disk Space |
| :--- | :--- | :--- |
| **Blender (LTS)** | ~350–400 MB | Core `studio_v3` engine: real 3D camera language, anime NPR cel-shading, Grease Pencil, volumetric lighting, **$0 forever**. |
| **Krita** | ~150 MB | Lightweight 2D companion for hand-drawn impact frames, texture sketches, and crisp thumbnail paintover work. |
| **Git for Windows** | ~60 MB | Direct terminal version control & GitHub diary pushes to `y4tooo/y4tooo-animated-studio`. |

*(Total new disk footprint: **~600 MB** out of **`268.68 GB` combined free space** across `C:\` and `D:\`.)*

### Skip for Now (Unnecessary Bloat)
- **Local ComfyUI / Wan / LTX video stacks** — wrong hardware bottleneck (`4 GB VRAM`).
- **Unreal Engine 5 / Unity** — massive installs (`20–80 GB`) and heavy RAM usage; Blender EEVEE is far leaner for anime Shorts.
- **OpenToonz / Tahoma2D** — skip until you specifically want traditional hand-drawn frame-by-frame 2D cel animation.

---

## 5. Single Best Future Hardware Upgrade (Optional)
- **Add 1× 8 GB laptop SO-DIMM RAM stick (`8 GB → 16 GB dual-channel`)**: By far the highest smoothness-per-rupee upgrade for this Ryzen 5 4600H + GTX 1650 laptop — eliminates RAM pressure when keeping Blender, Krita, and reference tabs open together.
