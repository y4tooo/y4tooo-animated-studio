# Character Design Sheets — *THE LAST LANTERN* (`@y4toooo`)

> **Production Pipeline:** 100% Original Coded 2D Articulated Vector Animation (`PIL` / `NumPy` / `math`)  
> **Canvas Target:** `1080 × 1920` (9:16 Vertical Short, `30 fps`)  
> **Style:** Anime-Noir Silhouette & Rim Lighting — clean planar shapes, expressive eyes, warm amber key light against cool rain-slate night.

---

## 1. Unified Color Palette (Exact Hex Constants)

| Swatch Role | Hex | RGB | Usage |
| :--- | :--- | :--- | :--- |
| **Noir Midnight Sky** | `#0F141D` | `(15, 20, 29)` | Storm background top |
| **Bridge Horizon Mist** | `#253244` | `(37, 50, 68)` | Mid-depth atmospheric fog |
| **Dawn Horizon Wash** | `#E8A866` | `(232, 168, 102)` | `dawn_factor = 1.0` sky transition |
| **Kuro Charcoal Coat** | `#1B1F27` | `(27, 31, 39)` | Primary coat silhouette |
| **Kuro Coat Fold / Inner** | `#2A303C` | `(42, 48, 60)` | Layered lapel & shadow contrast |
| **Kuro Amber Scarf** | `#E09132` | `(224, 145, 50)` | Signature moving color anchor |
| **Lantern Brass Frame** | `#B8863B` | `(184, 134, 59)` | Lantern cap, bars & bail handle |
| **Lantern Flame Core** | `#FFF0B8` | `(255, 240, 184)` | Incandescent center glow |
| **Lantern Halo Glow** | `#FFB347` | `(255, 179, 71)` | Volumetric warm light radius |
| **Ren Slate Hoodie/Coat** | `#3A4658` | `(58, 70, 88)` | Cooler, softer younger silhouette |
| **Ren Inner Trim** | `#505E73` | `(80, 94, 115)` | Cuffs, collar & pocket accents |
| **Skin Tone (Cool Night)** | `#D8C3B2` | `(216, 195, 178)` | Neutral lit skin under rain/moon |
| **Ink Hair & Outlines** | `#0E1117` | `(14, 17, 23)` | Hair mass, shoes & crisp ink lines |
| **Cool Moon Rim Light** | `#9EC0E6` | `(158, 192, 230)` | Back-edge moonlight separation |
| **Warm Key Rim Light** | `#FFCA7A` | `(255, 202, 122)` | Lantern-side silhouette pop |
| **Burnt Match Ember** | `#FF7336` | `(255, 115, 54)` | Ren's dying spark accent |

---

## 2. KURO — The Night Traveler

- **Archetype:** Tired, steady, grounded adult traveler carrying a heavy brass lantern across a rain-swept stone bridge.
- **Proportions:** **6.5-head anime-noir figure** (base rig height = `420 px` at `scale = 1.0`).
  - Head height: `64 px` (`H_u = 64`), oval width: `50 px`
  - Neck: `22 px`
  - Torso (`pelvis → chest`): `138 px` (shoulders `86 px`, waist `62 px`)
  - Upper leg (`hip → knee`): `98 px`
  - Lower leg (`knee → ankle`): `98 px`
  - Upper arm (`shoulder → elbow`): `66 px`
  - Forearm (`elbow → wrist`): `64 px`
  - Long coat hem: reaches `~0.62` down the lower leg (`+158 px` below pelvis), split into 3 trailing sway segments.
- **Silhouette Anchors:** Sweeping split-tail charcoal coat, multi-segment wind-swept amber scarf (`#E09132`), tousled ink hair locks, heavy brass cage lantern swinging from the front wrist.
- **Joint Hierarchy:**
  ```text
  root (x, y — ground contact midpoint)
  └── pelvis (bobbing vertically during walk cycle)
      ├── hip_L → knee_L → ankle_L → boot_L
      ├── hip_R → knee_R → ankle_R → boot_R
      └── spine (slight forward lean: 6° walk, 18° kneel, 10° hold_out)
          ├── coat_tail_chain (3-segment sinusoidal drag behind hips)
          ├── neck → head (breathing nod + slight tilt)
          │   ├── hair_back → face → eyes/brows/mouth → hair_front
          ├── scarf_knot → scarf_seg_1 → scarf_seg_2 → scarf_seg_3
          ├── shoulder_back → elbow_back → wrist_back
          └── shoulder_front → elbow_front → wrist_front → lantern_handle → lantern_body
  ```
- **Prop — The Brass Lantern:**
  - Dimensions (`scale = 1.0`): `28 × 46 px` hexagonal glass cage, brass dome cap, top ring bail swinging with pendulum physics (`θ = -0.14 * sin(t * 2.4)` during walk).
  - Inner flame: layered teardrop (`#FFB347` outer halo → `#FFF0B8` flickering core), scaled dynamically by `lantern_glow` (`0.0 → 1.4`).
- **Pose States:**
  - `walk`: opposite arm/leg sinusoidal swing (`knee` flexion up to `38°` on pass-through), forward lantern hand steadier than rear arm.
  - `idle`: subtle chest breath (`±2 px`), gentle scarf drift, calm grounded stance.
  - `kneel`: lowered pelvis (`-90 px`), bent front knee (`90°`), torso pitched gently forward toward Ren.
  - `hold_out`: front arm extended horizontally toward Ren, offering the glowing lantern.
- **Expression States:**
  - `neutral`: heavy-lidded calm eyes, level straight brows, relaxed flat mouth line.
  - `weary`: slightly drooping upper eyelids, soft inner brow tilt, slight downward mouth curve.
  - `surprised`: wider iris & upper lid lift, raised brows, small oval open mouth.
  - `soft_smile`: slightly relaxed eyes, softened brows, subtle upward mouth arc.

---

## 3. REN — The Younger Self

- **Archetype:** Smaller, questioning reflection waiting beside a dim lamppost on the wet bridge with a burnt-out matchstick.
- **Proportions:** **5.5-head anime-noir figure** (base rig height = `320 px` at `scale = 1.0`, ~76% of Kuro's height for immediate emotional contrast).
  - Head height: `58 px`, oval width: `48 px`
  - Neck: `18 px`
  - Torso (`pelvis → chest`): `96 px` (shoulders `68 px`, oversized hoodie hem `78 px`)
  - Upper leg (`hip → knee`): `74 px`
  - Lower leg (`knee → ankle`): `74 px`
  - Upper arm (`shoulder → elbow`): `52 px`
  - Forearm (`elbow → wrist`): `50 px`
- **Silhouette Anchors:** Slightly oversized muted slate hoodie/coat (`#3A4658`), soft hood bunched behind the neck, smaller bare hands, tiny wooden matchstick with dying ember tip (`#FF7336`), rounder expressive eyes.
- **Joint Hierarchy:**
  ```text
  root (x, y — ground contact or seated bench/curb baseline)
  └── pelvis
      ├── hip_L → knee_L → ankle_L → sneaker_L
      ├── hip_R → knee_R → ankle_R → sneaker_R
      └── spine (slight protective hunch when sitting)
          ├── hoodie_hem (soft flared silhouette)
          ├── neck → head (larger head-to-body ratio, frequent upward tilt)
          │   ├── hair_back → face → eyes/brows/mouth → hair_front
          ├── shoulder_back → elbow_back → wrist_back
          └── shoulder_front → elbow_front → wrist_front → burnt_matchstick
  ```
- **Prop — The Burnt Matchstick:**
  - `24 px` slender pale wood shaft with charred tip (`#1C1A19`) and tiny pulsing ember speck (`#FF7336`), optional faint curl of smoke rising vertically.
- **Pose States:**
  - `sit`: knees tucked gently upward, back angled lightly against lamppost base, head tilted up toward Kuro.
  - `stand`: smaller upright stance facing Kuro, hands relaxed or holding match near chest.
  - `reach`: front arm lifted slightly outward toward the warm lantern light.
- **Expression States:**
  - `questioning`: wide observant eyes, uneven slight brow raise, small parted mouth.
  - `sad`: lowered eyelids, upturned inner brows, soft downturned mouth.
  - `neutral`: calm listening eyes, flat brow, relaxed mouth.
  - `soft_smile`: warm lifted mouth curve, brightened catchlights in eyes.

---

## 4. Lighting & Rim Separation Rules
Every character render applies **two thin directional edge highlights** so dark clothing reads effortlessly against midnight noir backgrounds:
1. **Cool Moon Rim (`#9EC0E6`, `1.5–2 px`):** Painted along the *back/top* silhouette edge (hair crown, rear shoulder, outer coat trail).
2. **Warm Lantern Rim (`#FFCA7A`, `1.5–2.5 px`):** Painted along the *front/facing* edge nearest the active lantern glow (cheek contour, scarf fold, front sleeve, knee edge).
3. **Ground Contact Shadow:** Soft translucent oval (`rgba(8, 10, 16, 0.55)`) directly under shoes/seated hips, plus warm amber bounce tint when `lantern_glow > 0.4`.
