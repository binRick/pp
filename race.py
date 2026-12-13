"""Record a text driver in lockstep or verify its decisions against a fresh boot."""

import argparse
import hashlib
import json
import time
import urllib.request
from pathlib import Path

import numpy as np

from cabinet import CORE, ROM, Cabinet

CHOICES = {
    "steer": ["left", "straight", "right"],
    "pedal": ["gas", "coast", "brake"],
    "gear": ["low", "high"],
}
SCHEMA = {
    "type": "object",
    "properties": {
        **{k: {"type": "string", "enum": v} for k, v in CHOICES.items()},
        "why": {"type": "string", "maxLength": 55},
    },
    "required": [*CHOICES, "why"],
    "additionalProperties": False,
}
PROMPT = """You drive Pole Position at Fuji. Qualify fast. Pick controls and give a 3-6 word reason.
The car is fixed at x=0. Road center is given in pixels relative to you.
Negative = road to your LEFT, positive = RIGHT. Aim toward the road.
Near is your current lane, far shows the coming bend. Around zero (within 8) is centered.
Gas to build speed. Low gear below 170 km/h, high above. Slow for sharp bends.
The game pauses each turn. Reply only with the requested JSON. /no_think"""


def road(screen):
    """Estimate center from visible asphalt. Extrapolate a clipped edge using the straight width."""
    rgb = np.asarray(screen)
    asphalt = np.all(rgb == [82, 80, 82], axis=2)

    def center(row):
        readings = []
        for y in range(row - 4, row + 5):
            xs = np.flatnonzero(asphalt[y])
            if len(xs) < 6:
                continue
            half = (y - 108) * 1.7
            a, b = int(xs[0]), int(xs[-1])
            x = b - half if a == 0 else a + half if b == 255 else (a + b) / 2
            readings.append(x - 131)
        return round(float(np.median(readings))) if readings else None

    return {"near": center(163), "far": center(122)}


def direction(x):
    if x is None:
        return "unknown"
    if abs(x) <= 8:
        return "centered"
    return f"{abs(x)} pixels " + ("LEFT" if x < 0 else "RIGHT")


def advice(facts):
    speed = facts["speed"]
    gear = "low" if speed < 130 else "high" if speed >= 170 else facts["gear"]
    bend = any(facts[k] is None or abs(facts[k]) > threshold for k, threshold in (("near", 45), ("far", 25)))
    return ("brake" if speed >= 210 and bend else "gas"), gear


def ask(model, facts, step, pulse, words, coach=False, clean=False):
    content = f"{PROMPT}\nNext {step} frames, steering pulse {pulse} frames.\n{json.dumps(facts)}"
    if words:
        content = f"""Drive Pole Position. Qualify as fast as possible. You have the wheel.
Accelerate in low gear until 170 km/h, then use high. Brake for dangerous turns.
Choose a steering tap toward the road center. When centered, go straight unless a bend is coming.
Give a brief reason in 3 words. /no_think
Speed {facts["speed"]} km/h in {facts["gear"]} gear. Score {facts["score"]}. Clock {facts["time"]}.
Road ahead: {direction(facts["far"])}. Road center now: {direction(facts["near"])}.
Steering lasts {pulse} frames. Pedal lasts {step} frames. JSON only."""
    if coach:
        pedal, target = advice(facts)
        content += f"\nPit radio: Set pedal to {pedal} and gear to {target} now. Follow these two orders exactly. You decide steering. /no_think"
    if clean:
        content = content.replace(" /no_think", "")
    body = {
        "model": model,
        "messages": [{"role": "user", "content": content}],
        "think": False,
        "stream": False,
        "format": SCHEMA,
        "options": {"temperature": 0, "num_predict": 90},
    }
    req = urllib.request.Request(
        "http://localhost:11434/api/chat", json.dumps(body).encode(), {"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req, timeout=120) as response:
        result = json.load(response)
    reply = json.loads(result["message"]["content"])
    if not all(reply[k] in v for k, v in CHOICES.items()) or not reply["why"].strip():
        raise ValueError(reply)
    return reply


def inputs(move, gear, step, pulse):
    turn = {"left": 64, "straight": 0, "right": 128}[move["steer"]]
    pedal = {"gas": 2048, "coast": 0, "brake": 1024}[move["pedal"]]
    # Bit zero toggles the gear on a rising edge. Release it after one frame.
    return [pedal | (turn if i < pulse else 0) | int(i == 0 and gear != move["gear"]) for i in range(step)]


def checksum(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def race(path, model, step, pulse, limit, replay, capture, words, coach=False, assist=None):
    if coach and (assist or not words or model == "control"):
        raise ValueError("Use --coach with a model and --words")
    if assist and not replay:
        original = Path("tapes/tap.jsonl")
        base, *steering = map(json.loads, original.read_text().splitlines())
        model, step, pulse = "tap+" + assist, base["step"], base["pulse"]
        first_upshift = next(i for i, row in enumerate(steering) if row["move"]["gear"] == "high")
        limit = min(limit, len(steering))
    if replay:
        header, *source = map(json.loads, path.read_text().splitlines())
        if not source:
            raise ValueError("Empty tape")
        limit = len(source)
        coach = header.get("coach", False)
        words = header.get("words", False)
        model, step, pulse = (header[k] for k in ("model", "step", "pulse"))
    identity = {"model": model, "step": step, "pulse": pulse, "rom": checksum(ROM), "core": checksum(CORE)}
    if words:
        identity["words"] = True
    if coach:
        identity["coach"] = True
    if replay and identity != header:
        raise ValueError("Wrong ROM or core")
    if not 1 <= pulse <= step or step < 2:
        raise ValueError("Require 1 <= pulse <= step and step >= 2")
    if limit < 1 or (not replay and (path.exists() or path.with_suffix(".result.json").exists())):
        raise ValueError("Use a positive limit and a fresh output path")
    c = Cabinet()
    c.start()
    frames = []
    gear = "low"
    if not replay:
        path.parent.mkdir(parents=True, exist_ok=True)
        out = path.open("x")
        print(json.dumps(identity), file=out, flush=True)
    try:
        for i in range(limit):
            saved = source[i] if replay else None
            facts = dict(**c.hud(), **road(c.screen()), gear=gear)
            start = time.monotonic()
            if replay:
                move = saved["move"]
            elif assist:
                pedal, target = advice(facts)
                move = dict(steering[i]["move"], why="Fixed steering, scripted " + assist)
                if assist in ("brake", "both"):
                    move["pedal"] = pedal
                if assist == "delay" and gear == "low":
                    move["gear"] = target
                if assist in ("gear", "both") or (assist == "recover" and i > first_upshift):
                    move["gear"] = target
            elif model == "control":
                move = {
                    "steer": "straight",
                    "pedal": "gas",
                    "gear": "high" if facts["speed"] >= 170 else "low",
                    "why": "Full throttle, no steering",
                }
            else:
                move = ask(model, facts, step, pulse, words, coach)
            ms = round((time.monotonic() - start) * 1000)
            masks = inputs(move, gear, step, pulse)
            gear = move["gear"]
            digest = hashlib.sha256()
            audio_start = len(c.audio)
            for mask in masks:
                c.run(1, mask)
                digest.update(c.pixels)
                if capture:
                    frames.append(np.asarray(c.screen()))
            digest.update(c.audio[audio_start:])
            row = {
                "n": i + 1,
                "facts": facts,
                "move": move,
                "masks": masks,
                "after": c.hud(),
                "sha256": digest.hexdigest(),
            }
            if replay:
                if row != {k: v for k, v in saved.items() if k != "ms"}:
                    raise ValueError(f"Replay mismatch at {i + 1}: {row} vs {saved}")
            else:
                print(json.dumps(dict(**row, ms=ms)), file=out, flush=True)
                print(i + 1, facts, move, ms, flush=True)
                if row["after"]["time"] == 0:
                    break
        # The results screen can award additional points after the clock shows zero.
        if c.hud()["time"] == 0:
            result = hashlib.sha256()
            start_audio = len(c.audio)
            for _ in range(120):
                c.run(1)
                result.update(c.pixels)
                if capture:
                    frames.append(np.asarray(c.screen()))
            result.update(c.audio[start_audio:])
            final = {"score": c.hud()["score"], "frames": 120, "sha256": result.hexdigest()}
            proof = path.with_suffix(".result.json")
            if replay:
                if json.loads(proof.read_text()) != final:
                    raise ValueError("Result screen mismatch")
            elif not replay:
                proof.write_text(json.dumps(final) + "\n")
            print("Results", json.dumps(final))
        if replay:
            print(path, "verified", limit * step, "input frames")
        if capture:
            np.savez_compressed(
                capture, images=np.stack(frames), audio=np.frombuffer(c.audio, dtype="<i2").reshape(-1, 2)
            )
    finally:
        if not replay:
            out.close()
        c.close()


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("path", type=Path)
    p.add_argument("--model", default="qwen3:4b")
    p.add_argument("--step", type=int, default=30)
    p.add_argument("--pulse", type=int, default=30)
    p.add_argument("--limit", type=int, default=160)
    p.add_argument("--replay", action="store_true")
    p.add_argument("--words", action="store_true")
    variants = p.add_mutually_exclusive_group()
    variants.add_argument("--coach", action="store_true")
    variants.add_argument("--assist", choices=["gear", "brake", "both", "delay", "recover"])
    p.add_argument("--capture", type=Path)
    race(**vars(p.parse_args()))
