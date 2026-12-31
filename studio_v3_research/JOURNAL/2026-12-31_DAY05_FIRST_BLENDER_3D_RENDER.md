# Day 05 — First Real 3D Cel-Shaded Render in Blender 5.x

**Date:** 2026-12-31  
**Channel:** `@y4toooo`  
**Hardware:** AMD Ryzen 5 4600H · GTX 1650 (4 GB VRAM) · 8 GB RAM  

## What Shipped
- Installed **Blender 5.x** locally ($0 forever).
- Built **`studio_v3_research/blender_scripts/build_day05_hero_shot.py`** — our first automated 3D scene generator with:
  - `ShaderNodeShaderToRGB` + `ColorRamp` cel-shading (NPR toon shaders)
  - Solidify flip-normal inverted-hull anime ink outlines
  - Arched noir bridge, iron railings, gothic spires, pale moon, glowing lampposts, dynamic sweeping 3D camera, and stylized blockout hero (`KURO`) with animated scarf & swinging lantern
- Successfully saved **`day05_hero_shot.blend`** and rendered **`day05_hero_preview.png`** (`1080×1920`) on the GTX 1650!

## Real Errors Caught & Fixed
1. **Default `os.getcwd()` resolved to `C:\` inside Blender Text Editor** → fixed by pointing `OUT_DIR` explicitly to the writable workspace folder.
2. **Blender 5.x removed `"FFMPEG"` from `image_settings.file_format`** → switched cleanly to PNG image sequence (`frames/frame_####.png`) stitched to H.264 MP4 via `ffmpeg` (version-proof across Blender 4.x and 5.x).

## Honest Look at `day05_hero_preview.png`
This is a **blockout pipeline proof**, not *Mushoku Tensei* yet — the 3D camera, ink outlines, toon shading, and glowing lamps all work cleanly on our laptop!

## Next Real Jump (Day 06)
Replace primitive blockout geometry with a **real rigged anime character** from **VRoid Studio** (free, real hair/face/clothing/expressions, imports into Blender) + **Blender Compositor glare/bloom + atmospheric fog + dramatic *Mushoku Tensei*-style rim lighting** + **Mixamo/free mocap animations**.

![Day 05 Blender 3D Blockout Preview](../blender_scripts/day05_hero_preview.png)
