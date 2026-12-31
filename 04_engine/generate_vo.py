"""Generate clean edge-tts neural voiceover clips for THE LAST LANTERN (@y4toooo).

Outputs:
  studio_v2/05_output/vo/shot_01.mp3 .. shot_06.mp3
Prints exact word counts and ffprobe durations per shot.
"""

from __future__ import annotations

import asyncio
import json
import subprocess
from pathlib import Path

import edge_tts

ROOT = Path(__file__).resolve().parent.parent
OUT_VO = ROOT / "05_output" / "vo"

# (filename, speaker, voice, rate, pitch, text)
SHOTS = [
    (
        "shot_01.mp3",
        "NARRATOR",
        "en-US-ChristopherNeural",
        "-3%",
        "-2Hz",
        "Every night, Kuro walked the same wet bridge with a brass lantern. Each time he stopped to wait for someone, the wick burned lower.",
    ),
    (
        "shot_02.mp3",
        "NARRATOR",
        "en-US-ChristopherNeural",
        "-3%",
        "-2Hz",
        "His coat was soaked. The rain kept eating the flame. Still, he checked every empty arch ahead.",
    ),
    (
        "shot_03.mp3",
        "NARRATOR",
        "en-US-ChristopherNeural",
        "-3%",
        "-2Hz",
        "Near the far lamppost sat a younger boy, his own face, staring at a burnt-out match.",
    ),
    (
        "shot_04.mp3",
        "REN",
        "en-US-GuyNeural",
        "+1%",
        "+3Hz",
        "Why keep carrying something that heavy? Nobody's coming back. My match went out hours ago.",
    ),
    (
        "shot_05.mp3",
        "KURO",
        "en-US-ChristopherNeural",
        "-3%",
        "-2Hz",
        "I know. I'm not waiting for them anymore. I just didn't want you sitting here in the rain alone.",
    ),
    (
        "shot_06.mp3",
        "NARRATOR",
        "en-US-ChristopherNeural",
        "-3%",
        "-2Hz",
        "Kuro set the lantern between them, and the flame steadied. The bridge stayed long, just not empty.",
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


async def synth_all() -> None:
    OUT_VO.mkdir(parents=True, exist_ok=True)
    total_words = 0
    total_dur = 0.0
    print("Generating edge-tts clips for THE LAST LANTERN...")
    for fname, speaker, voice, rate, pitch, text in SHOTS:
        out_path = OUT_VO / fname
        comm = edge_tts.Communicate(text=text, voice=voice, rate=rate, pitch=pitch)
        await comm.save(str(out_path))
        dur = probe_duration(out_path)
        wc = len(text.split())
        total_words += wc
        total_dur += dur
        print(f"  {fname} | {speaker:<8} | {voice:<23} | {wc:2d} words | {dur:5.2f}s | {text}")
    print(f"\nTotal VO: {total_words} words | {total_dur:.2f}s raw speech -> {OUT_VO}")


if __name__ == "__main__":
    asyncio.run(synth_all())
