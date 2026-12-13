"""Save a winning controller and verify controls, video, results and PCM on fresh boots."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

from cabinet import CORE, ROM, Cabinet
from pole import finish_time, grid_position, result
from race import checksum
from racer import Driver


def finalists():
    def generations(name):
        with Path("build", name + ".jsonl").open() as f:
            return [json.loads(line) for line in f]

    first = generations("training")
    lane = generations("lane")
    section = generations("sections")
    finish = generations("pole")
    output = Path("tapes/racer")
    output.mkdir(exist_ok=True)
    logs = {"training": first, "lane": lane, "sections": section, "pole": finish}
    if Path("build/refine.jsonl").exists():
        logs["refine"] = generations("refine")
    for name, data in logs.items():
        metrics = [[row[0] for row in g] for g in data]
        (output / (name + ".json")).write_text(json.dumps(metrics) + "\n")
    plans = {
        "rookie": [[4200, next(row[1] for row in first[0] if row[1][0] == 6)]],
        "points": [[4200, max(t for gen in lane for t in gen)[1]]],
        "firstgrid": section[3][0][1],
        "fastest": min(row for gen in finish for row in gen)[1],
    }
    if "refine" in logs:
        plans["refined"] = min(row for gen in logs["refine"] for row in gen)[1]
    for name, p in plans.items():
        (output / (name + ".plan")).write_text(json.dumps(p) + "\n")


def record(name, verify, capture=True):
    prefix = Path("tapes/racer", name)
    policy = json.loads(prefix.with_suffix(".plan").read_text())
    c = Cabinet()
    try:
        d = Driver(policy[0][1])
        c.start(keep_audio=True)
        start = 741 * 792 * 4
        intro = bytes(c.audio[start:])
        c.audio.clear()
        frames = []
        inputs = []
        lap = None
        position = None
        finish = None
        phase = 0
        digest = hashlib.sha256(intro)
        # Extending the last policy into the race shows the first launch.
        length = max(4200, policy[-1][0])
        for at in range(0, length, 6):
            if phase + 1 < len(policy) and at >= policy[phase][0]:
                phase += 1
                d.p = policy[phase][1]
            if d.p[0] != 6:
                raise ValueError("Expected six frames per decision")
            t = result(c)
            if t and lap is None:
                lap = [at, t]
            if lap and at == lap[0] + 90:
                position = grid_position(c)
                if position is None:
                    raise ValueError("Missing grid position")
            hud = c.hud()
            if at >= 10000 and hud["time"] and not hud["speed"] and finish is None:
                finish = finish_time(c)
            actions = d.act(c)
            inputs.append([at, hud["time"], hud["speed"], hud["score"], actions, phase])
            for mask in actions:
                c.run(1, mask)
                digest.update(c.pixels)
                if verify and capture:
                    frames.append(np.asarray(c.screen()))
        digest.update(c.audio)
        summary = {
            "rom": checksum(ROM),
            "core": checksum(CORE),
            "lap": lap,
            "grid": position,
            "sha256": digest.hexdigest(),
            "steps": inputs,
        }
        if finish is not None:
            summary["race_centiseconds"] = finish
        proof = prefix.with_suffix(".proof")
        if verify and json.loads(proof.read_text()) != summary:
            raise ValueError("Replay mismatch")
        if verify and capture:
            np.savez_compressed(
                "build/" + name + ".npz",
                images=np.stack(frames),
                audio=np.frombuffer(c.audio, dtype="<i2").reshape(-1, 2),
                intro=np.frombuffer(intro, dtype="<i2").reshape(-1, 2),
            )
        elif not verify:
            with proof.open("x") as f:
                print(json.dumps(summary), file=f)
        print(name, "verified" if verify else "recorded", lap, digest.hexdigest()[:12], flush=True)
    finally:
        c.close()


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--select", action="store_true")
    mode = p.add_mutually_exclusive_group()
    mode.add_argument(
        "--verify", action="store_true", help="Compare the full proof and export an NPZ for editing"
    )
    mode.add_argument("--audit", action="store_true", help="Compare the full proof without exporting frames")
    p.add_argument("name", nargs="?")
    args = p.parse_args()
    if args.select:
        finalists()
    if args.name:
        record(args.name, args.verify or args.audit, capture=not args.audit)
