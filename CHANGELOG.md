# Changelog — y4tooo Animated Studio (`@y4toooo`)

All notable engineering and creative pivots for this project are documented here.

---

## [1.0.0] — 2026-12-31 (`studio_v2`: *THE LAST LANTERN*)
### Added
- **100% original animated short pivot:** Replaced still-image/photo essay workflows with a completely original, coded 2D articulated character short (**`THE LAST LANTERN`**, `1080×1920`, `30 fps`).
- **Original cast & specs (`02_characters/CHARACTER_SHEETS.md`):** Mathematically defined **`KURO`** (adult traveler, ~6.5-head proportions, hanging brass lantern, amber scarf) and **`REN`** (younger self, ~5.5-head proportions, slate coat, burnt matchstick) plus generated `05_output/previews/character_sheet.png`.
- **6-shot cinematic storyboard (`03_storyboard/STORYBOARD.md`):** Complete framing, pose, lighting, rain/mist, and sound-design plan.
- **Articulated 2D rig engine (`04_engine/character_rig.py`):** Procedural Python/Pillow/NumPy joints, walk/idle/kneel/sit/reach poses, wind-wave cloak & scarf chains, blinking/talking faces, and subtle noir rim lighting.
- **Dynamic parallax backgrounds (`04_engine/backgrounds.py`):** Storm-to-dawn sky interpolation, procedural clouds, moon, gothic skyline spires, wet arched stone bridge, vintage lampposts, rippling river reflections, and 3-layer slanted rain.
- **Original script & neural VO (`01_script/THE_LAST_LANTERN_SCRIPT.md`, `04_engine/generate_vo.py`):** Tight 6-shot original narrative rendered via `edge-tts`.
- **Portfolio docs:** Added `README.md` with Mermaid architecture diagram, `CHANGELOG.md`, and clean `.gitignore` tracking source code, docs, and preview PNGs.

### Changed
- Eliminated all external image dependencies, paid AI video credits, and copyrighted IP references.
- Standardized branding strictly under **`@y4toooo`**.

---

## [0.4.0] — 2026-12-29 (Coded Procedural Particle Animations)
### Added
- Frame-by-frame procedural animation scripts for `DS01`, `DS03`, and `DS05` (**`2,941` rendered frames total** at `1080×1920`, `30 fps`):
  - Parallax fog banks, wind-streaked ash, physics-driven rising embers with additive bloom, eclipsed moon corona, sliding window raindrops, volumetric doorway dust motes, and 3-layer storm rain with water reflections.
- Dynamic kinetic Georgia Bold slide-up captions, center-out expanding hairlines, and pre-baked 6-frame cyclic film grain bank.

### Fixed
- **Audio mastering hang:** Replaced slow/deadlocking multi-input `ffmpeg` `amix` / `aevalsrc` / `apad` filtergraphs with direct 48 kHz PCM NumPy decoding and mixing + single-pass `ffmpeg` `-14 LUFS` AAC encoding (**~1.0–1.7s** audio build).
- **`ffmpeg` stderr pipe deadlock:** Redirected stderr from `subprocess.PIPE` to temp log files.
- Fixed float32 `np.sin(pi)` edge NaN in vertical light shaft rendering.

---

## [0.3.0] — 2026-12-28 (Kling AI Graphic Noir Pipeline — Deprecated)
### Added
- Tested 10-frame Kling AI Graphic Noir image sequences across `DS-01` / `DS-03` / `DS-05` multi-scene Shorts and a `10:06` `16:9` long-form video essay.

### Removed / Superseded
- **Honest pivot reason:** Still-image zooms felt static and boring compared to true animation, and per-clip Kling AI credits were exhausted. Replaced by fully local coded procedural animation (`v0.4.0`) and articulated 2D character rigs (`v1.0.0`).

---

## [0.2.0] — 2026-12-27 (Typography Demo Shorts `v1` & `v2`)
### Added
- Initial vertical `1080×1920` typography demo Shorts (`v1` and `v2`) for `DS01`, `DS03`, and `DS05`.
- Upgraded `v2` based on live review: lifted warm-charcoal background (`#1B1E28`), vignette, film grain, bumped serif typography (`58px → 72–74px`) with soft drop shadows, snappier ~30–33s pacing, and synthesized beat-start pad/thump beds.
- Added demo critique scorecard and one-liner `ffmpeg` voiceover normalization/mux SOP.

### Fixed
- **`ffmpeg` `drawbox` centering bug:** In `ffmpeg` `drawbox`, `w` resolves to the *box's own width* rather than canvas width, pushing `x=(w-220)/2` to the left edge. Fixed using explicit canvas-relative pixel offsets (`x=430`, `x=538`).

---

## [0.1.0] — 2026-12-27 (Foundation & Channel Strategy)
### Added
- Initial `@y4toooo` channel blueprint, 2026 YouTube Partner Program (YPP) eligibility & copyright-safety checklists, and 90-day launch calendar.
- Evergreen SEO keyword/tag bank and India-to-global English monetization playbook (pre-YPP affiliates, legal retailers, YPP Tier 1/Tier 2 realism, disclosure & tax reminders).
- Initial long-form essay drafts, metadata archives, and launch tracking CSV.
