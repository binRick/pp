"""Synchronized two-car replays and timing boards for the narrated follow-ups."""

import json
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw

import field
import pit
import render
from cabinet import FPS
from graphics import (
    COL,
    CYAN,
    DIM,
    GOLD,
    INK,
    LABEL,
    PANEL,
    PAPER,
    RED,
    RULE,
    caption,
    flag,
    text,
)
from stats import FIELD, summary

VIOLET = "#c79dff"
GREEN = "#8dfcbf"
ORANGE = "#ff9950"
LABEL.update(
    granite="GRANITE 3.3  2B",
    llama="LLAMA 3.2  3B",
    smol="SMOLLM2  1.7B",
    gemma="GEMMA 3  4B",
    tap="QWEN3  4B",
    coach="QWEN3  +  PIT RADIO",
    gear="AUTO SHIFT",
    brake="BRAKE ONLY",
    both="BRAKE + SHIFT",
    delay="LATE SHIFT",
    recover="EARLY + RECOVERY",
    control="NO STEERING",
)
COL.update(
    granite="#9ab7ee",
    llama=ORANGE,
    smol=VIOLET,
    gemma=GREEN,
    coach=GREEN,
    gear=GREEN,
    brake=RED,
    both=VIOLET,
    delay=GOLD,
    recover=ORANGE,
)
GRID = FIELD
LOCKED = ["tap", "brake", "delay", "recover", "gear", "both"]
PAIRS = {**pit.PAIRS, **field.PAIRS}
BOARDS = {
    "FINAL STANDINGS": GRID,
    "THE GEAR TEST": LOCKED[:-1],
    "FIXED STEERING": LOCKED,
    "RADIO RESULTS": ["tap", "gear", "both", "coach"],
}


@lru_cache(None)
def stats(name):
    result = summary(name)
    return result["score"], result["shifts"], result["brake"]


def banner(title, detail):
    image = Image.new("RGB", (1920, 1080), INK)
    d = ImageDraw.Draw(image)
    for x in range(0, 1920, 48):
        d.line((x, 0, x - 90, 120), "#112337", 2)
    flag(d, 54, 35, 13)
    text(d, 155, 70, title, 71, PAPER, width=948)
    text(d, 1870, 65, detail, 32, CYAN, "mono", "rm", 745)
    return image


def duel(title, names, n):
    plate = banner(title, f"FUJI   /   SYNC   /   {((n - 1) * 30 / FPS):05.2f} S")
    d = ImageDraw.Draw(plate)
    for x, name in zip([42, 982], names):
        rows = render.load(name)[0]
        current = rows[n]
        color = COL[name]
        text(d, x, 151, LABEL[name], 55, color, width=525)
        final = "final" in current
        value = current["final"] if final else current["facts"]["score"]
        text(d, x + 896, 150, f"{value:,} PTS", 47, PAPER, "mono", "rm")
        d.rectangle((x - 4, 190, x + 899, 869), color)
        if final:
            text(d, x, 930, "FINAL SCORE", 50, color)
            text(d, x + 896, 930, f"{value:,}", 73, PAPER, "din", "rm")
            continue
        move = current["move"]
        km = current["facts"]["speed"]
        text(d, x, 926, str(km), 72, PAPER)
        text(d, x + 111, 930, "KM/H", 30, DIM, "mono")
        text(
            d,
            x + 896,
            926,
            "  /  ".join(move[k].upper() for k in ("steer", "pedal", "gear")),
            48,
            color,
            "din",
            "rm",
            425,
        )
        # Last twenty speed samples, newest at the right edge of each strip.
        points = [
            (x + 430 - 10 * (n - i), 958 - rows[i]["facts"]["speed"] // 5)
            for i in range(max(1, n - 19), n + 1)
        ]
        d.line((x + 240, 960, x + 430, 960), RULE, 3)
        if len(points) > 1:
            d.line(points, color, 4)
        a, b = points[-1]
        d.ellipse((a - 6, b - 6, a + 6, b + 6), fill=PAPER)
    return plate


def board(title, names, focus):
    plate = banner(title, "FUJI   /   POSTED SCORES")
    d = ImageDraw.Draw(plate)
    d.rectangle((36, 136, 1003, 863), COL[focus])
    text(d, 40, 930, LABEL[focus], 59, COL[focus])
    text(d, 1000, 926, "REPLAY", 33, DIM, "mono", "rm")
    d.rectangle((1036, 136, 1880, 958), PANEL)
    for label, x in [("DRIVER", 1080), ("SHIFT", 1545), ("BRAKE", 1685), ("PTS", 1840)]:
        text(d, x, 192, label, 29, DIM, "mono", "lm" if x == 1080 else "rm")
    for i, name in enumerate(sorted(names, key=lambda key: stats(key)[0], reverse=True)):
        score, shifts, brakes = stats(name)
        y = 262 + i * 108
        color = COL[name]
        text(d, 1080, y, LABEL[name], 45, color, width=350)
        for x, v in ((1545, shifts), (1685, brakes), (1840, score)):
            text(d, x, y, f"{v:,}", 48, PAPER, "din", "rm")
        d.rectangle((1081, y + 35, 1839, y + 45), RULE)
        if score:
            d.rectangle(
                (1081, y + 35, 1081 + int(758 * score / max(stats(k)[0] for k in names)), y + 45), color
            )
    text(d, 1080, 911, "SHIFTS  /  BRAKE COMMANDS  /  POINTS", 28, DIM, "mono")
    return plate


PROBES = {"ONE CORNER, FIVE ANSWERS": 19, "ON THE GRID": 1, "AFTER THE CRASH": 22, "CHANGE ONE PHRASE": 0}


def diagnostic(title):
    data = [json.loads(line) for line in Path("tapes/probes.jsonl").read_text().splitlines()]
    responses = {(row["driver"], row["n"], row["clean"]): row["move"] for row in data}
    n = PROBES[title]
    plate = banner(title, "PROMPT TEST   /   NO GAME INPUT")
    d = ImageDraw.Draw(plate)
    d.rectangle((36, 136, 1003, 863), CYAN)
    text(d, 40, 930, "QWEN3   /   FREEZE FRAME" if n else "QWEN3   /   ORIGINAL REPLAY", 52, CYAN)
    text(d, 1000, 926, "REFERENCE", 32, DIM, "mono", "rm")
    d.rectangle((1036, 136, 1880, 958), PANEL)
    label = {
        19: "TURN   /   301 KM/H",
        1: "START   /   0 KM/H",
        22: "STOP   /   0 KM/H",
        0: "CONTROLS AFTER REMOVING   /no_think",
    }[n]
    text(d, 1082, 193, label, 33, GOLD, "mono", width=758)
    columns = ["DRIVER", "STEER", "PEDAL", "GEAR"] if n else ["DRIVER", "START", "TURN", "STOP"]
    for i, word in enumerate(columns):
        text(d, [1082, 1400, 1580, 1750][i], 281, word, 28, DIM, "mono")
    for i, driver in enumerate(GRID[:-1]):
        y = 355 + i * 106
        d.line((1080, y - 43, 1840, y - 43), RULE, 2)
        text(d, 1082, y, LABEL[driver], 43, COL[driver], width=290)
        for x, k, sample in zip([1400, 1580, 1750], ["steer", "pedal", "gear"], [1, 19, 22]):
            if n:
                val = responses[driver, n, False][k].upper()
            else:
                changed = any(
                    responses[driver, sample, False][key] != responses[driver, sample, True][key]
                    for key in ("steer", "pedal", "gear")
                )
                val = "DIFF" if changed else "SAME"
            text(d, x, y, val, 41, RED if val in ("BRAKE", "DIFF") else PAPER)
    text(
        d,
        1082,
        899,
        "SAVED QWEN INPUT   /   #" + str(n).zfill(3) if n else "4 OF 15 CONTROL SETS CHANGED",
        31,
        DIM,
        "mono",
    )
    return plate


def direct(shots, cues):
    cue = 0
    for shot in shots:
        t, length, name, start, title, _, held = shot
        if title in PROBES:
            base = diagnostic(title)
            views = [(name, 40, 140, 960)]
        elif title in BOARDS:
            base = board(title, BOARDS[title], name)
            views = [(name, 40, 140, 960)]
        elif title in PAIRS:
            views = [(PAIRS[title], 42, 194, 896), (name, 982, 194, 896)]
        else:
            yield from render.frames([shot], cues, False)
            continue
        last = None
        for j in range(length):
            f = start + int(j * FPS / render.RATE)
            if held:
                f = max(0, (held - 1) * 30 - 1)
            n = f // 30 + 1
            if title in PAIRS and n != last:
                base = duel(title, [v[0] for v in views], n)
                last = n
            im = base.copy()
            for driver, x, y, w in views:
                screen = render.load(driver)[1][f]
                im.paste(Image.fromarray(screen).resize((w, w * 3 // 4), Image.Resampling.NEAREST), (x, y))
            if held:
                # Guide the eye through the five replies on a still.
                d = ImageDraw.Draw(im)
                if j < render.RATE * 2:
                    y = 355 + min(4, j // 12) * 106
                    d.rectangle((1052, y - 21, 1062, y + 21), GOLD)
            now = (t + j) / render.RATE
            while cue + 1 < len(cues) and cues[cue][1] <= now:
                cue += 1
            if cues[cue][0] - 0.08 <= now < cues[cue][1] + 0.12:
                caption(im, cues[cue][2], False)
            yield im
