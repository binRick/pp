"""Summarize the recorded choices. Compare the control cutoff with the posted result."""

import json
from collections import Counter
from pathlib import Path
from statistics import median


def summary(path):
    _header, *rows = map(json.loads, path.read_text().splitlines())
    print(path.stem, len(rows), "decisions", rows[-1]["after"])
    print("Posted score", json.loads(path.with_suffix(".result.json").read_text())["score"])
    for key in ("steer", "pedal", "gear"):
        print(key, dict(Counter(row["move"][key] for row in rows)))
    print(
        "Peak decision speed",
        max(r["facts"]["speed"] for r in rows),
        "median response (ms)",
        median(r["ms"] for r in rows),
    )


if __name__ == "__main__":
    for name in ("control", "hold", "tap"):
        summary(Path("tapes") / (name + ".jsonl"))
