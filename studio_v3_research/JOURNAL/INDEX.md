# Builder's Journal & Progress Diary (`@y4toooo`)

> **Why this journal exists:** This is a real, unfiltered engineering and creative diary — tracking every win, dead end, and honest pivot while going from **zero** toward **studio-grade original anime animation** on a lean solo setup. No fake hype, no hidden steps. If you're a beginner trying to build an original animated channel without a studio budget, you can read every mistake here before repeating it.

---

## Chronological Log

| Day | Date | Milestone | What Actually Happened | Status | Entry / Link |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Day 01** | `2026-12-27` | Strategy, YPP Rules & Playbooks | Locked channel positioning, 2026 YPP Tier 1/Tier 2 rules, copyright/ad-safety checklists, India→global monetization playbook, SEO keyword bank, and 90-day launch calendar. | Done | `00_Strategy_And_SOPs/` · `01_Research_And_Ideas/` |
| **Day 02** | `2026-12-27` → `28` | Flat Demos & Kling AI 10-Frame Test | Built `v1`/`v2` `1080×1920` typography demo Shorts (caught & fixed `ffmpeg` `drawbox` width bug). Tested a 10-frame Kling AI Graphic Noir pipeline + `10:06` `16:9` essay. **Verdict:** still-image zooms felt boring and paid credits ran out fast. | Superseded | `03_Audio_And_Assets/` · `tools/build_demo_*.py` |
| **Day 03** | `2026-12-29` | Coded Procedural Particle Animations | Rendered **`2,941` frames** across 3 vertical Shorts (`DS01`, `DS03`, `DS05`) with physics-driven embers, rain, fog, moon corona, and reflections. Replaced hanging multi-input `ffmpeg` audio filtergraphs with fast NumPy PCM mixing (`~1–1.7s`) + single-pass `-14 LUFS` encode. | Shipped | `tools/render_coded_*.py` |
| **Day 04** | `2026-12-31` | `studio_v2`: *THE LAST LANTERN* + GitHub Launch | Built a 100% original **51.53s, `1080×1920`, `30 fps`** coded 2D articulated character short (`KURO` & `REN`, zero external photos, zero paid credits, `edge-tts` VO, dynamic storm-to-dawn parallax bridge) and pushed the portfolio repo live to **`github.com/y4tooo/y4tooo-animated-studio`**. | Shipped | [`studio_v2/`](../../studio_v2/README.md) |
| **Day 04 (Pivot)** | `2026-12-31` | Stepping Up to Real 3D+2D Anime Pipelines | Honest reality check: pure Python/Pillow 2D rigs are cool code, *not* *Mushoku Tensei* / *Gintama* level animation. Kicked off hardware capability audit, 2026 indie 3D/2D pipeline research, and a 3-tier step-up ladder. | Active | [`2026-12-31_DAY04_THE_REAL_PIVOT.md`](2026-12-31_DAY04_THE_REAL_PIVOT.md) |
| **Day 05** | `2026-12-31` | First Real Blender 5.x 3D Blockout | Rendered first **Blender 5.x** 3D cel-shaded anime blockout (`build_day05_hero_shot.py` + `day05_hero_preview.png`) on GTX 1650; caught `C:\` save-path & Blender 5.x `FFMPEG` enum changes. | Shipped | [`2026-12-31_DAY05_FIRST_BLENDER_3D_RENDER.md`](2026-12-31_DAY05_FIRST_BLENDER_3D_RENDER.md) |
| **Day 06** | `2026-12-31` | Blender Cinema Upgrade & VRoid Bridge | Upgraded flat Day 05 blockout with twilight sky gradient, EEVEE `FOG_GLOW` compositor bloom, lightweight haze, beveled noir bridge, falling 3D rain, stylized `KURO`, ready `import_vroid_character.py` bridge, and PNG→`-14 LUFS` `stitch_blender_mp4.py`. | Ready to Render | [`2026-12-31_DAY06_CINEMA_UPGRADE_AND_VROID_BRIDGE.md`](2026-12-31_DAY06_CINEMA_UPGRADE_AND_VROID_BRIDGE.md) |

---

## Companion Research Docs (`studio_v3_research/`)
- `01_PC_CAPABILITY_REPORT.md` — Exact local Windows hardware & tool audit (what this PC can actually run smoothly).
- `02_STUDIO_ANIME_PIPELINE_RESEARCH.md` — Honest comparison of Blender 3D NPR/cel-shading, hybrid 3D→AI stylization, and free 2D animation tools.
- `03_VIRAL_STYLE_AND_STEP_UP_PLAN.md` — What actually stops the scroll in 2026 + the 3-tier step-up ladder from first 5–8s hero shot to repeatable series.

---

## How to Use This Repo to Learn
1. **Start at the rejections, not the wins.** Reading why we dropped static zooms and credit-based APIs saves weeks of wasted effort.
2. **Copy the engineering fixes.** The `ffmpeg` `drawbox` width trap (`x=430` instead of `x=(w-220)/2`) and NumPy PCM `-14 LUFS` audio pipeline work for *any* Python video project.
3. **Follow the upcoming Day 05+ entries** as we test our first real 3D cel-shaded hero shot — mistakes, render times, and screenshots included.
