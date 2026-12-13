"""Render verified recordings. Run on the mini after making the NPZ files and voice clips."""

import json
import math
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw

from cabinet import FPS
from graphics import (
    COL,
    DIM,
    GOLD,
    INK,
    PAPER,
    caption,
    compose,
    flag,
    panel,
    text,
)
from race import road
from story import BUILD, CUTS, clip

SR, RATE = 48000, 30
SPF = SR // RATE
OUT = Path("renders")
OUT.mkdir(exist_ok=True)


@lru_cache(None)
def load(name):
    if Path(f"tapes/racer/{name}.proof").is_file():
        from telemetry import trained

        return trained(name)
    rows = [json.loads(s) for s in Path(f"tapes/{name}.jsonl").read_text().splitlines()]
    with np.load(BUILD / (name + ".npz")) as a:
        frames, audio = a["images"], a["audio"].astype(np.float32) / 32768
    proof = json.loads(Path(f"tapes/{name}.result.json").read_text())
    assert len(frames) == (len(rows) - 1) * 30 + proof["frames"] and len(audio) == len(frames) * 792
    # Soften the arcade sound chip's sharp transitions before mixing in speech.
    window = np.hanning(19)
    audio = np.stack([np.convolve(ch, window / window.sum(), mode="same") for ch in audio.T], axis=1).astype(
        np.float32
    )
    final = dict(rows[-1], final=proof["score"])
    rows.extend([final] * (proof["frames"] // 30))
    return rows, frames, audio


def subtitles(script, start, duration):
    script = script.replace("Kwen", "Qwen").replace("J P", "JP").replace("Small L M two", "SmolLM2")
    lines = script.split("|")
    weights = np.array([len(s) + 4 * s.endswith((".", "?")) for s in lines])
    times = start + duration * np.r_[0, weights.cumsum()] / weights.sum()
    return list(zip(times, times[1:], lines))


def timeline(name):
    shots, cues = [], []
    t = 0
    for j, (tape, sec, title, line, *freeze) in enumerate(CUTS[name]):
        if line:
            vo, rate = sf.read(clip(line), dtype="float32", always_2d=True)
            assert rate == SR
            seconds = len(vo) / SR
            duration = math.ceil((seconds + (1.85 if j == len(CUTS[name]) - 1 else 0.53)) * RATE)
            cues += subtitles(line, t / RATE + 0.14, seconds)
        else:
            # Let the engine play at the normal, unducked level.
            duration = round((freeze[0] if freeze else 4) * RATE)
            vo = np.empty((0, 2))
        _rows, images, _ = load(tape)
        start = min(round(sec * FPS), len(images) - math.ceil(duration * FPS / RATE))
        if tape == "fastest":
            start = min(max(0, 278 + round(sec * FPS)), len(images) - math.ceil(duration * FPS / RATE))
        elif sec < 0:
            start = len(images) - math.ceil(duration * FPS / RATE)
        assert start >= 0
        held = freeze[0] if line and freeze else 0
        shots.append((t, duration, tape, start, title, vo, held))
        t += duration
    return t, shots, cues


def ramp(n):
    return (0.5 - 0.5 * np.cos(np.linspace(0, np.pi, n))).astype(np.float32)[:, None]


def mix(total, shots):
    track = np.zeros((total * SPF, 2), np.float32)
    duck = np.ones(len(track), np.float32)
    voice = np.zeros_like(track)
    last_extra = 0
    for i, (t, length, name, start, title, vo, held) in enumerate(shots):
        a, n = t * SPF, length * SPF
        src = load(name)[2]
        if held:
            # Let the engine fall quiet during analysis of the still.
            start = (held - 1) * 30
        extra = min(12000, len(src) - start * 792 - n, len(track) - a - n)
        b = src[start * 792 : start * 792 + n + max(extra, 0)].copy()
        fade = min(12000, len(b) // 2)
        if i and last_extra > 0:
            b[:last_extra] *= np.sin(np.linspace(0, np.pi / 2, last_extra))[:, None]
        else:
            b[:fade] *= ramp(fade)
        if extra > 0:
            b[-extra:] *= np.cos(np.linspace(0, np.pi / 2, extra))[:, None]
        else:
            b[-fade:] *= ramp(fade)[::-1]
        last_extra = extra
        if held:
            b[:SR] *= ramp(SR)[::-1]
            b[SR:] = 0
        track[a : a + len(b)] += b
        if not len(vo):
            continue
        k = a + round(0.14 * SR)
        voice[k : k + len(vo)] = vo
        lo, hi = k - 6000, k + len(vo) + 12000
        duck[lo:hi] = np.minimum(
            duck[lo:hi], np.interp(np.arange(lo, hi), [lo, k, k + len(vo), hi], [1, 0.20, 0.20, 1])
        )
    return voice + track * duck[:, None] * 0.47


def frames(shots, cues, short):
    cue = 0
    for t, length, name, start, title, vo, held in shots:
        rows, images, _ = load(name)
        prev = None
        for j in range(length):
            f = (held - 1) * 30 - 1 if held else start + int(j * FPS / RATE)
            row = rows[held or f // 30 + 1]
            if row is not prev:
                bg = panel(name, row, title, short, held)
                prev = row
            overlay = held or title == "READING THE ROAD"
            facts = road(Image.fromarray(images[f])) if overlay and not held else row["facts"]
            im = compose(bg, images[f], short, held, facts, overlay, row["move"]["why"])
            now = (t + j) / RATE
            while cue + 1 < len(cues) and cues[cue][1] <= now:
                cue += 1
            if cues[cue][0] - 0.08 <= now < cues[cue][1] + 0.12:
                caption(im, cues[cue][2], short)
            yield im


def comparison(total):
    """Both uncut trials start on the very same emulated frame."""
    for j in range(total):
        im = Image.new("RGB", (1920, 1080), INK)
        d = ImageDraw.Draw(im)
        flag(d, 46, 42, 14)
        text(d, 158, 76, "POLE POSITION", 68)
        text(d, 1876, 73, "QWEN3 4B    /    FUJI QUALIFYING", 42, GOLD, "mono", "rm")
        for name, x in (("hold", 32), ("tap", 976)):
            rows, images, _ = load(name)
            f = min(len(images) - 1, int(j * FPS / RATE))
            row = rows[f // 30 + 1]
            color = COL[name]
            text(d, x, 162, "01   /   30-FRAME HOLD" if name == "hold" else "02   /   4-FRAME TAP", 49, color)
            text(
                d,
                x + 912,
                162,
                "SIGNED OFFSETS" if name == "hold" else "DIRECTIONS IN WORDS",
                30,
                DIM,
                "mono",
                "rm",
            )
            im.paste(Image.fromarray(images[f]).resize((912, 684), Image.Resampling.NEAREST), (x, 205))
            d.rectangle((x, 893, x + 911, 900), color)
            if "final" in row:
                text(d, x, 962, "FINAL SCORE", 52, color)
                text(d, x + 912, 969, f"{row['final']:,} PTS", 82, PAPER, "din", "rm")
                continue
            move = row["move"]
            text(d, x, 952, ("  /  ".join(move[k].upper() for k in ("steer", "pedal", "gear"))), 46, color)
            score = row.get("final", row["facts"]["score"])
            text(d, x + 912, 952, f"{score:,} PTS", 50, PAPER, "din", "rm")
            text(d, x, 1021, "“" + move["why"] + "”", 33, PAPER, "bold", width=900)
        yield im


def stamp(seconds):
    ms = round(seconds * 1000)
    return f"00:{ms // 60000:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def render(name, director=None):
    wide = (director is not None and name != "made-it") or name in ("story", "duel")
    if name == "duel":
        src = load("tap")[2]
        total = math.ceil(len(src) / SPF) + 60
        audio = np.pad(src, ((0, total * SPF - len(src)), (0, 0)))
        audio[:12000] *= ramp(12000)
        audio[len(src) - 72000 : len(src)] *= ramp(72000)[::-1]
        seq, marks = comparison(total), []
    else:
        total, shots, cues = timeline(name)
        audio = mix(total, shots)
        seq = director(shots, cues) if director else frames(shots, cues, not wide)
        marks = [s[0] / RATE for s in shots]
        (OUT / (name + ".srt")).write_text(
            "".join(f"{j}\n{stamp(a)} --> {stamp(b)}\n{s}\n\n" for j, (a, b, s) in enumerate(cues, 1))
        )
    audio[-72000:] *= ramp(72000)[::-1]
    audio[:2400] *= ramp(2400)
    wav = BUILD / (name + ".wav")
    sf.write(wav, audio, SR, subtype="FLOAT")
    report = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", wav, "-af", "loudnorm=print_format=json", "-f", "null", "-"],
        capture_output=True,
        check=True,
        text=True,
    ).stderr
    lv = json.loads(report[report.rindex("{") : report.rindex("}") + 1])
    gain = min(-15 - float(lv["input_i"]), -2 - float(lv["input_tp"]))
    out = OUT / (name + ".mp4")
    print(name, total / RATE, "seconds", lv["input_i"], "LUFS before gain", gain, flush=True)
    cmd = [
        "ffmpeg",
        "-loglevel",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        "1920x1080" if wide else "1080x1920",
        "-r",
        str(RATE),
        "-i",
        "-",
        "-i",
        wav,
        "-af",
        f"volume={gain}dB",
        "-c:a",
        "aac",
        "-b:a",
        "224k",
        "-c:v",
        "h264_videotoolbox",
        "-b:v",
        "12M",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        out,
    ]
    if "--sound" in sys.argv:
        out = BUILD / (name + ".m4a")
        subprocess.run(
            [
                "ffmpeg",
                "-loglevel",
                "error",
                "-y",
                "-i",
                wav,
                "-af",
                f"volume={gain}dB",
                "-c:a",
                "aac",
                "-b:a",
                "224k",
                out,
            ],
            check=True,
        )
    else:
        encode(cmd, seq)
    check = Path.home() / ".claude/skills/mixing-glitch-free-voiceovers/check_audio.py"
    subprocess.run(
        [sys.executable, check, out, "--premix", wav, "--marks", ",".join(map(str, marks))], check=True
    )


def encode(cmd, seq):
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
        for im in seq:
            proc.stdin.write(im.tobytes())
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError("Encoder failed")


if __name__ == "__main__":
    for name in [s for s in sys.argv[1:] if s != "--sound"] or [*CUTS, "duel"]:
        render(name)
