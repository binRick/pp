"""Render the six-frame controls alongside their matched game frames and cabinet audio."""

import json
from itertools import pairwise
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import render
from cabinet import FPS
from graphics import CYAN, DIM, GOLD, INK, PANEL, PAPER, RED, RULE, caption, flag, text

NAMES = {
    "pass": "FINAL RUN",
    "unchanged": "QUALIFYING SETTINGS",
    "grandprix": "RACE TRAINING",
    "launch": "STRAIGHT START",
    "rookie": "FIRST GENERATION",
    "points": "POINTS TRAINING",
    "firstgrid": "SECTION TRAINING",
    "fastest": "LAP TIME TRAINING",
    "refined": "FINAL TUNING",
}
COLOR = {
    "pass": "#83ffab",
    "unchanged": RED,
    "grandprix": CYAN,
    "launch": "#83ffab",
    "rookie": RED,
    "points": "#c79dff",
    "firstgrid": GOLD,
    "fastest": CYAN,
    "refined": "#83ffab",
}
PLACE = {"pass": 3, "launch": 3, "unchanged": 3, "grandprix": 3, "firstgrid": 7, "fastest": 4, "refined": 3}


def trained(name):
    proof = json.loads(Path(f"tapes/racer/{name}.proof").read_text())
    if proof["grid"] != PLACE.get(name):
        raise ValueError("Unexpected grid position")
    with np.load(f"build/{name}.npz") as data:
        frames = data["images"]
        audio = data["audio"]
        if name == "fastest":
            frames = np.concatenate((np.load("build/lights.npy"), frames))
            audio = np.concatenate((data["intro"], audio))
    assert len(frames) * 792 == len(audio)
    # Soft low-pass for chip audio, retaining the cabinet's own speech.
    w = np.hanning(15)
    sound = (
        np.stack([np.convolve(x, w / w.sum(), "same") for x in audio.T], axis=1).astype(np.float32) / 32768
    )
    return proof, frames, sound


def panel(name, proof, f, short, heading):
    color = COLOR[name]
    lap = proof["lap"]
    rows = proof["steps"]
    i = max(0, f // 6)
    _, clock, speed, score, buttons, _ = rows[i]
    button = buttons[0]
    move = "RIGHT" if button & 128 else "LEFT" if button & 64 else "STRAIGHT"
    pedal = "GAS" if button & 2048 else "BRAKE" if button & 1024 else "COAST"
    gear = "HIGH" if sum(bool(r[4][0] & 1) for r in rows[: i + 1]) % 2 else "LOW"
    race = name in ("unchanged", "grandprix", "launch", "pass") and f >= 3000
    results = not race and lap and f >= lap[0]
    racing = results and clock >= 50
    state = (
        "START SIGNAL"
        if f < 0
        else "RACE START"
        if racing
        else "QUALIFIED"
        if results
        else "TIME EXPIRED"
        if clock == 0
        else "QUALIFYING"
    )
    readout = f"{speed} KM/H" if f >= 0 else "FUJI"
    line = f"{move}   /   {pedal}   /   {gear}"
    if results and not racing:
        readout = f"{lap[1] / 100:.2f} S"
        line = f"GRID POSITION     {PLACE[name]}"
    if f < 0:
        line = "ARCADE AUDIO"
    if clock == 0 and not results:
        line = "NO GRID POSITION"
    if race:
        extended = sum(r[1] > p[1] + 5 for p, r in pairwise(rows[500 : i + 1]))
        state = f"RACE   /   LAP {extended + 1}"
        if not clock:
            state, readout, line = "TIME EXPIRED", "FUJI", "EXTENDED PLAY" if extended else "NO EXTENSION"
    goal = "race_centiseconds" in proof and f >= 10566
    if goal:
        state, readout, line = (
            "FINISHED",
            f"{proof['race_centiseconds'] / 100:.2f} S",
            "3 LAPS   /   1 SECOND LEFT",
        )
    out = Image.new("RGB", (1080, 1920) if short else (1920, 1080), INK)
    d = ImageDraw.Draw(out)
    for a in range(0, out.width + 200, 40):
        d.line((a, 0, a - 168, 275), "#12243b", 2)
    if short:
        flag(d, 72, 96, 12)
        text(d, 172, 121, "POLE POSITION", 48)
        text(d, 996, 119, "FUJI   /   TRAINING", 32, color, "mono", "rm")
        text(d, 540, 235, heading, 110, PAPER, "din", "mm", 966)
        d.rectangle((0, 314, 1080, 1152), color)
        d.rectangle((0, 1152, 1080, 1420), PANEL)
        text(d, 68, 1220, state, 46, color)
        text(d, 941, 1220, readout, 57, PAPER, "din", "rm")
        text(d, 68, 1342, line, 68, GOLD if "BRAKE" in line else PAPER, width=853)
        return out
    flag(d, 50, 36, 14)
    text(d, 163, 75, "POLE POSITION", 69)
    text(d, 556, 70, "FUJI   /   DRIVER TRAINING", 29, DIM, "mono")
    text(d, 1874, 74, heading, 68, GOLD, "din", "rm", 770)
    d.rectangle((36, 126, 1163, 976), color)
    d.rectangle((1192, 126, 1884, 976), PANEL)
    d.rectangle((1192, 126, 1204, 220), color)
    text(d, 1231, 179, NAMES[name], 54, color)
    text(d, 1230, 264, state, 33, DIM, "mono")
    text(d, 1230, 369, readout, 116, PAPER, width=598)
    text(d, 1230, 473, line, 56, GOLD if "BRAKE" in line else color, width=611)
    d.line((1230, 527, 1846, 527), RULE, 2)
    if goal:
        text(d, 1230, 620, "FUJI   /   RACE COMPLETE", 35, color, "mono")
        text(d, 1230, 726, "GRID START", 36, DIM, "mono")
        text(d, 1842, 726, "P3", 64, PAPER, "din", "rm")
        text(d, 1230, 865, "SCORE", 42, PAPER)
        text(d, 1842, 865, f"{score:,}", 101, GOLD, "din", "rm")
    elif results:
        text(d, 1230, 594, "QUALIFYING RESULTS", 32, DIM, "mono")
        for j, (key, t, p) in enumerate(
            [("firstgrid", "67.47", 7), ("fastest", "61.33", 4), ("refined", "60.33", 3)]
        ):
            if PLACE[key] < PLACE[name]:
                break
            y = 692 + 92 * j
            text(d, 1230, y, f"P{p}", 64, COLOR[key])
            text(d, 1350, y, t + " S", 61, PAPER)
            if name == key:
                text(d, 1838, y, "THIS RUN", 30, color, "mono", "rm")
    elif f < 0:
        text(d, 1230, 664, "SOUND ON", 80, GOLD)
        text(d, 1230, 780, "ORIGINAL CABINET AUDIO", 34, PAPER, "mono")
    else:
        text(d, 1230, 584, "SPEED   /   LAST 10 SECONDS", 29, DIM, "mono")
        for v in [0, 100, 200, 300]:
            y = 813 - v * 0.6
            d.line((1232, y, 1842, y), RULE, 2)
        trail = [(1842 - (i - k) * 6, 813 - rows[k][2] * 0.6) for k in range(max(0, i - 100), i + 1)]
        if len(trail) > 1:
            d.line(trail, color, 5)
        x, y = trail[-1]
        d.ellipse((x - 7, y - 7, x + 7, y + 7), PAPER)
        text(d, 1230, 906, "SCORE", 33, DIM, "mono")
        text(d, 1842, 909, f"{score:,}", 76, GOLD, "din", "rm")
    return out


def program(short):
    def frames(shots, cues):
        cue = 0
        for shot in shots:
            t, length, name, start, title, _, _ = shot
            if name == "gemma":
                yield from render.frames([shot], cues, False)
                continue
            proof, images, _ = render.load(name)
            last = None
            for j in range(length):
                index = start + int(j * FPS / render.RATE)
                f = index - (278 if name == "fastest" else 0)
                if f // 6 != last:
                    plate = panel(name, proof, f, short, title)
                    last = f // 6
                now = (t + j) / render.RATE
                while cue + 1 < len(cues) and cues[cue][1] <= now:
                    cue += 1
                im = plate.copy()
                w = 1080 if short else 1120
                im.paste(
                    Image.fromarray(images[index]).resize((w, 3 * w // 4), Image.Resampling.NEAREST),
                    (0, 326) if short else (40, 131),
                )
                if cues[cue][0] - 0.08 <= now < cues[cue][1] + 0.12:
                    caption(im, cues[cue][2], short)
                yield im

    return frames
