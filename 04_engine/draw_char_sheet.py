"""Generate a crisp 1600x900 portfolio-grade character sheet PNG for THE LAST LANTERN (@y4toooo).

Draws KURO (front view, profile walk, 4 expression heads, brass lantern prop)
and REN (standing pose, seated pose with burnt matchstick, 3 expression heads)
plus exact color palette swatches — 100% coded with Pillow & Gaussian volumetric glow.

Output:
  studio_v2/05_output/previews/character_sheet.png
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT_PNG = ROOT / "05_output" / "previews" / "character_sheet.png"

W, H = 1600, 900

# Unified exact palette from CHARACTER_SHEETS.md
C_BG = (15, 20, 29)
C_PANEL = (22, 29, 41)
C_BORDER = (52, 64, 84)
C_TEXT = (242, 245, 249)
C_MUTED = (154, 168, 188)

C_KURO_COAT = (27, 31, 39)
C_KURO_FOLD = (42, 48, 60)
C_SCARF = (224, 145, 50)
C_BRASS = (184, 134, 59)
C_FLAME_CORE = (255, 240, 184)
C_FLAME_HALO = (255, 179, 71)

C_REN_COAT = (58, 70, 88)
C_REN_TRIM = (80, 94, 115)
C_SKIN = (216, 195, 178)
C_INK = (14, 17, 23)
C_RIM_COOL = (158, 192, 230)
C_RIM_WARM = (255, 202, 122)
C_EMBER = (255, 115, 54)

FONT_SERIF_LG = ImageFont.truetype(r"C:\Windows\Fonts\georgiab.ttf", 40)
FONT_SERIF_MD = ImageFont.truetype(r"C:\Windows\Fonts\georgiab.ttf", 26)
FONT_SANS_SM = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 18)
FONT_SANS_XS = ImageFont.truetype(r"C:\Windows\Fonts\segoeui.ttf", 14)


def add_soft_glow(base: Image.Image, cx: float, cy: float, radius: float, color: tuple[int, int, int], alpha: int) -> None:
    glow = Image.new("RGBA", base.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((cx - radius, cy - radius, cx + radius, cy + radius), fill=(*color, alpha))
    glow = glow.filter(ImageFilter.GaussianBlur(radius=max(6, radius * 0.45)))
    base.alpha_composite(glow)


def draw_lantern(base: Image.Image, draw: ImageDraw.ImageDraw, cx: float, cy: float, s: float = 1.0) -> None:
    # Real volumetric Gaussian amber halo
    add_soft_glow(base, cx, cy + 2 * s, 64 * s, C_FLAME_HALO, 95)
    add_soft_glow(base, cx, cy + 2 * s, 28 * s, C_FLAME_CORE, 130)
    # Bail handle
    draw.arc((cx - 11 * s, cy - 37 * s, cx + 11 * s, cy - 15 * s), 180, 360, fill=C_BRASS, width=max(2, int(2.6 * s)))
    # Top cap
    draw.polygon(
        [(cx - 16 * s, cy - 18 * s), (cx + 16 * s, cy - 18 * s), (cx + 9 * s, cy - 26 * s), (cx - 9 * s, cy - 26 * s)],
        fill=C_BRASS,
    )
    # Glass cage body
    draw.rounded_rectangle(
        (cx - 14 * s, cy - 18 * s, cx + 14 * s, cy + 20 * s),
        radius=int(4 * s),
        fill=(56, 42, 26, 235),
        outline=C_BRASS,
        width=max(2, int(2.5 * s)),
    )
    # Inner flame teardrop
    draw.ellipse((cx - 7.5 * s, cy - 7 * s, cx + 7.5 * s, cy + 12 * s), fill=C_FLAME_HALO)
    draw.ellipse((cx - 4.0 * s, cy - 3 * s, cx + 4.0 * s, cy + 9 * s), fill=C_FLAME_CORE)
    # Cage ribs
    draw.line((cx - 5 * s, cy - 18 * s, cx - 5 * s, cy + 20 * s), fill=C_BRASS, width=max(1, int(1.6 * s)))
    draw.line((cx + 5 * s, cy - 18 * s, cx + 5 * s, cy + 20 * s), fill=C_BRASS, width=max(1, int(1.6 * s)))
    # Base plate
    draw.rounded_rectangle((cx - 16 * s, cy + 18 * s, cx + 16 * s, cy + 25 * s), radius=int(2 * s), fill=C_BRASS)


def draw_expr_head(draw: ImageDraw.ImageDraw, cx: float, cy: float, r: float, expr: str, who: str) -> None:
    # Back hair volume (slightly wider for Ren's softer silhouette)
    hp = 1.14 if who == "kuro" else 1.18
    draw.ellipse((cx - r * hp, cy - r * 1.12, cx + r * hp, cy + r * 0.42), fill=C_INK)
    # Side hair tufts framing cheeks
    draw.polygon([(cx - r * 1.06, cy - r * 0.25), (cx - r * 0.72, cy + r * 0.45), (cx - r * 0.62, cy - r * 0.25)], fill=C_INK)
    draw.polygon([(cx + r * 1.06, cy - r * 0.25), (cx + r * 0.72, cy + r * 0.45), (cx + r * 0.62, cy - r * 0.25)], fill=C_INK)
    # Face oval
    draw.ellipse((cx - r * 0.76, cy - r * 0.80, cx + r * 0.76, cy + r * 0.90), fill=C_SKIN, outline=C_INK, width=2)
    # Soft rim highlights along cheek contours
    draw.arc((cx - r * 0.76, cy - r * 0.80, cx + r * 0.76, cy + r * 0.90), 145, 225, fill=C_RIM_COOL, width=2)
    draw.arc((cx - r * 0.76, cy - r * 0.80, cx + r * 0.76, cy + r * 0.90), 320, 40, fill=C_RIM_WARM, width=2)
    # Solid anime crown cap so zero weird forehead gaps appear
    draw.pieslice((cx - r * 1.06, cy - r * 1.16, cx + r * 1.06, cy + r * 0.04), 180, 360, fill=C_INK)
    # Clean downward bangs framing forehead
    bangs = [
        [(cx - r * 0.96, cy - r * 0.56), (cx - r * 0.54, cy - r * 0.58), (cx - r * 0.70, cy - r * 0.08)],
        [(cx - r * 0.60, cy - r * 0.60), (cx - r * 0.14, cy - r * 0.62), (cx - r * 0.34, cy - r * 0.14)],
        [(cx - r * 0.18, cy - r * 0.62), (cx + r * 0.28, cy - r * 0.62), (cx + r * 0.06, cy - r * 0.12)],
        [(cx + r * 0.24, cy - r * 0.60), (cx + r * 0.70, cy - r * 0.58), (cx + r * 0.44, cy - r * 0.14)],
        [(cx + r * 0.62, cy - r * 0.56), (cx + r * 0.98, cy - r * 0.50), (cx + r * 0.74, cy - r * 0.06)],
    ]
    for poly in bangs:
        draw.polygon(poly, fill=C_INK)
    # Subtle cool rim highlight arc on hair crown
    draw.arc((cx - r * 1.02, cy - r * 1.12, cx + r * 1.02, cy + r * 0.02), 198, 290, fill=C_RIM_COOL, width=2)

    # Eyes + brows + mouth per expression
    ey = cy + r * 0.16
    ex_off = r * 0.29
    ew = r * (0.14 if who == "kuro" else 0.16)
    eh = r * (0.10 if expr in ("neutral", "weary", "sad") else 0.13)
    if who == "ren" and expr in ("questioning", "soft_smile"):
        eh *= 1.15
    for side in (-1, 1):
        ex = cx + side * ex_off
        draw.ellipse((ex - ew, ey - eh, ex + ew, ey + eh), fill=(244, 246, 249), outline=C_INK, width=1)
        draw.ellipse((ex - ew * 0.52, ey - eh * 0.62, ex + ew * 0.52, ey + eh * 0.68), fill=C_INK)
        draw.ellipse((ex - ew * 0.22, ey - eh * 0.46, ex + ew * 0.10, ey - eh * 0.12), fill=(255, 255, 255))
        if expr in ("weary", "sad", "neutral"):
            draw.line((ex - ew * 1.05, ey - eh * 0.72, ex + ew * 1.05, ey - eh * 0.72), fill=C_INK, width=2)

    by = ey - r * 0.20
    if expr == "neutral":
        draw.line((cx - ex_off - 6, by, cx - ex_off + 6, by), fill=C_INK, width=2)
        draw.line((cx + ex_off - 6, by, cx + ex_off + 6, by), fill=C_INK, width=2)
    elif expr in ("weary", "sad"):
        draw.line((cx - ex_off - 6, by + 2, cx - ex_off + 6, by - 2), fill=C_INK, width=2)
        draw.line((cx + ex_off - 6, by - 2, cx + ex_off + 6, by + 2), fill=C_INK, width=2)
    elif expr == "surprised":
        draw.arc((cx - ex_off - 7, by - 7, cx - ex_off + 7, by + 2), 190, 350, fill=C_INK, width=2)
        draw.arc((cx + ex_off - 7, by - 7, cx + ex_off + 7, by + 2), 190, 350, fill=C_INK, width=2)
    elif expr == "questioning":
        draw.line((cx - ex_off - 6, by + 2, cx - ex_off + 6, by), fill=C_INK, width=2)
        draw.line((cx + ex_off - 6, by - 3, cx + ex_off + 6, by - 6), fill=C_INK, width=2)
    elif expr == "soft_smile":
        draw.arc((cx - ex_off - 6, by - 3, cx - ex_off + 6, by + 4), 190, 350, fill=C_INK, width=2)
        draw.arc((cx + ex_off - 6, by - 3, cx + ex_off + 6, by + 4), 190, 350, fill=C_INK, width=2)

    my = cy + r * 0.56
    if expr == "neutral":
        draw.line((cx - 7, my, cx + 7, my), fill=C_INK, width=2)
    elif expr in ("weary", "sad"):
        draw.arc((cx - 8, my - 1, cx + 8, my + 8), 200, 340, fill=C_INK, width=2)
    elif expr in ("surprised", "questioning"):
        draw.ellipse((cx - 3.5, my - 2.5, cx + 3.5, my + 3.5), fill=(92, 58, 52), outline=C_INK, width=1)
    elif expr == "soft_smile":
        draw.arc((cx - 9, my - 5, cx + 9, my + 5), 15, 165, fill=C_INK, width=2)


def draw_kuro_full(base: Image.Image, draw: ImageDraw.ImageDraw, x: float, y: float, scale: float = 1.0, profile: bool = False) -> None:
    s = scale
    # Soft contact shadow
    draw.ellipse((x - 54 * s, y - 9 * s, x + 54 * s, y + 9 * s), fill=(8, 10, 16, 175))
    # Legs / boots
    if not profile:
        draw.line((x - 16 * s, y - 168 * s, x - 20 * s, y - 8 * s), fill=C_INK, width=int(20 * s))
        draw.line((x + 16 * s, y - 168 * s, x + 20 * s, y - 8 * s), fill=C_INK, width=int(20 * s))
    else:
        draw.line((x - 6 * s, y - 168 * s, x - 34 * s, y - 8 * s), fill=C_INK, width=int(19 * s))
        draw.line((x + 8 * s, y - 168 * s, x + 36 * s, y - 8 * s), fill=C_INK, width=int(19 * s))
    # Scarf trailing tail behind coat
    if profile:
        scarf_pts = [
            (x - 12 * s, y - 302 * s),
            (x - 64 * s, y - 282 * s),
            (x - 122 * s, y - 266 * s),
            (x - 108 * s, y - 246 * s),
            (x - 52 * s, y - 260 * s),
            (x - 8 * s, y - 282 * s),
        ]
        draw.polygon(scarf_pts, fill=C_SCARF, outline=C_INK)
    else:
        scarf_pts = [
            (x - 24 * s, y - 296 * s),
            (x - 60 * s, y - 246 * s),
            (x - 44 * s, y - 236 * s),
            (x - 10 * s, y - 280 * s),
        ]
        draw.polygon(scarf_pts, fill=C_SCARF, outline=C_INK)
    # Coat silhouette with rounded shoulders
    if not profile:
        coat = [
            (x - 42 * s, y - 298 * s),
            (x - 24 * s, y - 310 * s),
            (x + 24 * s, y - 310 * s),
            (x + 42 * s, y - 298 * s),
            (x + 56 * s, y - 92 * s),
            (x + 22 * s, y - 82 * s),
            (x, y - 118 * s),
            (x - 22 * s, y - 82 * s),
            (x - 56 * s, y - 92 * s),
        ]
        draw.polygon(coat, fill=C_KURO_COAT, outline=C_INK)
        draw.polygon([(x - 22 * s, y - 302 * s), (x, y - 236 * s), (x + 22 * s, y - 302 * s)], fill=C_KURO_FOLD)
        draw.line((x - 42 * s, y - 298 * s, x - 56 * s, y - 92 * s), fill=C_RIM_COOL, width=2)
        draw.line((x + 42 * s, y - 298 * s, x + 56 * s, y - 92 * s), fill=C_RIM_WARM, width=2)
        # Arms
        draw.line((x - 42 * s, y - 292 * s, x - 56 * s, y - 188 * s), fill=C_KURO_COAT, width=int(18 * s))
        draw.line((x + 42 * s, y - 292 * s, x + 68 * s, y - 210 * s), fill=C_KURO_COAT, width=int(18 * s))
        draw.ellipse((x - 63 * s, y - 196 * s, x - 49 * s, y - 180 * s), fill=C_SKIN)
        draw.ellipse((x + 60 * s, y - 218 * s, x + 76 * s, y - 202 * s), fill=C_SKIN)
        draw_lantern(base, draw, x + 68 * s, y - 166 * s, s=0.92 * s)
    else:
        coat = [
            (x - 26 * s, y - 302 * s),
            (x + 20 * s, y - 300 * s),
            (x + 36 * s, y - 102 * s),
            (x - 8 * s, y - 94 * s),
            (x - 68 * s, y - 82 * s),
            (x - 36 * s, y - 220 * s),
        ]
        draw.polygon(coat, fill=C_KURO_COAT, outline=C_INK)
        draw.line((x - 26 * s, y - 302 * s, x - 68 * s, y - 82 * s), fill=C_RIM_COOL, width=2)
        draw.line((x + 20 * s, y - 300 * s, x + 36 * s, y - 102 * s), fill=C_RIM_WARM, width=2)
        draw.line((x + 8 * s, y - 286 * s, x + 58 * s, y - 226 * s), fill=C_KURO_COAT, width=int(17 * s))
        draw.ellipse((x + 51 * s, y - 234 * s, x + 67 * s, y - 218 * s), fill=C_SKIN)
        draw_lantern(base, draw, x + 60 * s, y - 184 * s, s=0.92 * s)
    # Neck wrap scarf
    draw.rounded_rectangle((x - 26 * s, y - 314 * s, x + 26 * s, y - 286 * s), radius=int(8 * s), fill=C_SCARF, outline=C_INK, width=2)
    draw.rectangle((x - 10 * s, y - 328 * s, x + 10 * s, y - 308 * s), fill=C_SKIN)
    draw_expr_head(draw, x, y - 356 * s, 30 * s, "neutral", "kuro")


def draw_ren_full(base: Image.Image, draw: ImageDraw.ImageDraw, x: float, y: float, scale: float = 1.0, seated: bool = False) -> None:
    s = scale
    if not seated:
        draw.ellipse((x - 42 * s, y - 9 * s, x + 42 * s, y + 9 * s), fill=(8, 10, 16, 165))
        draw.line((x - 13 * s, y - 122 * s, x - 16 * s, y - 8 * s), fill=C_INK, width=int(16 * s))
        draw.line((x + 13 * s, y - 122 * s, x + 16 * s, y - 8 * s), fill=C_INK, width=int(16 * s))
        # Oversized rounded slate hoodie
        body = [
            (x - 30 * s, y - 220 * s),
            (x + 30 * s, y - 220 * s),
            (x + 42 * s, y - 208 * s),
            (x + 48 * s, y - 98 * s),
            (x - 48 * s, y - 98 * s),
            (x - 42 * s, y - 208 * s),
        ]
        draw.polygon(body, fill=C_REN_COAT, outline=C_INK)
        draw.rectangle((x - 48 * s, y - 110 * s, x + 48 * s, y - 98 * s), fill=C_REN_TRIM, outline=C_INK)
        draw.line((x - 42 * s, y - 208 * s, x - 48 * s, y - 98 * s), fill=C_RIM_WARM, width=2)
        draw.line((x + 42 * s, y - 208 * s, x + 48 * s, y - 98 * s), fill=C_RIM_COOL, width=2)
        # Arms
        draw.line((x - 36 * s, y - 206 * s, x - 46 * s, y - 130 * s), fill=C_REN_COAT, width=int(15 * s))
        draw.line((x + 36 * s, y - 206 * s, x + 46 * s, y - 130 * s), fill=C_REN_COAT, width=int(15 * s))
        draw.ellipse((x - 53 * s, y - 136 * s, x - 39 * s, y - 122 * s), fill=C_SKIN)
        draw.ellipse((x + 39 * s, y - 136 * s, x + 53 * s, y - 122 * s), fill=C_SKIN)
        # Burnt matchstick + soft ember glow
        draw.line((x - 48 * s, y - 128 * s, x - 64 * s, y - 152 * s), fill=(210, 185, 148), width=3)
        add_soft_glow(base, x - 64 * s, y - 152 * s, 14 * s, C_EMBER, 150)
        draw.ellipse((x - 67.5 * s, y - 155.5 * s, x - 60.5 * s, y - 148.5 * s), fill=C_EMBER)
        draw.rectangle((x - 9 * s, y - 236 * s, x + 9 * s, y - 216 * s), fill=C_SKIN)
        draw_expr_head(draw, x, y - 266 * s, 29 * s, "questioning", "ren")
    else:
        # Seated pose flush on wet curb shadow
        draw.ellipse((x - 52 * s, y - 8 * s, x + 52 * s, y + 8 * s), fill=(8, 10, 16, 170))
        # Tucked legs
        draw.line((x - 4 * s, y - 20 * s, x - 44 * s, y - 76 * s), fill=C_INK, width=int(17 * s))
        draw.line((x - 44 * s, y - 76 * s, x - 52 * s, y - 6 * s), fill=C_INK, width=int(16 * s))
        draw.line((x + 8 * s, y - 20 * s, x - 26 * s, y - 70 * s), fill=C_INK, width=int(17 * s))
        draw.line((x - 26 * s, y - 70 * s, x - 34 * s, y - 6 * s), fill=C_INK, width=int(16 * s))
        # Hunched hoodie body sitting firmly at ground line
        body = [
            (x - 16 * s, y - 126 * s),
            (x + 26 * s, y - 124 * s),
            (x + 36 * s, y - 8 * s),
            (x - 18 * s, y - 8 * s),
        ]
        draw.polygon(body, fill=C_REN_COAT, outline=C_INK)
        draw.line((x + 26 * s, y - 124 * s, x + 36 * s, y - 8 * s), fill=C_RIM_COOL, width=2)
        draw.line((x - 16 * s, y - 126 * s, x - 18 * s, y - 8 * s), fill=C_RIM_WARM, width=2)
        # Arm reaching forward with dying match
        draw.line((x - 10 * s, y - 110 * s, x - 58 * s, y - 108 * s), fill=C_REN_COAT, width=int(15 * s))
        draw.ellipse((x - 65 * s, y - 115 * s, x - 51 * s, y - 101 * s), fill=C_SKIN)
        draw.line((x - 58 * s, y - 110 * s, x - 78 * s, y - 130 * s), fill=(210, 185, 148), width=3)
        add_soft_glow(base, x - 78 * s, y - 130 * s, 16 * s, C_EMBER, 165)
        draw.ellipse((x - 82 * s, y - 134 * s, x - 74 * s, y - 126 * s), fill=C_EMBER)
        draw.rectangle((x - 4 * s, y - 142 * s, x + 12 * s, y - 124 * s), fill=C_SKIN)
        draw_expr_head(draw, x + 2 * s, y - 170 * s, 28 * s, "sad", "ren")


def main() -> int:
    OUT_PNG.parent.mkdir(parents=True, exist_ok=True)
    im = Image.new("RGBA", (W, H), (*C_BG, 255))
    draw = ImageDraw.Draw(im, "RGBA")

    # Header
    draw.text((48, 30), "THE LAST LANTERN  —  Character Design Sheet", font=FONT_SERIF_LG, fill=C_TEXT)
    draw.text((48, 82), "100% Original Coded 2D Articulated Rigs  ·  @y4toooo  ·  Anime-Noir Silhouette & Rim Lighting", font=FONT_SANS_SM, fill=C_MUTED)
    draw.line((48, 118, W - 48, 118), fill=C_FLAME_HALO, width=2)

    # Left Card: KURO
    draw.rounded_rectangle((48, 140, 838, 735), radius=14, fill=C_PANEL, outline=C_BORDER, width=2)
    draw.text((74, 158), "KURO", font=FONT_SERIF_MD, fill=C_FLAME_HALO)
    draw.text((168, 166), "Adult Traveler  ·  6.5-Head Rig  ·  420px base", font=FONT_SANS_SM, fill=C_MUTED)
    draw_kuro_full(im, draw, 195, 625, scale=0.96, profile=False)
    draw_kuro_full(im, draw, 445, 625, scale=0.96, profile=True)
    draw.text((156, 650), "Front View", font=FONT_SANS_XS, fill=C_MUTED)
    draw.text((400, 650), "Profile Walk", font=FONT_SANS_XS, fill=C_MUTED)

    # Kuro Expressions
    draw.text((612, 212), "EXPRESSIONS", font=FONT_SANS_XS, fill=C_FLAME_HALO)
    for ex, lbl, ex_x, ex_y in [
        ("neutral", "Neutral", 640, 290),
        ("weary", "Weary", 756, 290),
        ("surprised", "Surprised", 640, 405),
        ("soft_smile", "Soft Smile", 756, 405),
    ]:
        draw_expr_head(draw, ex_x, ex_y, 26, ex, "kuro")
        draw.text((ex_x - 30, ex_y + 38), lbl, font=FONT_SANS_XS, fill=C_MUTED)

    # Lantern Prop Showcase (real volumetric Gaussian halo!)
    draw.text((634, 495), "BRASS LANTERN", font=FONT_SANS_XS, fill=C_FLAME_HALO)
    draw_lantern(im, draw, 696, 592, s=1.45)

    # Right Card: REN
    draw.rounded_rectangle((864, 140, 1552, 735), radius=14, fill=C_PANEL, outline=C_BORDER, width=2)
    draw.text((890, 158), "REN", font=FONT_SERIF_MD, fill=C_RIM_COOL)
    draw.text((968, 166), "Younger Self  ·  5.5-Head Rig  ·  320px base", font=FONT_SANS_SM, fill=C_MUTED)
    draw_ren_full(im, draw, 1005, 625, scale=1.08, seated=False)
    draw_ren_full(im, draw, 1218, 625, scale=1.08, seated=True)
    draw.text((968, 650), "Stand Pose", font=FONT_SANS_XS, fill=C_MUTED)
    draw.text((1166, 650), "Seated + Match", font=FONT_SANS_XS, fill=C_MUTED)

    # Ren Expressions
    draw.text((1378, 212), "EXPRESSIONS", font=FONT_SANS_XS, fill=C_RIM_COOL)
    for ex, lbl, ex_x, ex_y in [
        ("questioning", "Questioning", 1432, 300),
        ("sad", "Sad", 1432, 430),
        ("soft_smile", "Soft Smile", 1432, 560),
    ]:
        draw_expr_head(draw, ex_x, ex_y, 28, ex, "ren")
        draw.text((ex_x - 36, ex_y + 42), lbl, font=FONT_SANS_XS, fill=C_MUTED)

    # Bottom Palette Swatch Bar (clean generous spacing)
    draw.rounded_rectangle((48, 756, W - 48, 868), radius=12, fill=C_PANEL, outline=C_BORDER, width=2)
    draw.text((74, 770), "UNIFIED COLOR PALETTE", font=FONT_SANS_XS, fill=C_FLAME_HALO)
    swatches = [
        ("Sky", "#0F141D", (15, 20, 29)),
        ("Mist", "#253244", (37, 50, 68)),
        ("Dawn", "#E8A866", (232, 168, 102)),
        ("K. Coat", "#1B1F27", (27, 31, 39)),
        ("Scarf", "#E09132", (224, 145, 50)),
        ("Brass", "#B8863B", (184, 134, 59)),
        ("Flame", "#FFB347", (255, 179, 71)),
        ("R. Coat", "#3A4658", (58, 70, 88)),
        ("Skin", "#D8C3B2", (216, 195, 178)),
        ("Cool Rim", "#9EC0E6", (158, 192, 230)),
        ("Warm", "#FFCA7A", (255, 202, 122)),
        ("Ember", "#FF7336", (255, 115, 54)),
    ]
    sx = 68
    step = 123
    for name, hx, rgb in swatches:
        draw.rounded_rectangle((sx, 798, sx + 36, 838), radius=6, fill=rgb, outline=(120, 130, 148), width=1)
        draw.text((sx + 44, 799), name, font=FONT_SANS_XS, fill=C_TEXT)
        draw.text((sx + 44, 819), hx, font=FONT_SANS_XS, fill=C_MUTED)
        sx += step

    im.convert("RGB").save(OUT_PNG)
    print(f"Character sheet saved: {OUT_PNG} ({W}x{H})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
