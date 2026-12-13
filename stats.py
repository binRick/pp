"""Compare posted results with the recorded actions and decision-time telemetry."""

import json
from collections import Counter
from pathlib import Path
from statistics import mean

ORIGINAL = ("control", "hold", "tap")
FIELD = ("tap", "granite", "llama", "smol", "gemma", "control")
PIT = ("tap", "brake", "delay", "recover", "gear", "both", "coach")


def summary(name):
    path = Path("tapes") / (name + ".jsonl")
    header, *rows = map(json.loads, path.read_text().splitlines())
    score = json.loads(path.with_suffix(".result.json").read_text())["score"]
    steering = Counter(row["move"]["steer"] for row in rows)
    pedal = Counter(row["move"]["pedal"] for row in rows)
    shifts = sum(r["facts"]["gear"] != r["move"]["gear"] for r in rows)
    speeds = [r["facts"]["speed"] for r in rows]
    stops = sum(r["facts"]["speed"] > 0 and r["after"]["speed"] == 0 for r in rows)
    # A tap toward the nearby center isn't necessarily good driving on a bend.
    offsets = [r for r in rows if abs(r["facts"]["near"] or 0) > 8]
    toward = sum(r["move"]["steer"] == ("left" if r["facts"]["near"] < 0 else "right") for r in offsets)
    return {
        "run": name,
        "model": header["model"],
        "score": score,
        "at_zero": rows[-1]["after"]["score"],
        "shifts": shifts,
        "brake": pedal["brake"],
        "gas": pedal["gas"],
        "coast": pedal["coast"],
        "left": steering["left"],
        "straight": steering["straight"],
        "right": steering["right"],
        "toward": f"{toward}/{len(offsets)}" if offsets else "-",
        "mean": round(mean(speeds), 1),
        "peak": max(speeds),
        "stops": stops,
    }


def table(title, names):
    print(title)
    rows = sorted([summary(n) for n in names], key=lambda r: r["score"], reverse=True)
    keys = list(rows[0])
    widths = [max(len(str(r[k])) for r in rows + [dict(zip(keys, keys, strict=True))]) for k in keys]
    for row in [keys, *[r.values() for r in rows]]:
        print("  ".join(str(v).ljust(w) for v, w in zip(row, widths, strict=True)))
    print()


if __name__ == "__main__":
    table("Original", ORIGINAL)
    table("Five drivers and the control", FIELD)
    table("Steering replays and pit radio", PIT)
