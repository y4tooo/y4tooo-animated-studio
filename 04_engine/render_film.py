"""Full 6-shot film integrator & renderer for THE LAST LANTERN (@y4toooo).

100% original coded 2D articulated character animation:
- Zero external images, zero Kling credits, zero copyrighted IP, zero DarkScholar text
- Syncs character_rig.py (KURO & REN) + backgrounds.py (NoirBridgeScene) to all 6 live
  neural voiceover MP3s in studio_v2/05_output/vo/shot_01..06.mp3
- Real RMS audio-amplitude lip-sync driving REN (Shot 04) and KURO (Shot 05)
- Dynamic per-shot camera framing, zoom, parallax pan, storm -> dawn lighting shift
- Fast NumPy PCM mix + single-pass ffmpeg -14 LUFS (48 kHz AAC) audio master
- Saves 6 portfolio preview keyframes: studio_v2/05_output/previews/shot_01..06.png

Usage:
  python studio_v2/04_engine/render_film.py
Output:
  studio_v2/05_output/THE_LAST_LANTERN_MASTER.mp4
"""

from __future__ import annotations

import json
import math
import subprocess
import sys
import tempfile
import time
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ENGINE_DIR = Path(__file__).resolve().parent
STUDIO_DIR = ENGINE_DIR.parent
VO_DIR = STUDIO_DIR / "05_output" / "vo"
PREVIEWS_DIR = STUDIO_DIR / "05_output" / "previews"
OUT_MP4 = STUDIO_DIR / "05_output" / "THE_LAST_LANTERN_MASTER.mp4"

sys.path.insert(0, str(ENGINE_DIR))
from backgrounds import NoirBridgeScene, add_glow  # noqa: E402
from character_rig import draw_kuro, draw_lantern, draw_ren  # noqa: E402

W, H = 1080, 1920
FPS = 30
SR = 48000

FONT_SERIF_PATH = r"C:\Windows\Fonts\georgiab.ttf"
FONT_SANS_PATH = r"C:\Windows\Fonts\segoeuib.ttf"

FONT_SUB = ImageFont.truetype(FONT_SERIF_PATH, 42)
FONT_TITLE = ImageFont.truetype(FONT_SERIF_PATH, 54)
FONT_TAG = ImageFont.truetype(FONT_SANS_PATH, 26)

# Shot definitions: (vo_file, lead_s, trail_s, speaker_label, subtitle_phrases)
SHOTS = [
    (
        "shot_01.mp3",
        0.22,
        0.42,
        "",
        [
            "Every night, Kuro walked the same wet bridge with a brass lantern.",
            "Each time he stopped to wait for someone, the wick burned lower.",
        ],
    ),
    (
        "shot_02.mp3",
        0.16,
        0.44,
        "",
        [
            "His coat was soaked. The rain kept eating the flame.",
            "Still, he checked every empty arch ahead.",
        ],
    ),
    (
        "shot_03.mp3",
        0.18,
        0.46,
        "",
        [
            "Near the far lamppost sat a younger boy—",
            "his own face, staring at a burnt-out match.",
        ],
    ),
    (
        "shot_04.mp3",
        0.18,
        0.52,
        "REN",
        [
            "Why keep carrying something that heavy?",
            "Nobody's coming back. My match went out hours ago.",
        ],
    ),
    (
        "shot_05.mp3",
        0.20,
        0.55,
        "KURO",
        [
            "I know. I'm not waiting for them anymore.",
            "I just didn't want you sitting here in the rain alone.",
        ],
    ),
    (
        "shot_06.mp3",
        0.22,
        1.10,
        "",
        [
            "Kuro set the lantern between them, and the flame steadied.",
            "The bridge stayed long—just not empty.",
        ],
    ),
]


def probe_duration(path: Path) -> float:
    res = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", str(path)],
        capture_output=True,
        text=True,
        check=True,
    )
    return float(json.loads(res.stdout)["format"]["duration"])


def decode_mp3_pcm(mp3_path: Path, sr: int = SR) -> np.ndarray:
    res = subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            str(mp3_path),
            "-f",
            "s16le",
            "-acodec",
            "pcm_s16le",
            "-ac",
            "1",
            "-ar",
            str(sr),
            "pipe:1",
        ],
        capture_output=True,
        check=True,
    )
    return np.frombuffer(res.stdout, dtype=np.int16).astype(np.float32) / 32768.0


def fast_boxcar(x: np.ndarray, k: int) -> np.ndarray:
    cs = np.cumsum(np.concatenate(([0.0], x.astype(np.float64))))
    sm = (cs[k:] - cs[:-k]) / k
    pl = k // 2
    pr = x.size - sm.size - pl
    return np.pad(sm.astype(np.float32), (pl, max(0, pr)), mode="edge")[: x.size]


def build_rms_envelope(pcm: np.ndarray, sr: int, fps: int) -> np.ndarray:
    """Computes normalized per-frame [0.0..1.0] lip-sync amplitude envelope."""
    spf = max(1, sr // fps)
    n_frames = max(1, int(math.ceil(pcm.size / spf)))
    padded = np.pad(pcm, (0, n_frames * spf - pcm.size))
    chunks = padded.reshape(n_frames, spf)
    rms = np.sqrt(np.mean(chunks * chunks, axis=1) + 1e-10)
    peak = float(np.percentile(rms, 96)) if n_frames > 4 else float(np.max(rms))
    env = np.clip((rms - 0.012) / max(0.03, peak - 0.012), 0.0, 1.0)
    # Light 3-frame smoothing so mouth opens/closes organically
    if n_frames >= 3:
        env = np.convolve(env, np.array([0.22, 0.56, 0.22], dtype=np.float32), mode="same")
    return env.astype(np.float32)


def build_master_audio(
    out_m4a: Path,
    shot_durs: list[float],
    shot_starts: list[float],
    vo_pcms: list[np.ndarray],
    tmp: Path,
) -> None:
    total_dur = sum(shot_durs)
    n_samples = int(round(total_dur * SR))
    t = np.arange(n_samples, dtype=np.float32) / SR

    # Warm noir A-minor ambient pad shifting softly brighter toward dawn (Shot 06)
    dawn_env = np.clip((t - shot_starts[4]) / max(1.0, total_dur - shot_starts[4]), 0.0, 1.0)
    pad = (
        0.020 * np.sin(2 * np.pi * 55.0 * t)
        + 0.016 * np.sin(2 * np.pi * 110.0 * t)
        + 0.012 * np.sin(2 * np.pi * 130.81 * t) * (0.72 + 0.28 * np.sin(2 * np.pi * 0.20 * t))
        + (0.008 + 0.012 * dawn_env) * np.sin(2 * np.pi * 164.81 * t)
        + 0.010 * dawn_env * np.sin(2 * np.pi * 220.0 * t) * (0.65 + 0.35 * np.cos(2 * np.pi * 0.16 * t))
    )

    # Subtle sub-bass pulse on shot transitions
    for i, st in enumerate(shot_starts):
        amp = 0.10 if i in (0, 3, 5) else 0.05
        s0 = int(st * SR)
        s1 = min(n_samples, s0 + int(0.85 * SR))
        dt = np.arange(s1 - s0, dtype=np.float32) / SR
        pad[s0:s1] += amp * np.sin(2 * np.pi * 50.0 * dt) * np.exp(-7.5 * dt)

    # Soft filtered rain bed (heavier in Shot 02, gently easing in Shot 06 dawn)
    rng = np.random.default_rng(108)
    rain_raw = fast_boxcar(rng.normal(0.0, 1.0, n_samples).astype(np.float32), 16)
    rain_gain = np.full(n_samples, 0.024, dtype=np.float32)
    s2_0, s2_1 = int(shot_starts[1] * SR), int(shot_starts[2] * SR)
    rain_gain[s2_0:s2_1] = 0.036
    s6_0 = int(shot_starts[5] * SR)
    rain_gain[s6_0:] = np.linspace(0.022, 0.006, n_samples - s6_0, dtype=np.float32)
    mix = pad + rain_raw * rain_gain

    # Global soft fade in/out
    fi = min(n_samples, int(0.25 * SR))
    fo = min(n_samples, int(0.85 * SR))
    mix[:fi] *= np.linspace(0.0, 1.0, fi, dtype=np.float32)
    mix[-fo:] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)

    # Layer all 6 neural VO clips at exact shot offsets
    for i, (st, pcm) in enumerate(zip(shot_starts, vo_pcms)):
        lead = SHOTS[i][1]
        s0 = int((st + lead) * SR)
        s1 = min(n_samples, s0 + pcm.size)
        if s1 > s0:
            mix[s0:s1] += pcm[: s1 - s0] * 1.18

    peak = float(np.max(np.abs(mix))) if n_samples else 1.0
    if peak > 0.95:
        mix *= 0.95 / peak

    raw_wav = tmp / "film_raw.wav"
    with wave.open(str(raw_wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes((np.clip(mix, -1.0, 1.0) * 32767.0).astype(np.int16).tobytes())

    ff_log = tmp / "audio_ff.log"
    with open(ff_log, "wb") as log_f:
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-v",
                "error",
                "-i",
                str(raw_wav),
                "-af",
                "loudnorm=I=-14:TP=-1.5:LRA=11",
                "-ar",
                str(SR),
                "-c:a",
                "aac",
                "-b:a",
                "192k",
                str(out_m4a),
            ],
            stdout=log_f,
            stderr=log_f,
            check=True,
        )


def apply_camera_crop(canvas: np.ndarray, cx: float, cy: float, zoom: float) -> np.ndarray:
    if zoom <= 1.002:
        return canvas
    cw = W / zoom
    ch = H / zoom
    x0 = float(np.clip(cx - cw * 0.5, 0.0, W - cw))
    y0 = float(np.clip(cy - ch * 0.5, 0.0, H - ch))
    pil = Image.fromarray(np.clip(canvas, 0, 255).astype(np.uint8), mode="RGB")
    cropped = pil.crop((int(round(x0)), int(round(y0)), int(round(x0 + cw)), int(round(y0 + ch))))
    return np.asarray(cropped.resize((W, H), Image.Resampling.BILINEAR), dtype=np.float32)


def wrap_two_lines(draw: ImageDraw.ImageDraw, text: str, max_w: int = 920) -> list[str]:
    words = text.split()
    lines: list[str] = []
    cur = ""
    for w in words:
        cand = f"{cur} {w}".strip()
        bb = draw.textbbox((0, 0), cand, font=FONT_SUB)
        if bb[2] - bb[0] <= max_w or not cur:
            cur = cand
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines[:3]


def draw_film_overlay(
    frame: np.ndarray,
    shot_idx: int,
    local_t: float,
    shot_dur: float,
    vo_dur: float,
    global_t: float,
    total_dur: float,
) -> np.ndarray:
    img = Image.fromarray(np.clip(frame, 0, 255).astype(np.uint8), mode="RGB").convert("RGBA")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(ov)

    _, lead, _, speaker, phrases = SHOTS[shot_idx]

    # Subtle pure @y4toooo corner watermark (top center, faint)
    tag = "@y4toooo"
    tb = draw.textbbox((0, 0), tag, font=FONT_TAG)
    tx = (W - (tb[2] - tb[0])) // 2
    draw.text((tx, 108), tag, font=FONT_TAG, fill=(228, 234, 244, 155))

    # Synced short phrase subtitle during VO window
    vo_t = local_t - lead
    if 0.0 <= vo_t <= vo_dur + 0.15 and phrases:
        weights = [max(1, len(p)) for p in phrases]
        total_w = sum(weights)
        acc = 0.0
        active_p = phrases[-1]
        p_local = 0.0
        p_dur = vo_dur
        for p, wt in zip(phrases, weights):
            pd = vo_dur * (wt / total_w)
            if vo_t < acc + pd:
                active_p = p
                p_local = vo_t - acc
                p_dur = pd
                break
            acc += pd

        fade_in = min(1.0, p_local / 0.18)
        fade_out = min(1.0, max(0.0, (p_dur - p_local) / 0.18))
        alpha = int(250 * fade_in * fade_out)

        if speaker:
            sp_bb = draw.textbbox((0, 0), speaker, font=FONT_TAG)
            sx = (W - (sp_bb[2] - sp_bb[0])) // 2
            sp_col = (255, 186, 86, alpha) if speaker == "KURO" else (164, 198, 238, alpha)
            draw.text((sx, 1595), speaker, font=FONT_TAG, fill=sp_col)

        lines = wrap_two_lines(draw, active_p, max_w=920)
        y_start = 1642 if len(lines) <= 2 else 1618
        for li, ln in enumerate(lines):
            bb = draw.textbbox((0, 0), ln, font=FONT_SUB)
            lx = (W - (bb[2] - bb[0])) // 2
            ly = y_start + li * 54
            for ox, oy in ((0, 3), (2, 2), (-2, 2), (0, -2)):
                draw.text((lx + ox, ly + oy), ln, font=FONT_SUB, fill=(8, 10, 14, int(alpha * 0.85)))
            draw.text((lx, ly), ln, font=FONT_SUB, fill=(255, 255, 255, alpha))

    # Subtle Shot 06 end title card fading in during final 2.8s
    if shot_idx == 5:
        rem = shot_dur - local_t
        if rem < 2.8:
            t_in = min(1.0, (2.8 - rem) / 0.85)
            ta = int(248 * t_in)
            title = "THE LAST LANTERN"
            sub = "@y4toooo"
            bb1 = draw.textbbox((0, 0), title, font=FONT_TITLE)
            bb2 = draw.textbbox((0, 0), sub, font=FONT_TAG)
            x1 = (W - (bb1[2] - bb1[0])) // 2
            x2 = (W - (bb2[2] - bb2[0])) // 2
            y1 = 360
            draw.text((x1, y1 + 3), title, font=FONT_TITLE, fill=(8, 10, 14, int(ta * 0.8)))
            draw.text((x1, y1), title, font=FONT_TITLE, fill=(255, 240, 206, ta))
            draw.rectangle((W // 2 - int(110 * t_in), y1 + 76, W // 2 + int(110 * t_in), y1 + 80), fill=(255, 186, 86, ta))
            draw.text((x2, y1 + 98), sub, font=FONT_TAG, fill=(235, 238, 244, int(ta * 0.9)))

    # Minimal bottom hairline progress bar
    prog = float(np.clip(global_t / max(0.01, total_dur), 0.0, 1.0))
    draw.rectangle((120, 1825, 960, 1830), fill=(255, 255, 255, 50))
    draw.rectangle((120, 1825, 120 + int(840 * prog), 1830), fill=(255, 186, 86, 230))

    return np.asarray(Image.alpha_composite(img, ov).convert("RGB"), dtype=np.float32)


def render_shot_frame(
    scene: NoirBridgeScene,
    shot_idx: int,
    local_t: float,
    shot_dur: float,
    gt: float,
    talking_val: float,
) -> np.ndarray:
    u = float(np.clip(local_t / max(0.01, shot_dur), 0.0, 1.0))
    by = scene.bridge_y + 16

    if shot_idx == 0:
        # Shot 01 — Wide Establishing Bridge (dawn=0.0, slow left->right track)
        cam_x = -30.0 + 65.0 * u
        dawn = 0.0
        rain_i = 0.95
        mist_i = 0.85
        canvas = scene.render_background(gt, camera_x=cam_x, dawn_factor=dawn, mist_intensity=mist_i)
        img = Image.fromarray(np.clip(canvas, 0, 255).astype(np.uint8), mode="RGB")
        d = ImageDraw.Draw(img, "RGBA")
        kx = 240.0 + 250.0 * u
        lx, ly = draw_kuro(d, kx, by, scale=0.92, t=gt, pose="walk", expression="weary", facing=1, lantern_glow=0.95)
        canvas = np.asarray(img, dtype=np.float32)
        add_glow(canvas, scene.lantern_bloom, lx, ly, 0.48)
        scene.draw_rain(canvas, gt, intensity=rain_i, slope_x=0.25)
        return apply_camera_crop(canvas, 540.0 + 30.0 * u, 990.0, 1.0 + 0.06 * u)

    if shot_idx == 1:
        # Shot 02 — Medium Walk Cycle (heavier rain, dipping flame)
        cam_x = 35.0 + 55.0 * u
        dawn = 0.05
        rain_i = 1.20
        mist_i = 0.95
        lglow = 0.95 - 0.35 * u
        canvas = scene.render_background(gt, camera_x=cam_x, dawn_factor=dawn, mist_intensity=mist_i)
        img = Image.fromarray(np.clip(canvas, 0, 255).astype(np.uint8), mode="RGB")
        d = ImageDraw.Draw(img, "RGBA")
        kx = 420.0 + 175.0 * u
        lx, ly = draw_kuro(d, kx, by, scale=0.98, t=gt, pose="walk", expression="weary", facing=1, lantern_glow=lglow)
        canvas = np.asarray(img, dtype=np.float32)
        add_glow(canvas, scene.lantern_bloom, lx, ly, 0.46 * lglow)
        scene.draw_rain(canvas, gt, intensity=rain_i, slope_x=0.27)
        return apply_camera_crop(canvas, kx + 18.0, 1135.0, 1.38)

    if shot_idx == 2:
        # Shot 03 — Discovery Reveal (pan revealing REN seated with burnt matchstick)
        cam_x = 0.0 + 75.0 * u
        dawn = 0.10
        rain_i = 0.92
        mist_i = 0.80
        canvas = scene.render_background(gt, camera_x=cam_x, dawn_factor=dawn, mist_intensity=mist_i)
        img = Image.fromarray(np.clip(canvas, 0, 255).astype(np.uint8), mode="RGB")
        d = ImageDraw.Draw(img, "RGBA")
        lx, ly = draw_kuro(d, 300.0, by, scale=0.98, t=gt, pose="idle", expression="neutral", facing=1, lantern_glow=0.82)
        ex, ey = draw_ren(d, 800.0, by, scale=0.96, t=gt, pose="sit", expression="questioning", facing=-1)
        canvas = np.asarray(img, dtype=np.float32)
        add_glow(canvas, scene.lantern_bloom, lx, ly, 0.42)
        add_glow(canvas, scene.lantern_bloom, ex, ey, 0.16)
        scene.draw_rain(canvas, gt, intensity=rain_i, slope_x=0.24)
        return apply_camera_crop(canvas, 555.0 + 40.0 * u, 1140.0, 1.08 + 0.08 * u)

    if shot_idx == 3:
        # Shot 04 — REN Speaking Close-Up (RMS lip-sync!)
        cam_x = 75.0
        dawn = 0.16
        rain_i = 0.86
        mist_i = 0.72
        ren_expr = "questioning" if u < 0.48 else "sad"
        canvas = scene.render_background(gt, camera_x=cam_x, dawn_factor=dawn, mist_intensity=mist_i)
        img = Image.fromarray(np.clip(canvas, 0, 255).astype(np.uint8), mode="RGB")
        d = ImageDraw.Draw(img, "RGBA")
        lx, ly = draw_kuro(d, 315.0, by, scale=0.98, t=gt, pose="idle", expression="weary", facing=1, lantern_glow=0.85)
        ex, ey = draw_ren(d, 775.0, by, scale=1.00, t=gt, pose="sit", expression=ren_expr, facing=-1, talking=talking_val)
        canvas = np.asarray(img, dtype=np.float32)
        add_glow(canvas, scene.lantern_bloom, lx, ly, 0.42)
        add_glow(canvas, scene.lantern_bloom, ex, ey, 0.15)
        scene.draw_rain(canvas, gt, intensity=rain_i, slope_x=0.23)
        return apply_camera_crop(canvas, 725.0, 1185.0, 1.54)

    if shot_idx == 4:
        # Shot 05 — KURO Kneeling Reply & Lantern Hold-Out (RMS lip-sync!)
        cam_x = 60.0
        dawn = 0.18 + 0.14 * u
        rain_i = 0.78 - 0.18 * u
        mist_i = 0.65
        lglow = 1.02 + 0.32 * u
        ren_pose = "sit" if u < 0.45 else "reach"
        ren_expr = "questioning" if u < 0.55 else "soft_smile"
        canvas = scene.render_background(gt, camera_x=cam_x, dawn_factor=dawn, mist_intensity=mist_i)
        img = Image.fromarray(np.clip(canvas, 0, 255).astype(np.uint8), mode="RGB")
        d = ImageDraw.Draw(img, "RGBA")
        lx, ly = draw_kuro(d, 435.0, by, scale=1.02, t=gt, pose="kneel", expression="soft_smile", facing=1, talking=talking_val, lantern_glow=lglow)
        ex, ey = draw_ren(d, 745.0, by, scale=0.98, t=gt, pose=ren_pose, expression=ren_expr, facing=-1)
        canvas = np.asarray(img, dtype=np.float32)
        add_glow(canvas, scene.lantern_bloom, lx, ly, 0.58 * lglow)
        add_glow(canvas, scene.lantern_bloom, ex, ey, 0.12)
        scene.draw_rain(canvas, gt, intensity=rain_i, slope_x=0.21)
        return apply_camera_crop(canvas, 565.0, 1185.0, 1.46)

    # Shot 06 — Wide Dawn Pull-Back (lantern set cleanly between them, storm -> amber dawn!)
    cam_x = 40.0 * (1.0 - u)
    dawn = 0.32 + 0.56 * u
    rain_i = 0.75 * (1.0 - u) + 0.18 * u
    mist_i = 0.58 * (1.0 - 0.4 * u)
    canvas = scene.render_background(gt, camera_x=cam_x, dawn_factor=dawn, mist_intensity=mist_i)
    img = Image.fromarray(np.clip(canvas, 0, 255).astype(np.uint8), mode="RGB")
    d = ImageDraw.Draw(img, "RGBA")
    draw_kuro(d, 405.0, by, scale=0.96, t=gt, pose="kneel", expression="soft_smile", facing=1, lantern_glow=0.0)
    draw_ren(d, 725.0, by, scale=0.95, t=gt, pose="sit", expression="soft_smile", facing=-1)
    # Lantern resting steadily on the wet stone bridge between them
    lx, ly = draw_lantern(d, 565.0, by - 48.0, scale=1.18, t=gt, glow=1.42, swing_bias=0.0)
    canvas = np.asarray(img, dtype=np.float32)
    add_glow(canvas, scene.lantern_bloom, lx, ly, 0.76)
    scene.draw_rain(canvas, gt, intensity=rain_i, slope_x=0.16)
    return apply_camera_crop(canvas, 540.0, 1020.0, 1.18 - 0.18 * u)


def main() -> int:
    t0 = time.perf_counter()
    PREVIEWS_DIR.mkdir(parents=True, exist_ok=True)
    OUT_MP4.parent.mkdir(parents=True, exist_ok=True)

    vo_paths = [VO_DIR / s[0] for s in SHOTS]
    vo_durs = [probe_duration(p) for p in vo_paths]
    vo_pcms = [decode_mp3_pcm(p, SR) for p in vo_paths]
    vo_envs = [build_rms_envelope(pcm, SR, FPS) for pcm in vo_pcms]

    shot_durs = [SHOTS[i][1] + vo_durs[i] + SHOTS[i][2] for i in range(len(SHOTS))]
    shot_starts: list[float] = []
    acc = 0.0
    for d in shot_durs:
        shot_starts.append(acc)
        acc += d
    total_dur = acc
    total_frames = int(round(total_dur * FPS))
    print(f"Rendering THE LAST LANTERN: {total_dur:.2f}s ({total_frames} frames @ {FPS} fps)")

    # Keyframe preview times (~52% through each shot for crisp representative action/subtitles)
    preview_times = [shot_starts[i] + shot_durs[i] * (0.62 if i == 5 else 0.52) for i in range(len(SHOTS))]
    saved_shots: set[int] = set()

    scene = NoirBridgeScene(W, H, seed=42)
    rng_grain = np.random.default_rng(77)
    grain_bank = [
        np.repeat(np.repeat(rng_grain.normal(0.0, 2.2, (H // 2, W // 2, 1)).astype(np.float32), 2, axis=0), 2, axis=1)
        for _ in range(6)
    ]

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        master_m4a = tmp / "master_audio.m4a"
        t_a = time.perf_counter()
        build_master_audio(master_m4a, shot_durs, shot_starts, vo_pcms, tmp)
        print(f"Master audio (-14 LUFS, 48kHz) built in {time.perf_counter() - t_a:.2f}s")

        ff_log = tmp / "video_ff.log"
        with open(ff_log, "wb") as log_f:
            proc = subprocess.Popen(
                [
                    "ffmpeg",
                    "-y",
                    "-v",
                    "error",
                    "-f",
                    "rawvideo",
                    "-vcodec",
                    "rawvideo",
                    "-s",
                    f"{W}x{H}",
                    "-pix_fmt",
                    "rgb24",
                    "-r",
                    str(FPS),
                    "-i",
                    "pipe:0",
                    "-i",
                    str(master_m4a),
                    "-c:v",
                    "libx264",
                    "-preset",
                    "medium",
                    "-crf",
                    "18",
                    "-pix_fmt",
                    "yuv420p",
                    "-c:a",
                    "copy",
                    "-shortest",
                    "-movflags",
                    "+faststart",
                    str(OUT_MP4),
                ],
                stdin=subprocess.PIPE,
                stdout=log_f,
                stderr=log_f,
            )
            assert proc.stdin is not None

            dissolve_dur = 0.28
            for f_idx in range(total_frames):
                gt = f_idx / FPS
                s_idx = len(SHOTS) - 1
                for i in range(len(SHOTS)):
                    if gt < shot_starts[i] + shot_durs[i]:
                        s_idx = i
                        break
                local_t = gt - shot_starts[s_idx]
                vo_t = local_t - SHOTS[s_idx][1]
                talking_val = 0.0
                if s_idx in (3, 4) and 0.0 <= vo_t <= vo_durs[s_idx]:
                    ef = int(min(len(vo_envs[s_idx]) - 1, max(0, vo_t * FPS)))
                    talking_val = float(vo_envs[s_idx][ef])

                frame = render_shot_frame(scene, s_idx, local_t, shot_durs[s_idx], gt, talking_val)

                # Smooth cross-dissolve between shots
                if s_idx > 0 and local_t < dissolve_dur:
                    alpha = local_t / dissolve_dur
                    prev_frame = render_shot_frame(scene, s_idx - 1, shot_durs[s_idx - 1], shot_durs[s_idx - 1], gt, 0.0)
                    frame = prev_frame * (1.0 - alpha) + frame * alpha

                # Subtle live film grain
                frame += grain_bank[f_idx % len(grain_bank)]
                # Subtitles + pure @y4toooo chrome + Shot 06 end card
                frame = draw_film_overlay(frame, s_idx, local_t, shot_durs[s_idx], vo_durs[s_idx], gt, total_dur)
                out_u8 = np.clip(frame, 0, 255).astype(np.uint8)

                for pi, pt in enumerate(preview_times):
                    if pi not in saved_shots and gt >= pt:
                        Image.fromarray(out_u8, mode="RGB").save(PREVIEWS_DIR / f"shot_{pi + 1:02d}.png")
                        saved_shots.add(pi)

                proc.stdin.write(out_u8.tobytes())

            proc.stdin.close()
            ret = proc.wait()
            if ret != 0:
                err = ff_log.read_text(encoding="utf-8", errors="replace")
                raise RuntimeError(f"ffmpeg encode failed ({ret}):\n{err}")

    print(f"Done! {OUT_MP4} rendered in {time.perf_counter() - t0:.2f}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
