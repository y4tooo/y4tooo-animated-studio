"""Stitch Blender PNG frames into a mastered 30 fps H.264/AAC MP4 (@y4toooo).

Zero-bloat Python stdlib + NumPy + ffmpeg stitcher for Day 06 Blender cinema renders:
- Finds frame_*.png sorted numerically inside the chosen folder (default: frames_v2/,
  falling back to frames/ beside this script).
- Synthesizes a fast copyright-free atmospheric rain + warm A-minor pad + gentle
  low pulse in NumPy matching the exact frame duration @ 30 fps.
- Masters audio via single-pass ffmpeg loudnorm (-14 LUFS, 48 kHz, AAC 192 kbps).
- Encodes video as H.264 High, yuv420p, -movflags +faststart -> day06_cinema_shot.mp4.
- Logs ffmpeg stderr to a temp file (zero pipe deadlocks) and verifies with ffprobe.

Usage:
  python studio_v3_research/blender_scripts/stitch_blender_mp4.py
  python studio_v3_research/blender_scripts/stitch_blender_mp4.py path/to/frames
  python studio_v3_research/blender_scripts/stitch_blender_mp4.py --dry-run
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import tempfile
import time
import wave
from pathlib import Path

import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
DEFAULT_OUT = SCRIPT_DIR / "day06_cinema_shot.mp4"
FPS = 30
SR = 48000


def natural_key(path: Path) -> list[int | str]:
    parts = re.split(r"(\d+)", path.name)
    return [int(p) if p.isdigit() else p.lower() for p in parts]


def resolve_frames_dir(arg: str | None) -> Path:
    if arg:
        return Path(arg).expanduser().resolve()
    v2 = SCRIPT_DIR / "frames_v2"
    if v2.exists() and any(v2.glob("frame_*.png")):
        return v2
    v1 = SCRIPT_DIR / "frames"
    if v1.exists():
        return v1
    return v2


def find_frames(frames_dir: Path) -> list[Path]:
    if not frames_dir.exists():
        return []
    return sorted(frames_dir.glob("frame_*.png"), key=natural_key)


def fast_boxcar(x: np.ndarray, k: int) -> np.ndarray:
    cs = np.cumsum(np.concatenate(([0.0], x.astype(np.float64))))
    sm = (cs[k:] - cs[:-k]) / k
    pl = k // 2
    pr = x.size - sm.size - pl
    return np.pad(sm.astype(np.float32), (pl, max(0, pr)), mode="edge")[: x.size]


def build_audio(out_m4a: Path, duration: float, tmp: Path) -> float:
    """Fast NumPy synthesis: atmospheric rain + warm A-minor pad + gentle low pulse -> -14 LUFS AAC."""
    t0 = time.perf_counter()
    n_samples = max(1, int(round(duration * SR)))
    t = np.arange(n_samples, dtype=np.float32) / SR

    # Warm A-minor ambient pad
    pad = (
        0.055 * np.sin(2 * np.pi * 55.0 * t)
        + 0.042 * np.sin(2 * np.pi * 110.0 * t)
        + 0.032 * np.sin(2 * np.pi * 130.81 * t) * (0.72 + 0.28 * np.sin(2 * np.pi * 0.22 * t))
        + 0.025 * np.sin(2 * np.pi * 164.81 * t) * (0.68 + 0.32 * np.cos(2 * np.pi * 0.17 * t))
    )

    # Gentle low pulse every 2.0s for subtle cinematic pacing
    pulse = np.zeros(n_samples, dtype=np.float32)
    for beat_t in np.arange(0.0, duration, 2.0):
        s0 = int(beat_t * SR)
        s1 = min(n_samples, s0 + int(1.1 * SR))
        if s1 > s0:
            dt = np.arange(s1 - s0, dtype=np.float32) / SR
            pulse[s0:s1] += 0.11 * np.sin(2 * np.pi * 48.0 * dt) * np.exp(-6.2 * dt)

    # Soft filtered rain bed (O(N) cumsum smoothing, zero aevalsrc hangs)
    rng = np.random.default_rng(606)
    rain = fast_boxcar(rng.normal(0.0, 1.0, n_samples).astype(np.float32), 15) * 0.048

    mix = pad + pulse + rain
    fi = min(n_samples, int(0.25 * SR))
    fo = min(n_samples, int(0.65 * SR))
    mix[:fi] *= np.linspace(0.0, 1.0, fi, dtype=np.float32)
    mix[-fo:] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)

    peak = float(np.max(np.abs(mix)))
    if peak > 0.95:
        mix *= 0.95 / peak

    raw_wav = tmp / "cinema_raw.wav"
    with wave.open(str(raw_wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes((np.clip(mix, -1.0, 1.0) * 32767.0).astype(np.int16).tobytes())

    log_path = tmp / "audio_ff.log"
    with open(log_path, "wb") as log_f:
        res = subprocess.run(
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
        )
    if res.returncode != 0:
        raise RuntimeError(f"ffmpeg audio mastering failed:\n{log_path.read_text(errors='replace')}")
    return time.perf_counter() - t0


def probe_mp4(path: Path) -> dict:
    res = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration,size",
            "-show_entries",
            "stream=codec_name,codec_type,profile,width,height,r_frame_rate,sample_rate",
            "-of",
            "json",
            str(path),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    return json.loads(res.stdout)


def main() -> int:
    parser = argparse.ArgumentParser(description="Stitch Blender frame_*.png sequence into mastered MP4 (@y4toooo).")
    parser.add_argument("frames_dir", nargs="?", default=None, help="Folder containing frame_*.png (default: frames_v2/ or frames/).")
    parser.add_argument("-o", "--output", default=str(DEFAULT_OUT), help="Output MP4 path.")
    parser.add_argument("--fps", type=int, default=FPS, help="Frame rate (default: 30).")
    parser.add_argument("--dry-run", action="store_true", help="Validate paths, frame count, and ffmpeg plan without encoding.")
    args = parser.parse_args()

    frames_dir = resolve_frames_dir(args.frames_dir)
    out_mp4 = Path(args.output).expanduser().resolve()
    frames = find_frames(frames_dir)

    if args.dry_run:
        n = len(frames)
        dur = (n / args.fps) if n else (180 / args.fps)
        print(f"[DRY RUN] Frames directory: {frames_dir}")
        print(f"[DRY RUN] Discovered frame_*.png: {n}")
        print(f"[DRY RUN] Target FPS: {args.fps} | Est. duration: {dur:.2f}s ({'from frames' if n else '180-frame preview default'})")
        print(f"[DRY RUN] Audio plan: NumPy rain + A-minor pad + 2s pulse -> loudnorm -14 LUFS / 48 kHz / AAC 192 kbps")
        print(f"[DRY RUN] Video plan: libx264 High profile, yuv420p, -movflags +faststart -> {out_mp4}")
        return 0

    if not frames:
        print(f"No frame_*.png files found in: {frames_dir}")
        print("Render the PNG sequence from Blender first, then re-run this script.")
        return 1

    duration = len(frames) / args.fps
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    print(f"Found {len(frames)} frames in {frames_dir} ({duration:.2f}s @ {args.fps} fps)")

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        master_m4a = tmp / "master_audio.m4a"
        audio_s = build_audio(master_m4a, duration, tmp)
        print(f"Synthesized & mastered audio (-14 LUFS, 48 kHz) in {audio_s:.2f}s")

        # Concat list supports arbitrary frame numbering cleanly
        list_file = tmp / "frames.txt"
        frame_dur = 1.0 / args.fps
        lines = []
        for f in frames:
            lines.append(f"file '{f.as_posix()}'")
            lines.append(f"duration {frame_dur:.9f}")
        # Repeat last frame per ffmpeg concat demuxer convention
        lines.append(f"file '{frames[-1].as_posix()}'")
        list_file.write_text("\n".join(lines), encoding="utf-8")

        log_path = tmp / "video_ff.log"
        with open(log_path, "wb") as log_f:
            res = subprocess.run(
                [
                    "ffmpeg",
                    "-y",
                    "-v",
                    "error",
                    "-f",
                    "concat",
                    "-safe",
                    "0",
                    "-i",
                    str(list_file),
                    "-i",
                    str(master_m4a),
                    "-r",
                    str(args.fps),
                    "-c:v",
                    "libx264",
                    "-profile:v",
                    "high",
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
                    str(out_mp4),
                ],
                stdout=log_f,
                stderr=log_f,
            )
        if res.returncode != 0:
            raise RuntimeError(f"ffmpeg video stitch failed:\n{log_path.read_text(errors='replace')}")

    info = probe_mp4(out_mp4)
    print(f"Created: {out_mp4}")
    print(json.dumps(info, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
