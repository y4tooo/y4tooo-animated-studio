"""Articulated 2D anime-noir character rigs for THE LAST LANTERN (@y4toooo).

Zero external image assets — 100% procedural Pillow vector geometry with:
- Jointed limbs (hip -> knee -> ankle, shoulder -> elbow -> wrist)
- Multi-segment wind-driven scarf & coat-tail cloth physics
- Blinking eyes, expression-driven eyebrows, lip-sync mouth
- Swinging brass lantern with flickering glass-pane flame (KURO)
- Burnt matchstick with glowing ember (REN)
- Subtle cool/amber rim-lighting strokes for cinematic noir separation
"""

from __future__ import annotations

import math
from typing import Tuple

from PIL import ImageDraw

RGBA = Tuple[int, int, int, int]

# Shared character color palettes (aligned to noir bridge lighting)
KURO_COAT = (31, 36, 48, 255)
KURO_COAT_DARK = (18, 21, 30, 255)
KURO_COAT_EDGE = (46, 54, 72, 255)
KURO_PANTS = (20, 23, 32, 255)
KURO_BOOTS = (12, 14, 20, 255)
KURO_SKIN = (218, 198, 179, 255)
KURO_SKIN_SHADE = (176, 152, 132, 255)
KURO_HAIR = (17, 20, 27, 255)
KURO_SCARF = (216, 138, 42, 255)
KURO_SCARF_HI = (255, 186, 86, 255)
KURO_SCARF_SHADE = (154, 90, 24, 255)
BRASS_DARK = (120, 84, 34, 255)
BRASS_HI = (205, 156, 76, 255)
FLAME_OUTER = (255, 164, 54, 235)
FLAME_CORE = (255, 244, 188, 255)

REN_COAT = (49, 59, 78, 255)
REN_COAT_DARK = (30, 37, 50, 255)
REN_COAT_TRIM = (108, 128, 158, 255)
REN_PANTS = (26, 31, 42, 255)
REN_BOOTS = (16, 19, 26, 255)
REN_SKIN = (224, 205, 188, 255)
REN_SKIN_SHADE = (182, 158, 140, 255)
REN_HAIR = (22, 27, 38, 255)

RIM_COOL = (146, 176, 214, 145)
RIM_AMBER = (255, 196, 112, 190)


def _rot(dx: float, dy: float, angle: float) -> Tuple[float, float]:
    ca, sa = math.cos(angle), math.sin(angle)
    return dx * ca - dy * sa, dx * sa + dy * ca


def _tapered_limb(
    draw: ImageDraw.ImageDraw,
    p0: Tuple[float, float],
    p1: Tuple[float, float],
    w0: float,
    w1: float,
    fill: RGBA,
    rim_color: RGBA | None = None,
    rim_side: float = 1.0,
) -> None:
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    length = math.hypot(dx, dy)
    if length < 1e-3:
        return
    nx, ny = -dy / length, dx / length
    pts = [
        (p0[0] + nx * w0 * 0.5, p0[1] + ny * w0 * 0.5),
        (p0[0] - nx * w0 * 0.5, p0[1] - ny * w0 * 0.5),
        (p1[0] - nx * w1 * 0.5, p1[1] - ny * w1 * 0.5),
        (p1[0] + nx * w1 * 0.5, p1[1] + ny * w1 * 0.5),
    ]
    draw.polygon(pts, fill=fill)
    draw.ellipse((p0[0] - w0 * 0.48, p0[1] - w0 * 0.48, p0[0] + w0 * 0.48, p0[1] + w0 * 0.48), fill=fill)
    draw.ellipse((p1[0] - w1 * 0.48, p1[1] - w1 * 0.48, p1[0] + w1 * 0.48, p1[1] + w1 * 0.48), fill=fill)
    if rim_color is not None:
        rx0 = p0[0] + nx * rim_side * w0 * 0.48
        ry0 = p0[1] + ny * rim_side * w0 * 0.48
        rx1 = p1[0] + nx * rim_side * w1 * 0.48
        ry1 = p1[1] + ny * rim_side * w1 * 0.48
        draw.line((rx0, ry0, rx1, ry1), fill=rim_color, width=max(1, int(w1 * 0.14)))


def _blink_factor(t: float, period: float = 3.7, phase: float = 0.4) -> float:
    cyc = (t + phase) % period
    if cyc < 0.14:
        return abs(cyc - 0.07) / 0.07
    return 1.0


def _draw_ribbon(
    draw: ImageDraw.ImageDraw,
    pts: list[Tuple[float, float]],
    widths: list[float],
    fill: RGBA,
    highlight: RGBA | None = None,
) -> None:
    if len(pts) < 2:
        return
    left_side: list[Tuple[float, float]] = []
    right_side: list[Tuple[float, float]] = []
    for i, (px, py) in enumerate(pts):
        if i == 0:
            dx, dy = pts[1][0] - px, pts[1][1] - py
        elif i == len(pts) - 1:
            dx, dy = px - pts[i - 1][0], py - pts[i - 1][1]
        else:
            dx, dy = pts[i + 1][0] - pts[i - 1][0], pts[i + 1][1] - pts[i - 1][1]
        ln = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / ln, dx / ln
        hw = widths[i] * 0.5
        left_side.append((px + nx * hw, py + ny * hw))
        right_side.append((px - nx * hw, py - ny * hw))
    draw.polygon(left_side + list(reversed(right_side)), fill=fill)
    if highlight is not None:
        draw.line(left_side, fill=highlight, width=max(1, int(widths[0] * 0.16)))


def draw_lantern(
    draw: ImageDraw.ImageDraw,
    hx: float,
    hy: float,
    scale: float,
    t: float,
    glow: float = 1.0,
    swing_bias: float = 0.0,
) -> Tuple[float, float]:
    """Draws KURO's hanging brass lantern swinging from grip point (hx, hy).

    Returns the world coordinates (cx, cy) of the flame center for additive glow passes.
    """
    swing = swing_bias + 0.16 * math.sin(t * 2.55) + 0.04 * math.sin(t * 5.4)
    chain_len = 22 * scale
    px = hx + math.sin(swing) * chain_len
    py = hy + math.cos(swing) * chain_len

    # Grip ring & chain
    draw.line((hx, hy, px, py), fill=BRASS_DARK, width=max(1, int(2.5 * scale)))
    lw, lh = 28 * scale, 40 * scale

    def lp(dx: float, dy: float) -> Tuple[float, float]:
        rx, ry = _rot(dx, dy, -swing * 0.65)
        return px + rx, py + ry

    # Top dome cap
    cap = [lp(-lw * 0.72, 6 * scale), lp(-lw * 0.35, -3 * scale), lp(lw * 0.35, -3 * scale), lp(lw * 0.72, 6 * scale)]
    draw.polygon(cap, fill=BRASS_DARK, outline=BRASS_HI)
    # Lantern glass body
    glass = [lp(-lw * 0.52, 7 * scale), lp(lw * 0.52, 7 * scale), lp(lw * 0.42, lh), lp(-lw * 0.42, lh)]
    flick = 0.85 + 0.15 * math.sin(t * 14.3) + 0.08 * math.cos(t * 23.1)
    g = max(0.0, glow * flick)
    glass_col = (
        min(255, int(68 + 185 * g)),
        min(255, int(58 + 148 * g)),
        min(255, int(44 + 72 * g)),
        255,
    )
    draw.polygon(glass, fill=glass_col)
    # Inner flame teardrop
    fcx, fcy = lp(0.0, lh * 0.62)
    if g > 0.08:
        f_w = 7.5 * scale * (0.75 + 0.35 * min(1.2, g))
        f_h = 15.0 * scale * (0.75 + 0.35 * min(1.2, g))
        f_tip_x = fcx + math.sin(t * 11.2) * 2.5 * scale
        draw.ellipse((fcx - f_w, fcy - f_h * 0.55, fcx + f_w, fcy + f_h * 0.45), fill=FLAME_OUTER)
        draw.polygon(
            [(fcx - f_w * 0.55, fcy + f_h * 0.1), (f_tip_x, fcy - f_h * 0.95), (fcx + f_w * 0.55, fcy + f_h * 0.1)],
            fill=FLAME_OUTER,
        )
        draw.ellipse((fcx - f_w * 0.48, fcy - f_h * 0.38, fcx + f_w * 0.48, fcy + f_h * 0.25), fill=FLAME_CORE)

    # Cage bars + base plate
    draw.line((lp(-lw * 0.52, 7 * scale), lp(-lw * 0.42, lh)), fill=BRASS_DARK, width=max(1, int(2.5 * scale)))
    draw.line((lp(lw * 0.52, 7 * scale), lp(lw * 0.42, lh)), fill=BRASS_DARK, width=max(1, int(2.5 * scale)))
    draw.line((lp(0, 7 * scale), lp(0, lh)), fill=BRASS_DARK, width=max(1, int(1.6 * scale)))
    base = [lp(-lw * 0.58, lh), lp(lw * 0.58, lh), lp(lw * 0.48, lh + 8 * scale), lp(-lw * 0.48, lh + 8 * scale)]
    draw.polygon(base, fill=BRASS_DARK, outline=BRASS_HI)
    return fcx, fcy


def draw_kuro(
    draw: ImageDraw.ImageDraw,
    x: float,
    y: float,
    scale: float = 1.0,
    t: float = 0.0,
    pose: str = "walk",
    expression: str = "neutral",
    facing: int = 1,
    talking: float = 0.0,
    lantern_glow: float = 1.0,
) -> Tuple[float, float]:
    """Draws articulated KURO anchored at ground contact (x, y).

    Returns (lantern_x, lantern_y) so backgrounds/compositor can layer additive bloom.
    """
    f = 1.0 if facing >= 0 else -1.0
    s = scale
    breath = math.sin(t * 2.1) * 3.0 * s

    # Pose kinematics (grounded cleanly on y)
    if pose == "walk":
        cyc = t * 4.2
        bob = abs(math.sin(cyc)) * -10.0 * s
        hip_x, hip_y = x, y - 196 * s + bob
        lean = 0.12 * f
        th_f = math.sin(cyc) * 0.42 * f
        kn_f = max(0.0, -math.cos(cyc)) * 0.48 * f
        th_b = -math.sin(cyc) * 0.42 * f
        kn_b = max(0.0, math.cos(cyc)) * 0.48 * f
        sh_arm_f = (0.36 - 0.12 * math.sin(cyc)) * f
        el_arm_f = (-0.52 - 0.08 * math.cos(cyc)) * f
        sh_arm_b = (-0.28 + 0.25 * math.sin(cyc)) * f
        el_arm_b = -0.22 * f
    elif pose == "kneel":
        hip_x, hip_y = x - 12 * f * s, y - 128 * s + breath * 0.4
        lean = 0.20 * f
        th_f, kn_f = 1.15 * f, -1.15 * f
        th_b, kn_b = 0.28 * f, -1.45 * f
        sh_arm_f, el_arm_f = 0.68 * f, -0.34 * f
        sh_arm_b, el_arm_b = 0.18 * f, -0.68 * f
    elif pose == "hold_out":
        hip_x, hip_y = x, y - 194 * s + breath * 0.35
        lean = 0.10 * f
        th_f, kn_f = 0.14 * f, -0.08 * f
        th_b, kn_b = -0.16 * f, 0.08 * f
        sh_arm_f, el_arm_f = 1.05 * f, -0.25 * f
        sh_arm_b, el_arm_b = -0.12 * f, -0.20 * f
    else:  # idle
        hip_x, hip_y = x, y - 194 * s + breath * 0.35
        lean = 0.04 * f
        th_f, kn_f = 0.10 * f, -0.04 * f
        th_b, kn_b = -0.10 * f, 0.04 * f
        sh_arm_f, el_arm_f = 0.32 * f, -0.46 * f
        sh_arm_b, el_arm_b = -0.12 * f, -0.18 * f

    # Torso & head anchor
    torso_len = 138 * s
    sh_x = hip_x + math.sin(lean) * torso_len
    sh_y = hip_y - math.cos(lean) * torso_len + breath * 0.65
    neck_x = sh_x + math.sin(lean * 0.8) * 20 * s
    neck_y = sh_y - math.cos(lean * 0.8) * 20 * s
    head_tilt = (0.06 if expression == "weary" else -0.02 if expression == "soft_smile" else 0.02) * f
    head_tilt += 0.025 * math.sin(t * 1.4)
    head_x = neck_x + math.sin(head_tilt) * 32 * s
    head_y = neck_y - math.cos(head_tilt) * 32 * s

    # --- Back wind-swept amber scarf chain (6 segments) ---
    scarf_pts: list[Tuple[float, float]] = [(neck_x - 6 * f * s, neck_y + 10 * s)]
    for i in range(1, 7):
        wave = math.sin(t * 4.4 - i * 0.72) * (5.5 + i * 2.2) * s
        scarf_pts.append((neck_x - (14 + i * 26) * f * s, neck_y + 14 * s + i * 6.5 * s + wave))
    _draw_ribbon(
        draw,
        scarf_pts,
        [24 * s, 26 * s, 24 * s, 21 * s, 18 * s, 14 * s, 9 * s],
        fill=KURO_SCARF_SHADE,
        highlight=KURO_SCARF_HI if lantern_glow > 0.2 else None,
    )

    # --- Back sweeping coat tail ---
    sway = math.sin(t * 3.1) * 14 * s
    coat_back = [
        (sh_x - 24 * f * s, sh_y + 6 * s),
        (hip_x - 28 * f * s, hip_y + 8 * s),
        (hip_x - (68 + 14 * abs(math.sin(t * 2.2))) * f * s + sway * 0.5, y - 42 * s),
        (hip_x - 10 * f * s + sway * 0.25, y - 52 * s),
        (hip_x + 12 * f * s, hip_y + 16 * s),
    ]
    draw.polygon(coat_back, fill=KURO_COAT_DARK)

    # --- Back leg ---
    l_up, l_dn = 96 * s, 98 * s
    bk_x, bk_y = hip_x - 8 * f * s + math.sin(th_b) * l_up, hip_y + math.cos(th_b) * l_up
    ba_x, ba_y = bk_x + math.sin(th_b + kn_b) * l_dn, bk_y + math.cos(th_b + kn_b) * l_dn
    _tapered_limb(draw, (hip_x - 6 * f * s, hip_y), (bk_x, bk_y), 36 * s, 28 * s, KURO_COAT_DARK)
    _tapered_limb(draw, (bk_x, bk_y), (ba_x, ba_y), 26 * s, 20 * s, KURO_BOOTS)
    draw.polygon(
        [(ba_x - 10 * f * s, ba_y - 4 * s), (ba_x + 30 * f * s, ba_y + 4 * s), (ba_x + 28 * f * s, ba_y + 14 * s), (ba_x - 12 * f * s, ba_y + 14 * s)],
        fill=KURO_BOOTS,
    )

    # --- Back arm ---
    a_up, a_dn = 68 * s, 66 * s
    be_x, be_y = sh_x - 12 * f * s + math.sin(sh_arm_b) * a_up, sh_y + 10 * s + math.cos(sh_arm_b) * a_up
    bw_x, bw_y = be_x + math.sin(sh_arm_b + el_arm_b) * a_dn, be_y + math.cos(sh_arm_b + el_arm_b) * a_dn
    _tapered_limb(draw, (sh_x - 10 * f * s, sh_y + 8 * s), (be_x, be_y), 26 * s, 22 * s, KURO_COAT_DARK, RIM_COOL, -f)
    _tapered_limb(draw, (be_x, be_y), (bw_x, bw_y), 22 * s, 17 * s, KURO_COAT_DARK)
    draw.ellipse((bw_x - 8 * s, bw_y - 8 * s, bw_x + 8 * s, bw_y + 8 * s), fill=KURO_SKIN_SHADE)

    # --- Front leg ---
    fk_x, fk_y = hip_x + 8 * f * s + math.sin(th_f) * l_up, hip_y + math.cos(th_f) * l_up
    fa_x, fa_y = fk_x + math.sin(th_f + kn_f) * l_dn, fk_y + math.cos(th_f + kn_f) * l_dn
    _tapered_limb(draw, (hip_x + 6 * f * s, hip_y), (fk_x, fk_y), 38 * s, 30 * s, KURO_PANTS, RIM_AMBER if lantern_glow > 0.3 else RIM_COOL, f)
    _tapered_limb(draw, (fk_x, fk_y), (fa_x, fa_y), 28 * s, 21 * s, KURO_BOOTS, RIM_COOL, f)
    draw.polygon(
        [(fa_x - 10 * f * s, fa_y - 4 * s), (fa_x + 32 * f * s, fa_y + 4 * s), (fa_x + 30 * f * s, fa_y + 14 * s), (fa_x - 12 * f * s, fa_y + 14 * s)],
        fill=KURO_BOOTS,
    )

    # --- Torso coat silhouette + front lapel ---
    if pose == "kneel":
        coat_hem_f_y = hip_y + 42 * s
        coat_hem_b_y = y - 12 * s
    else:
        coat_hem_f_y = y - 58 * s
        coat_hem_b_y = y - 50 * s

    coat_body = [
        (sh_x - 28 * f * s, sh_y + 4 * s),
        (sh_x + 32 * f * s, sh_y + 2 * s),
        (hip_x + 34 * f * s, hip_y + 12 * s),
        (hip_x + 40 * f * s + sway * 0.2, coat_hem_f_y),
        (hip_x - 22 * f * s + sway * 0.35, coat_hem_b_y),
        (hip_x - 26 * f * s, hip_y + 6 * s),
    ]
    draw.polygon(coat_body, fill=KURO_COAT)
    # Amber lantern-lit rim along front coat edge
    draw.line(
        [(sh_x + 31 * f * s, sh_y + 4 * s), (hip_x + 34 * f * s, hip_y + 12 * s), (hip_x + 39 * f * s + sway * 0.2, coat_hem_f_y)],
        fill=RIM_AMBER if lantern_glow > 0.25 else RIM_COOL,
        width=max(2, int(3.0 * s)),
    )
    # Cool rim along rear shoulder
    draw.line(
        [(sh_x - 28 * f * s, sh_y + 4 * s), (hip_x - 26 * f * s, hip_y + 6 * s)],
        fill=RIM_COOL,
        width=max(1, int(2.2 * s)),
    )
    # Inner lapel collar fold
    lapel = [(sh_x + 12 * f * s, sh_y + 2 * s), (sh_x + 30 * f * s, sh_y + 22 * s), (sh_x + 16 * f * s, sh_y + 64 * s), (sh_x + 2 * f * s, sh_y + 16 * s)]
    draw.polygon(lapel, fill=KURO_COAT_EDGE)

    # --- Wrapped amber scarf collar ---
    collar = [
        (neck_x - 22 * f * s, neck_y + 4 * s),
        (neck_x + 24 * f * s, neck_y + 2 * s),
        (neck_x + 26 * f * s, neck_y + 24 * s),
        (neck_x - 24 * f * s, neck_y + 28 * s),
    ]
    draw.polygon(collar, fill=KURO_SCARF)
    draw.line((neck_x - 20 * f * s, neck_y + 6 * s, neck_x + 22 * f * s, neck_y + 4 * s), fill=KURO_SCARF_HI, width=max(1, int(2.5 * s)))

    # --- Neck & Head ---
    draw.rectangle((neck_x - 10 * s, neck_y - 12 * s, neck_x + 10 * s, neck_y + 12 * s), fill=KURO_SKIN_SHADE)
    hr = 34 * s
    # Anime jawline head shape (slightly sharper chin toward facing direction)
    jaw = [
        (head_x - hr * 0.78 * f, head_y - hr * 0.25),
        (head_x + hr * 0.78 * f, head_y - hr * 0.30),
        (head_x + hr * 0.72 * f, head_y + hr * 0.35),
        (head_x + hr * 0.16 * f, head_y + hr * 1.02),
        (head_x - hr * 0.42 * f, head_y + hr * 0.78),
        (head_x - hr * 0.78 * f, head_y + hr * 0.22),
    ]
    draw.ellipse((head_x - hr * 0.85, head_y - hr * 0.96, head_x + hr * 0.85, head_y + hr * 0.48), fill=KURO_SKIN)
    draw.polygon(jaw, fill=KURO_SKIN)
    # Subtle rear face shadow
    draw.ellipse((head_x - hr * 0.86, head_y - hr * 0.75, head_x + hr * 0.05, head_y + hr * 0.62), fill=KURO_SKIN_SHADE) if f > 0 else None

    # --- Tousled ink hair + subtle blue rim ---
    hair_sway = math.sin(t * 3.8) * 3.5 * s
    hair_poly = [
        (head_x - hr * 0.96 * f, head_y - hr * 0.10),
        (head_x - hr * 1.12 * f + hair_sway, head_y + hr * 0.48),
        (head_x - hr * 0.65 * f, head_y + hr * 0.18),
        (head_x - hr * 0.42 * f, head_y + hr * 0.44),
        (head_x + hr * 0.15 * f, head_y - hr * 0.30),
        (head_x + hr * 0.68 * f, head_y - hr * 0.10),
        (head_x + hr * 0.88 * f, head_y - hr * 0.56),
        (head_x + hr * 0.35 * f, head_y - hr * 1.08),
        (head_x - hr * 0.55 * f, head_y - hr * 1.06),
        (head_x - hr * 1.08 * f, head_y - hr * 0.58),
    ]
    draw.polygon(hair_poly, fill=KURO_HAIR)
    # Front fringe lock sweeping gently
    bang = [
        (head_x + hr * 0.10 * f, head_y - hr * 0.78),
        (head_x + hr * 0.68 * f, head_y - hr * 0.45),
        (head_x + hr * 0.46 * f + hair_sway * 0.4, head_y - hr * 0.04),
        (head_x + hr * 0.22 * f, head_y - hr * 0.28),
    ]
    draw.polygon(bang, fill=KURO_HAIR)
    draw.line(
        [(head_x - hr * 0.55 * f, head_y - hr * 1.06), (head_x + hr * 0.35 * f, head_y - hr * 1.08), (head_x + hr * 0.88 * f, head_y - hr * 0.56)],
        fill=RIM_COOL,
        width=max(1, int(2.4 * s)),
    )

    # --- Sleek stylized anime-noir eye, eyebrow & lip-sync mouth ---
    blink = _blink_factor(t, period=4.1, phase=0.2)
    eye_y = head_y + hr * 0.08
    ex_front = head_x + hr * 0.34 * f
    eye_h = max(1.0, 4.0 * s * blink * (0.68 if expression == "weary" else 1.0))
    eye_w = 7.5 * s
    if blink > 0.22:
        # Clean narrow sclera almond
        draw.ellipse((ex_front - eye_w, eye_y - eye_h * 0.72, ex_front + eye_w, eye_y + eye_h * 0.72), fill=(238, 240, 244, 245))
        # Dark iris positioned slightly forward
        ix = ex_front + 1.6 * f * s
        draw.ellipse((ix - 3.3 * s, eye_y - eye_h * 0.68, ix + 3.3 * s, eye_y + eye_h * 0.68), fill=(20, 24, 34, 255))
        # Tiny warm glint
        draw.ellipse((ix + 0.6 * f * s - 1.1 * s, eye_y - eye_h * 0.42, ix + 0.6 * f * s + 1.1 * s, eye_y - eye_h * 0.10), fill=(255, 224, 158, 235))
    # Crisp heavy upper eyelid lash
    draw.line((ex_front - eye_w - 1 * s, eye_y - eye_h * 0.62, ex_front + eye_w + 1 * s, eye_y - eye_h * 0.48), fill=KURO_HAIR, width=max(2, int(3.0 * s)))
    # Eyebrow angle per expression
    brow_y = eye_y - 10 * s
    if expression == "weary":
        draw.line((ex_front - 8 * f * s, brow_y - 2 * s, ex_front + 8 * f * s, brow_y + 3 * s), fill=KURO_HAIR, width=max(1, int(2.8 * s)))
    elif expression == "soft_smile":
        draw.line((ex_front - 8 * f * s, brow_y + 1 * s, ex_front + 8 * f * s, brow_y - 2 * s), fill=KURO_HAIR, width=max(1, int(2.6 * s)))
    else:
        draw.line((ex_front - 8 * f * s, brow_y, ex_front + 8 * f * s, brow_y + 1 * s), fill=KURO_HAIR, width=max(1, int(2.8 * s)))
    # Talking mouth
    mx, my = head_x + hr * 0.32 * f, head_y + hr * 0.56
    if talking > 0.12:
        mh = (2.0 + 4.8 * talking) * s
        draw.ellipse((mx - 5.5 * s, my - mh * 0.5, mx + 5.5 * s, my + mh * 0.5), fill=(72, 42, 40, 255))
    elif expression == "soft_smile":
        draw.arc((mx - 7 * s, my - 5 * s, mx + 7 * s, my + 4 * s), start=15, end=165, fill=(92, 62, 54, 255), width=max(1, int(2.0 * s)))
    else:
        draw.line((mx - 6 * s, my, mx + 6 * s, my + (1.2 * s if expression == "weary" else 0.0)), fill=(92, 62, 54, 255), width=max(1, int(2.0 * s)))

    # --- Front arm holding swinging brass lantern ---
    fe_x, fe_y = sh_x + 12 * f * s + math.sin(sh_arm_f) * a_up, sh_y + 10 * s + math.cos(sh_arm_f) * a_up
    fw_x, fw_y = fe_x + math.sin(sh_arm_f + el_arm_f) * a_dn, fe_y + math.cos(sh_arm_f + el_arm_f) * a_dn
    _tapered_limb(draw, (sh_x + 10 * f * s, sh_y + 8 * s), (fe_x, fe_y), 28 * s, 23 * s, KURO_COAT, RIM_AMBER if lantern_glow > 0.2 else RIM_COOL, f)
    _tapered_limb(draw, (fe_x, fe_y), (fw_x, fw_y), 23 * s, 18 * s, KURO_COAT, RIM_AMBER if lantern_glow > 0.2 else RIM_COOL, f)
    draw.ellipse((fw_x - 8.5 * s, fw_y - 8.5 * s, fw_x + 8.5 * s, fw_y + 8.5 * s), fill=KURO_SKIN)

    swing_bias = 0.20 * f if pose == "walk" else 0.04 * f
    return draw_lantern(draw, fw_x, fw_y + 4 * s, s * 1.05, t, glow=lantern_glow, swing_bias=swing_bias)


def draw_ren(
    draw: ImageDraw.ImageDraw,
    x: float,
    y: float,
    scale: float = 1.0,
    t: float = 0.0,
    pose: str = "sit",
    expression: str = "questioning",
    facing: int = -1,
    talking: float = 0.0,
) -> Tuple[float, float]:
    """Draws articulated younger REN anchored at ground contact (x, y).

    Returns (ember_x, ember_y) of REN's burnt matchstick tip.
    """
    f = 1.0 if facing >= 0 else -1.0
    s = scale
    breath = math.sin(t * 2.4 + 1.0) * 2.5 * s

    if pose == "sit":
        hip_x, hip_y = x, y - 30 * s
        lean = 0.14 * f
        knee_fx, knee_fy = hip_x + 58 * f * s, hip_y - 54 * s
        ankle_fx, ankle_fy = hip_x + 74 * f * s, y - 10 * s
        knee_bx, knee_by = hip_x + 48 * f * s, hip_y - 46 * s
        ankle_bx, ankle_by = hip_x + 64 * f * s, y - 10 * s
        # Subtle stone step/curb anchoring seated silhouette
        draw.rectangle((hip_x - 38 * s, y - 22 * s, hip_x + 36 * s, y + 2 * s), fill=(32, 38, 52, 255))
        draw.line((hip_x - 38 * s, y - 22 * s, hip_x + 36 * s, y - 22 * s), fill=(86, 100, 124, 190), width=max(1, int(2 * s)))
    elif pose == "reach":
        hip_x, hip_y = x, y - 140 * s + breath * 0.35
        lean = 0.14 * f
        knee_fx, knee_fy = hip_x + 14 * f * s, hip_y + 68 * s
        ankle_fx, ankle_fy = hip_x + 22 * f * s, y - 10 * s
        knee_bx, knee_by = hip_x - 10 * f * s, hip_y + 68 * s
        ankle_bx, ankle_by = hip_x - 16 * f * s, y - 10 * s
    else:  # stand
        hip_x, hip_y = x, y - 142 * s + breath * 0.35
        lean = 0.03 * f
        knee_fx, knee_fy = hip_x + 10 * f * s, hip_y + 68 * s
        ankle_fx, ankle_fy = hip_x + 12 * f * s, y - 10 * s
        knee_bx, knee_by = hip_x - 10 * f * s, hip_y + 68 * s
        ankle_bx, ankle_by = hip_x - 12 * f * s, y - 10 * s

    torso_len = 96 * s
    sh_x = hip_x + math.sin(lean) * torso_len
    sh_y = hip_y - math.cos(lean) * torso_len + breath * 0.65
    neck_x = sh_x + math.sin(lean * 0.7) * 14 * s
    neck_y = sh_y - math.cos(lean * 0.7) * 14 * s
    head_tilt = (0.10 if expression == "questioning" else 0.14 if expression == "sad" else -0.02) * f
    head_tilt += 0.03 * math.sin(t * 1.5 + 0.6)
    head_x = neck_x + math.sin(head_tilt) * 30 * s
    head_y = neck_y - math.cos(head_tilt) * 30 * s

    # --- Back leg ---
    _tapered_limb(draw, (hip_x, hip_y), (knee_bx, knee_by), 26 * s, 21 * s, REN_COAT_DARK)
    _tapered_limb(draw, (knee_bx, knee_by), (ankle_bx, ankle_by), 21 * s, 16 * s, REN_BOOTS)
    draw.polygon(
        [(ankle_bx - 8 * f * s, ankle_by - 4 * s), (ankle_bx + 20 * f * s, ankle_by + 3 * s), (ankle_bx + 18 * f * s, ankle_by + 11 * s), (ankle_bx - 10 * f * s, ankle_by + 11 * s)],
        fill=REN_BOOTS,
    )

    # --- Front leg ---
    _tapered_limb(draw, (hip_x + 4 * f * s, hip_y), (knee_fx, knee_fy), 28 * s, 23 * s, REN_PANTS, RIM_COOL, f)
    _tapered_limb(draw, (knee_fx, knee_fy), (ankle_fx, ankle_fy), 22 * s, 17 * s, REN_BOOTS, RIM_COOL, f)
    draw.polygon(
        [(ankle_fx - 8 * f * s, ankle_fy - 4 * s), (ankle_fx + 22 * f * s, ankle_fy + 3 * s), (ankle_fx + 20 * f * s, ankle_fy + 11 * s), (ankle_fx - 10 * f * s, ankle_fy + 11 * s)],
        fill=REN_BOOTS,
    )

    # --- Oversized slate hoodie torso ---
    hoodie = [
        (sh_x - 26 * f * s, sh_y + 4 * s),
        (sh_x + 26 * f * s, sh_y + 2 * s),
        (hip_x + 30 * f * s, hip_y + 10 * s),
        (hip_x - 32 * f * s, hip_y + 14 * s),
    ]
    draw.polygon(hoodie, fill=REN_COAT)
    # Bunched hood behind neck
    hood_back = [
        (neck_x - 10 * f * s, neck_y - 2 * s),
        (sh_x - 32 * f * s, sh_y - 8 * s),
        (sh_x - 36 * f * s, sh_y + 24 * s),
        (sh_x - 12 * f * s, sh_y + 18 * s),
    ]
    draw.polygon(hood_back, fill=REN_COAT_DARK)
    draw.line(hoodie[:3], fill=RIM_COOL, width=max(1, int(2.2 * s)))
    # Subtle trim stripe
    draw.line((sh_x + 12 * f * s, sh_y + 8 * s, hip_x + 14 * f * s, hip_y + 6 * s), fill=REN_COAT_TRIM, width=max(1, int(2.0 * s)))

    # --- Head (larger 5.5-head ratio) ---
    draw.rectangle((neck_x - 8 * s, neck_y - 10 * s, neck_x + 8 * s, neck_y + 10 * s), fill=REN_SKIN_SHADE)
    hr = 36 * s
    jaw = [
        (head_x - hr * 0.80 * f, head_y - hr * 0.22),
        (head_x + hr * 0.80 * f, head_y - hr * 0.24),
        (head_x + hr * 0.72 * f, head_y + hr * 0.42),
        (head_x + hr * 0.14 * f, head_y + hr * 0.96),
        (head_x - hr * 0.46 * f, head_y + hr * 0.72),
        (head_x - hr * 0.80 * f, head_y + hr * 0.22),
    ]
    draw.ellipse((head_x - hr * 0.88, head_y - hr * 0.94, head_x + hr * 0.88, head_y + hr * 0.48), fill=REN_SKIN)
    draw.polygon(jaw, fill=REN_SKIN)

    # Hair with wind sway
    hsw = math.sin(t * 4.2 + 0.5) * 3.0 * s
    hair = [
        (head_x - hr * 0.98 * f, head_y - hr * 0.10),
        (head_x - hr * 1.08 * f + hsw, head_y + hr * 0.36),
        (head_x - hr * 0.58 * f, head_y + hr * 0.18),
        (head_x - hr * 0.22 * f, head_y - hr * 0.28),
        (head_x + hr * 0.34 * f, head_y - hr * 0.14),
        (head_x + hr * 0.78 * f + hsw * 0.4, head_y - hr * 0.44),
        (head_x + hr * 0.50 * f, head_y - hr * 1.02),
        (head_x - hr * 0.48 * f, head_y - hr * 1.04),
        (head_x - hr * 1.06 * f, head_y - hr * 0.58),
    ]
    draw.polygon(hair, fill=REN_HAIR)
    draw.line(
        [(head_x - hr * 0.48 * f, head_y - hr * 1.04), (head_x + hr * 0.50 * f, head_y - hr * 1.02), (head_x + hr * 0.78 * f + hsw * 0.4, head_y - hr * 0.44)],
        fill=RIM_COOL,
        width=max(1, int(2.2 * s)),
    )

    # Sleek expressive younger anime eye
    blink = _blink_factor(t, period=3.3, phase=1.3)
    eye_y = head_y + hr * 0.12
    ex = head_x + hr * 0.34 * f
    eh = max(1.0, 5.4 * s * blink)
    ew = 8.0 * s
    if blink > 0.22:
        draw.ellipse((ex - ew, eye_y - eh * 0.78, ex + ew, eye_y + eh * 0.78), fill=(242, 244, 248, 250))
        ix = ex + 1.4 * f * s
        draw.ellipse((ix - 4.0 * s, eye_y - eh * 0.74, ix + 4.0 * s, eye_y + eh * 0.74), fill=(26, 32, 46, 255))
        draw.ellipse((ix + 0.8 * f * s - 1.5 * s, eye_y - eh * 0.44, ix + 0.8 * f * s + 1.5 * s, eye_y - eh * 0.08), fill=(255, 255, 255, 245))
    draw.line((ex - ew - 1 * s, eye_y - eh * 0.68, ex + ew + 1 * s, eye_y - eh * 0.56), fill=REN_HAIR, width=max(2, int(2.8 * s)))
    brow_y = eye_y - 12 * s
    if expression == "questioning":
        draw.line((ex - 8 * f * s, brow_y + 2 * s, ex + 8 * f * s, brow_y - 3 * s), fill=REN_HAIR, width=max(1, int(2.4 * s)))
    elif expression == "sad":
        draw.line((ex - 8 * f * s, brow_y - 3 * s, ex + 8 * f * s, brow_y + 3 * s), fill=REN_HAIR, width=max(1, int(2.4 * s)))
    else:
        draw.line((ex - 8 * f * s, brow_y, ex + 8 * f * s, brow_y - 1 * s), fill=REN_HAIR, width=max(1, int(2.4 * s)))

    mx, my = head_x + hr * 0.32 * f, head_y + hr * 0.56
    if talking > 0.12:
        mh = (2.0 + 4.4 * talking) * s
        draw.ellipse((mx - 5.0 * s, my - mh * 0.5, mx + 5.0 * s, my + mh * 0.5), fill=(76, 44, 42, 255))
    elif expression == "soft_smile":
        draw.arc((mx - 6 * s, my - 4 * s, mx + 6 * s, my + 4 * s), start=15, end=165, fill=(92, 62, 54, 255), width=max(1, int(1.9 * s)))
    else:
        draw.line((mx - 5 * s, my + 1 * s, mx + 5 * s, my - 0.5 * s), fill=(92, 62, 54, 255), width=max(1, int(1.9 * s)))

    # --- Front arm holding burnt matchstick ---
    if pose == "sit":
        el_x, el_y = sh_x + 28 * f * s, sh_y + 42 * s
        wr_x, wr_y = knee_fx + 10 * f * s, knee_fy + 2 * s
    elif pose == "reach":
        el_x, el_y = sh_x + 42 * f * s, sh_y + 10 * s
        wr_x, wr_y = el_x + 48 * f * s, el_y - 16 * s
    else:
        el_x, el_y = sh_x + 14 * f * s, sh_y + 44 * s
        wr_x, wr_y = el_x + 22 * f * s, el_y + 24 * s

    _tapered_limb(draw, (sh_x + 8 * f * s, sh_y + 8 * s), (el_x, el_y), 24 * s, 20 * s, REN_COAT, RIM_COOL, f)
    _tapered_limb(draw, (el_x, el_y), (wr_x, wr_y), 20 * s, 16 * s, REN_COAT)
    draw.ellipse((wr_x - 6.5 * s, wr_y - 6.5 * s, wr_x + 6.5 * s, wr_y + 6.5 * s), fill=REN_SKIN)

    # Burnt matchstick + faint ember
    tip_x = wr_x + 24 * f * s
    tip_y = wr_y - 8 * s
    draw.line((wr_x, wr_y, tip_x, tip_y), fill=(88, 66, 52, 255), width=max(1, int(3.0 * s)))
    ember_pulse = 0.65 + 0.35 * math.sin(t * 7.8)
    er = 3.6 * s * ember_pulse
    draw.ellipse((tip_x - er, tip_y - er, tip_x + er, tip_y + er), fill=(255, 138, 61, 235))
    draw.ellipse((tip_x - er * 0.45, tip_y - er * 0.45, tip_x + er * 0.45, tip_y + er * 0.45), fill=(255, 224, 148, 255))
    return tip_x, tip_y
