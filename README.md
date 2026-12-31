# y4tooo Animated Studio (`@y4toooo`)

> A **100% coded, zero-credit, copyright-free 2D anime-noir animation studio** built in Python.  
> Every character, limb, scarf physics wave, parallax skyline, raindrop, bridge reflection, and `-14 LUFS` audio master is generated programmatically for **`1080×1920`, `30 fps`** YouTube Shorts — with **zero static photo slideshows**, **zero paid AI video credits**, and **zero copyrighted IP**.

![Character Sheet Preview](05_output/previews/character_sheet.png)

---

## Featured Film: *THE LAST LANTERN*
- **Format:** `1080×1920` (9:16 vertical), `30 fps`, `H.264 / AAC 48 kHz`
- **Runtime:** ~40–48 seconds (6 articulated shots)
- **Characters:** **KURO** (weary night traveler carrying a fading brass lantern) & **REN** (his younger self waiting near the far lamppost with a burnt match)
- **IP & Monetization Status:** 100% original story, original coded visuals, original procedural ambience — **built from day one for clean YouTube Partner Program (YPP) monetization and zero Content ID claims.**

---

## Architecture

```mermaid
flowchart LR
    A["01_script/<br/>THE_LAST_LANTERN_SCRIPT.md"] --> B["04_engine/generate_vo.py<br/>(edge-tts neural VO)"]
    C["02_characters/CHARACTER_SHEETS.md<br/>03_storyboard/STORYBOARD.md"] --> D["04_engine/character_rig.py<br/>(KURO & REN articulated rigs)"]
    C --> E["04_engine/backgrounds.py<br/>(parallax sky, bridge, river, rain)"]
    B --> F["05_output/vo/*.mp3"]
    D --> G["04_engine/render_film.py<br/>(frame-by-frame compositor)"]
    E --> G
    F --> H["NumPy PCM Audio Mixer<br/>+ ffmpeg -14 LUFS Master"]
    H --> G
    G --> I["05_output/<br/>THE_LAST_LANTERN.mp4"]
    G --> J["05_output/previews/*.png"]
```

---

## Project Structure

```text
studio_v2/
├── .gitignore                        # Keeps repo clean (tracks code, docs & preview PNGs)
├── README.md                         # Studio overview & architecture
├── CHANGELOG.md                      # Honest engineering pivot history (v0.1.0 -> v1.0.0)
├── 01_script/
│   └── THE_LAST_LANTERN_SCRIPT.md    # 6-shot original script
├── 02_characters/
│   └── CHARACTER_SHEETS.md           # Exact proportions, joints, palettes & expressions
├── 03_storyboard/
│   └── STORYBOARD.md                 # 6-shot camera, pose, lighting & sound breakdown
├── 04_engine/
│   ├── generate_vo.py                # Neural voiceover generator (edge-tts)
│   ├── draw_char_sheet.py            # Generates character_sheet.png showcase
│   ├── character_rig.py              # Procedural 2D articulated rigs (KURO & REN)
│   └── backgrounds.py                # Dynamic storm-to-dawn parallax noir environments
└── 05_output/
    ├── previews/                     # Tracked PNG showcase frames for GitHub README
    │   ├── character_sheet.png
    │   ├── rig_test_walk.png
    │   └── rig_test_scene.png
    └── vo/                           # Generated narration MP3s (gitignored)
```

---

## Key Technical Highlights
- **Articulated 2D Character Rigs (`Pillow` + `NumPy` + `math`):**
  - Hierarchical joints (`pelvis → spine → neck → head`, `shoulder → elbow → wrist`, `hip → knee → ankle`)
  - Sinusoidal wind-driven cloak & scarf chains
  - Blinking eyes, expressive eyebrows, talking mouth states, and rim-lit noir silhouettes
  - Dynamic brass lantern prop with glass panes and flickering amber glow
- **Dynamic Parallax Environments:**
  - Interpolatable storm-to-dawn sky gradient (`dawn_factor: 0.0 → 1.0`)
  - Layered procedural clouds, distant gothic skyline spires, wet arched stone bridge, iron railings, volumetric lampposts, animated river wave reflections, and 3-depth slanted rain streaks
- **Fast, Hang-Free Audio Mastering:**
  - Direct PCM decode & NumPy mix (avoiding slow/deadlocking multi-input `ffmpeg` `amix`/`aevalsrc` filtergraphs)
  - Single-pass `ffmpeg` `-14 LUFS` loudness normalization (`AAC 48 kHz`)

---

## Quickstart

### Prerequisites
- Python `3.10+`
- `ffmpeg` & `ffprobe` on your `PATH`
- Python packages:
  ```bash
  pip install pillow numpy edge-tts
  ```

### Run Pipeline
```bash
# 1. Generate neural narration clips (6 shots)
python 04_engine/generate_vo.py

# 2. Generate character turnaround & color swatch showcase PNG
python 04_engine/draw_char_sheet.py

# 3. Smoke-test articulated character rigs & parallax background
python 04_engine/character_rig.py
python 04_engine/backgrounds.py
```

---

## Preview Frames

| Walk Cycle Rig Test | Parallax Bridge Scene Test |
| :---: | :---: |
| ![Walk Cycle Rig Test](05_output/previews/rig_test_walk.png) | ![Parallax Bridge Scene Test](05_output/previews/rig_test_scene.png) |

---

## YPP Monetization & Copyright Safety
This studio eliminates the biggest risks of faceless anime channels:
- **Zero copyrighted anime frames or audio stems** → zero Content ID claims.
- **Zero low-effort static slideshows or unedited AI clips** → clear original creative & transformative value under YouTube Partner Program guidelines.
- **Zero paid per-second video API burn** → repeatable, local, deterministic renders on consumer hardware.
- **Consistent `@y4toooo` brand identity** → focused, original storytelling built to compound audience trust over time.

---

## License & Brand
Created and engineered by **`@y4toooo`**.  
See [`CHANGELOG.md`](CHANGELOG.md) for the complete technical evolution from early typography demos to fully articulated coded animation.

## 6-Shot Rendered Film Preview Gallery (*THE LAST LANTERN*, `51.53s` | `1080×1920` | `30 fps`)

| Shot 01 — Establishing Bridge | Shot 02 — Medium Walk Cycle | Shot 03 — Discovery Reveal |
| :---: | :---: | :---: |
| ![Shot 01](05_output/previews/shot_01.png) | ![Shot 02](05_output/previews/shot_02.png) | ![Shot 03](05_output/previews/shot_03.png) |

| Shot 04 — Ren Close-Up | Shot 05 — Kuro Kneels & Replies | Shot 06 — Dawn Pull-Back |
| :---: | :---: | :---: |
| ![Shot 04](05_output/previews/shot_04.png) | ![Shot 05](05_output/previews/shot_05.png) | ![Shot 06](05_output/previews/shot_06.png) |

> **Known v1.0.1 Polish Backlog:** In Shot 06 (`05_output/previews/shot_06.png`), hide the handheld lantern layer on Kuro once the resting lantern is placed on the bridge so only one lantern appears in frame.
