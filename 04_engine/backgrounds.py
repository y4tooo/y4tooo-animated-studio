"""Procedural parallax noir anime backgrounds for THE LAST LANTERN (@y4toooo).

Zero external images — 100% coded NumPy + Pillow environments featuring:
- Dynamic storm-to-dawn sky gradient (interpolated via dawn_factor 0.0 -> 1.0)
- Pale giant moon with soft atmospheric halo behind drifting procedural clouds
- Multi-layer parallax gothic skyline spires with twinkling tiny window lights
- Dark rippling river reflecting the moon and lampposts via sinusoidal wave bands
- Perspective arched stone bridge with wet pavement sheen, iron railings, and
  warm flickering vintage lampposts casting volumetric light cones
- Reusable 3-depth slanted rain streaks, drifting mist ribbons, and additive glow helpers
"""

from __future__ import annotations

import math
from typing import Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

RGB = Tuple[int, int, int]


def _lerp_rgb(c0: RGB, c1: RGB, a: float) -> RGB:
    a = float(np.clip(a, 0.0, 1.0))
    return (
        int(round(c0[0] + (c1[0] - c0[0]) * a)),
        int(round(c0[1] + (c1[1] - c0[1]) * a)),
        int(round(c0[2] + (c1[2] - c0[2]) * a)),
    )


def make_radial_glow(size: int, color: RGB, power: float = 2.2) -> np.ndarray:
    yy, xx = np.mgrid[0:size, 0:size]
    c = (size - 1) / 2.0
    d = np.sqrt((xx - c) ** 2 + (yy - c) ** 2) / c
    alpha = np.clip(1.0 - d, 0.0, 1.0) ** power
    rgb = np.zeros((size, size, 3), dtype=np.float32)
    rgb[:, :, 0] = color[0] * alpha
    rgb[:, :, 1] = color[1] * alpha
    rgb[:, :, 2] = color[2] * alpha
    return rgb


def add_glow(canvas: np.ndarray, glow: np.ndarray, cx: float, cy: float, strength: float) -> None:
    if strength <= 0.002:
        return
    ch, cw, _ = canvas.shape
    gh, gw, _ = glow.shape
    x0 = int(round(cx)) - gw // 2
    y0 = int(round(cy)) - gh // 2
    sx0 = max(0, -x0)
    sy0 = max(0, -y0)
    dx0 = max(0, x0)
    dy0 = max(0, y0)
    w = min(gw - sx0, cw - dx0)
    h = min(gh - sy0, ch - dy0)
    if w <= 0 or h <= 0:
        return
    canvas[dy0 : dy0 + h, dx0 : dx0 + w] += glow[sy0 : sy0 + h, sx0 : sx0 + w] * strength


def _build_cloud_band(width: int, height: int, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    low = rng.uniform(0.0, 1.0, (max(4, height // 56), max(8, width // 64))).astype(np.float32)
    pil = Image.fromarray((low * 255).astype(np.uint8), mode="L").resize((width, height), Image.Resampling.BICUBIC)
    pil = pil.filter(ImageFilter.GaussianBlur(radius=28))
    arr = np.asarray(pil, dtype=np.float32) / 255.0
    vy = np.clip(np.sin(np.linspace(0.0, math.pi, height, dtype=np.float32)), 0.0, 1.0)[:, None]
    return np.clip((arr - 0.32) * 1.65, 0.0, 1.0) * vy


class NoirBridgeScene:
    """Reusable cached procedural environment renderer for THE LAST LANTERN."""

    def __init__(self, width: int = 1080, height: int = 1920, seed: int = 42) -> None:
        self.w = width
        self.h = height
        self.bridge_y = int(height * 0.69)  # Deck walking line
        self.water_y = int(height * 0.77)   # River surface starts here

        rng = np.random.default_rng(seed)
        self.cloud_far = _build_cloud_band(width * 2, 460, seed + 1)
        self.cloud_near = _build_cloud_band(width * 2, 380, seed + 2)
        self.mist_band = _build_cloud_band(width * 2, 320, seed + 3)

        self.moon_glow = make_radial_glow(680, (196, 214, 240), power=2.5)
        self.lamp_glow = make_radial_glow(420, (255, 178, 76), power=2.1)
        self.lantern_bloom = make_radial_glow(340, (255, 184, 82), power=2.2)

        # Distant gothic skyline layers: (x, width, height, spire_h)
        self.skyline_far = [
            (int(rng.uniform(-120, width + 180)), int(rng.uniform(46, 98)), int(rng.uniform(190, 420)), int(rng.uniform(35, 140)))
            for _ in range(22)
        ]
        self.skyline_mid = [
            (int(rng.uniform(-140, width + 200)), int(rng.uniform(62, 132)), int(rng.uniform(140, 310)), int(rng.uniform(20, 95)))
            for _ in range(15)
        ]
        # Tiny warm window lights anchored to mid buildings
        self.windows = []
        for bx, bw, bh, _ in self.skyline_mid:
            for _ in range(int(rng.integers(2, 6))):
                self.windows.append((
                    bx + int(rng.uniform(10, max(12, bw - 12))),
                    int(rng.uniform(35, max(45, bh - 24))),
                    float(rng.uniform(0.0, math.tau)),
                ))

        # 3-depth slanted rain particle banks
        self.rain_layers = [
            self._make_rain(85, seed + 11, 22, 40, 820, 1120, 50, 105, 1),
            self._make_rain(65, seed + 12, 44, 72, 1280, 1680, 90, 155, 1),
            self._make_rain(32, seed + 13, 70, 118, 1750, 2300, 120, 195, 2),
        ]

        # Bridge lamppost X positions in world space
        self.lamppost_xs = [165.0, 540.0, 915.0]

    def _make_rain(self, n: int, seed: int, mn_l: int, mx_l: int, mn_s: float, mx_s: float, mn_a: int, mx_a: int, w: int) -> dict:
        r = np.random.default_rng(seed)
        return {
            "x": r.uniform(-120, self.w + 120, n).astype(np.float32),
            "y": r.uniform(-150, self.h + 150, n).astype(np.float32),
            "len": r.uniform(mn_l, mx_l, n).astype(np.float32),
            "spd": r.uniform(mn_s, mx_s, n).astype(np.float32),
            "alpha": r.uniform(mn_a, mx_a, n).astype(np.float32),
            "width": w,
        }

    def render_sky(self, dawn_factor: float) -> np.ndarray:
        """Creates dynamic vertical sky gradient interpolating storm (0.0) -> dawn (1.0)."""
        d = float(np.clip(dawn_factor, 0.0, 1.0))
        top_storm, top_dawn = (13, 18, 30), (34, 30, 54)
        mid_storm, mid_dawn = (30, 40, 58), (112, 76, 98)
        bot_storm, bot_dawn = (58, 70, 92), (222, 152, 92)

        top = np.array(_lerp_rgb(top_storm, top_dawn, d), dtype=np.float32)
        mid = np.array(_lerp_rgb(mid_storm, mid_dawn, d), dtype=np.float32)
        bot = np.array(_lerp_rgb(bot_storm, bot_dawn, d), dtype=np.float32)

        y = np.linspace(0.0, 1.0, self.h, dtype=np.float32)[:, None]
        # Smooth two-segment vertical gradient
        t1 = np.clip(y / 0.56, 0.0, 1.0)
        t2 = np.clip((y - 0.56) / 0.44, 0.0, 1.0)
        col = np.where(y < 0.56, top + (mid - top) * t1, mid + (bot - mid) * t2)
        return np.repeat(col[:, None, :], self.w, axis=1).astype(np.float32)

    def draw_moon_and_clouds(self, canvas: np.ndarray, t: float, camera_x: float, dawn_factor: float) -> None:
        mx = self.w * 0.52 - camera_x * 0.08
        my = self.h * 0.25 + dawn_factor * 85.0
        # Soft atmospheric moon halo
        add_glow(canvas, self.moon_glow, mx, my, 0.42 * (1.0 - 0.35 * dawn_factor))
        img = Image.fromarray(np.clip(canvas, 0, 255).astype(np.uint8), mode="RGB")
        draw = ImageDraw.Draw(img, "RGBA")
        mr = 112.0
        moon_col = _lerp_rgb((222, 232, 248), (255, 228, 186), dawn_factor * 0.7)
        draw.ellipse((mx - mr, my - mr, mx + mr, my + mr), fill=(moon_col[0], moon_col[1], moon_col[2], 238))
        # Subtle crater texture
        draw.ellipse((mx - 42, my - 30, mx - 4, my + 8), fill=(185, 198, 220, 48))
        draw.ellipse((mx + 14, my + 12, mx + 54, my + 48), fill=(185, 198, 220, 38))
        canvas[:] = np.asarray(img, dtype=np.float32)

        # Parallax cloud bands
        s_far = int((t * 14.0 + camera_x * 0.10) % self.cloud_far.shape[1])
        cf = np.roll(self.cloud_far, -s_far, axis=1)[:, : self.w]
        c_col_far = np.array(_lerp_rgb((54, 66, 88), (128, 92, 108), dawn_factor), dtype=np.float32)
        canvas[120 : 120 + cf.shape[0]] = (
            canvas[120 : 120 + cf.shape[0]] * (1.0 - cf[:, :, None] * 0.42) + c_col_far * (cf[:, :, None] * 0.42)
        )

        s_near = int((t * 26.0 + camera_x * 0.18) % self.cloud_near.shape[1])
        cn = np.roll(self.cloud_near, -s_near, axis=1)[:, : self.w]
        c_col_near = np.array(_lerp_rgb((36, 44, 60), (96, 72, 92), dawn_factor), dtype=np.float32)
        canvas[330 : 330 + cn.shape[0]] = (
            canvas[330 : 330 + cn.shape[0]] * (1.0 - cn[:, :, None] * 0.50) + c_col_near * (cn[:, :, None] * 0.50)
        )

    def draw_skyline(self, canvas: np.ndarray, t: float, camera_x: float, dawn_factor: float) -> None:
        img = Image.fromarray(np.clip(canvas, 0, 255).astype(np.uint8), mode="RGB")
        draw = ImageDraw.Draw(img, "RGBA")
        horizon_y = self.bridge_y - 20

        far_col = _lerp_rgb((24, 30, 44), (56, 46, 66), dawn_factor)
        for bx, bw, bh, sh in self.skyline_far:
            x0 = bx - camera_x * 0.16
            draw.rectangle((x0, horizon_y - bh, x0 + bw, horizon_y + 120), fill=far_col + (255,))
            if sh > 45:
                draw.polygon([(x0, horizon_y - bh), (x0 + bw * 0.5, horizon_y - bh - sh), (x0 + bw, horizon_y - bh)], fill=far_col + (255,))

        mid_col = _lerp_rgb((16, 20, 30), (36, 30, 46), dawn_factor)
        for bx, bw, bh, sh in self.skyline_mid:
            x0 = bx - camera_x * 0.28
            draw.rectangle((x0, horizon_y - bh, x0 + bw, horizon_y + 140), fill=mid_col + (255,))
            if sh > 30:
                draw.polygon([(x0, horizon_y - bh), (x0 + bw * 0.5, horizon_y - bh - sh), (x0 + bw, horizon_y - bh)], fill=mid_col + (255,))

        # Twinkling distant amber window specks
        for wx, wy_off, ph in self.windows:
            tw = 0.55 + 0.45 * math.sin(t * 2.1 + ph)
            px = wx - camera_x * 0.28
            py = horizon_y - wy_off
            draw.rectangle((px, py, px + 4, py + 7), fill=(255, 198, 108, int(195 * tw)))

        canvas[:] = np.asarray(img, dtype=np.float32)

    def draw_river(self, canvas: np.ndarray, t: float, camera_x: float, dawn_factor: float) -> None:
        wy0 = self.water_y
        wh = self.h - wy0
        if wh <= 0:
            return
        rows = np.linspace(0.0, 1.0, wh, dtype=np.float32)[:, None]
        top_w = np.array(_lerp_rgb((24, 34, 52), (96, 68, 86), dawn_factor), dtype=np.float32)
        bot_w = np.array(_lerp_rgb((9, 12, 18), (22, 18, 28), dawn_factor), dtype=np.float32)
        water = top_w + (bot_w - top_w) * (rows ** 0.75)
        water = np.repeat(water[:, None, :], self.w, axis=1)

        # Animated horizontal shimmer ripples reflecting the moon
        yy = np.arange(wh, dtype=np.float32)[:, None]
        xx = np.arange(self.w, dtype=np.float32)[None, :]
        moon_x = self.w * 0.52 - camera_x * 0.08
        moon_band = np.exp(-((xx - moon_x) / (90.0 + yy * 0.45)) ** 2)
        wave = np.clip(np.sin(yy * 0.16 - t * 3.8 + np.sin(xx * 0.025 + t * 1.4) * 1.8), 0.0, 1.0)
        moon_ref_col = np.array(_lerp_rgb((175, 196, 224), (255, 206, 148), dawn_factor), dtype=np.float32)
        water += (moon_band * wave)[:, :, None] * moon_ref_col * (0.28 + 0.18 * rows[:, :, None])

        # Lamppost amber shimmer reflections on river
        for lx in self.lamppost_xs:
            sx = lx - camera_x * 0.65
            lband = np.exp(-((xx - sx) / (32.0 + yy * 0.18)) ** 2)
            lwave = np.clip(np.sin(yy * 0.22 - t * 4.6 + lx * 0.05), 0.0, 1.0)
            water += (lband * lwave)[:, :, None] * np.array([255, 178, 76], dtype=np.float32) * 0.28

        canvas[wy0 : self.h] = water

    def draw_bridge(self, canvas: np.ndarray, t: float, camera_x: float, dawn_factor: float) -> list[Tuple[float, float]]:
        """Draws perspective arched stone bridge, iron railings, and warm flickering lampposts."""
        img = Image.fromarray(np.clip(canvas, 0, 255).astype(np.uint8), mode="RGB")
        draw = ImageDraw.Draw(img, "RGBA")
        by = self.bridge_y
        stone_dark = _lerp_rgb((22, 26, 36), (42, 34, 48), dawn_factor)
        stone_mid = _lerp_rgb((36, 42, 56), (62, 52, 66), dawn_factor)
        stone_hi = _lerp_rgb((78, 90, 112), (138, 108, 112), dawn_factor)
        iron_col = (14, 17, 24, 255)

        # Back iron railing balusters
        rail_top_y = by - 92
        draw.line((0, rail_top_y, self.w, rail_top_y), fill=iron_col, width=7)
        draw.line((0, rail_top_y + 18, self.w, rail_top_y + 18), fill=iron_col, width=3)
        step = 38
        offset = int(-camera_x * 0.65) % step
        for rx in range(offset - step, self.w + step, step):
            draw.line((rx, rail_top_y, rx, by - 4), fill=iron_col, width=4)

        # Wet pavement deck sheen
        draw.rectangle((0, by - 12, self.w, by + 34), fill=stone_mid + (255,))
        draw.line((0, by - 12, self.w, by - 12), fill=stone_hi + (185,), width=3)

        # Stone masonry fascia with REAL transparent arch cutouts revealing the live river below!
        fascia_h = 168
        fascia = Image.new("RGBA", (self.w, fascia_h), (0, 0, 0, 0))
        fd = ImageDraw.Draw(fascia)
        fd.rectangle((0, 34, self.w, fascia_h), fill=stone_dark + (255,))
        for my in (58, 92, 128):
            fd.line((0, my, self.w, my), fill=(12, 15, 22, 150), width=2)
        arch_centers = [int(self.w * 0.24 - camera_x * 0.65), int(self.w * 0.78 - camera_x * 0.65)]
        for ac in arch_centers:
            fd.pieslice((ac - 205, 62, ac + 205, 315), start=180, end=360, fill=(0, 0, 0, 0))
            fd.arc((ac - 208, 58, ac + 208, 318), start=180, end=360, fill=stone_hi + (165,), width=7)
        img.paste(fascia, (0, by), fascia)
        draw = ImageDraw.Draw(img, "RGBA")

        # Vintage lampposts + volumetric light cones
        lamp_centers: list[Tuple[float, float]] = []
        for idx, lx in enumerate(self.lamppost_xs):
            sx = lx - camera_x * 0.65
            pole_top = by - 315
            flick = 0.88 + 0.12 * math.sin(t * 7.2 + idx * 1.9) + 0.05 * math.cos(t * 15.1 + idx)
            # Soft volumetric amber cone downward
            cone = [(sx - 18, pole_top + 18), (sx + 18, pole_top + 18), (sx + 150, by + 10), (sx - 150, by + 10)]
            draw.polygon(cone, fill=(255, 186, 86, int(36 * flick)))
            # Iron post + decorative arm + lantern housing
            draw.rectangle((sx - 7, pole_top + 28, sx + 7, by + 4), fill=iron_col)
            draw.rectangle((sx - 14, by - 40, sx + 14, by + 6), fill=iron_col)
            draw.polygon([(sx - 26, pole_top - 4), (sx, pole_top - 24), (sx + 26, pole_top - 4)], fill=iron_col)
            draw.polygon([(sx - 19, pole_top - 2), (sx + 19, pole_top - 2), (sx + 14, pole_top + 32), (sx - 14, pole_top + 32)], fill=(255, 212, 128, int(235 * flick)))
            draw.polygon([(sx - 22, pole_top + 32), (sx + 22, pole_top + 32), (sx + 16, pole_top + 40), (sx - 16, pole_top + 40)], fill=iron_col)
            lamp_centers.append((sx, pole_top + 15))

        # Keep lower foreground softly grounded below the bridge arch shadow
        canvas[:] = np.asarray(img, dtype=np.float32)

        # Additive bloom around each lamppost head
        for idx, (lx, ly) in enumerate(lamp_centers):
            flick = 0.85 + 0.15 * math.sin(t * 7.2 + idx * 1.9)
            add_glow(canvas, self.lamp_glow, lx, ly, 0.34 * flick)

        return lamp_centers

    def draw_mist(self, canvas: np.ndarray, t: float, camera_x: float, intensity: float = 0.8, dawn_factor: float = 0.0) -> None:
        if intensity <= 0.01:
            return
        sh = int((t * 32.0 + camera_x * 0.40) % self.mist_band.shape[1])
        m = np.roll(self.mist_band, -sh, axis=1)[:, : self.w]
        m_col = np.array(_lerp_rgb((148, 166, 190), (222, 186, 152), dawn_factor), dtype=np.float32)
        y0 = self.bridge_y - 125
        y1 = min(self.h, y0 + m.shape[0])
        canvas[y0:y1] += m[: y1 - y0, :, None] * m_col * (0.20 * intensity)

    def draw_rain(self, canvas: np.ndarray, t: float, intensity: float = 1.0, slope_x: float = 0.25) -> None:
        if intensity <= 0.01:
            return
        ov = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        for layer in self.rain_layers:
            n = int(layer["x"].size * min(1.0, intensity))
            w = int(layer["width"])
            for i in range(n):
                spd = float(layer["spd"][i])
                y = (float(layer["y"][i]) + t * spd) % (self.h + 220) - 110
                x = (float(layer["x"][i]) + t * spd * slope_x) % (self.w + 240) - 120
                ln = float(layer["len"][i])
                a = int(float(layer["alpha"][i]) * min(1.0, intensity))
                d.line((x, y, x + ln * slope_x, y + ln), fill=(210, 224, 242, a), width=w)
        r_arr = np.asarray(ov, dtype=np.float32)
        a = r_arr[:, :, 3:4] / 255.0
        canvas[:] = canvas * (1.0 - a) + r_arr[:, :, :3] * a

    def render_background(
        self,
        t: float,
        camera_x: float = 0.0,
        dawn_factor: float = 0.0,
        mist_intensity: float = 0.8,
    ) -> np.ndarray:
        """Renders full layered parallax background (sky -> moon/clouds -> skyline -> river -> bridge -> mist)."""
        canvas = self.render_sky(dawn_factor)
        self.draw_moon_and_clouds(canvas, t, camera_x, dawn_factor)
        self.draw_skyline(canvas, t, camera_x, dawn_factor)
        self.draw_river(canvas, t, camera_x, dawn_factor)
        self.draw_bridge(canvas, t, camera_x, dawn_factor)
        self.draw_mist(canvas, t, camera_x, intensity=mist_intensity, dawn_factor=dawn_factor)
        return canvas
