"""Give all five models the same saved situations, with and without the literal /no_think suffix.

These are independent responses to text, never added to any game run.
"""

import json
import sys
from pathlib import Path

from race import ask

FIELD = {
    "llama": "llama3.2:3b",
    "granite": "granite3.3:2b",
    "tap": "qwen3:4b",
    "gemma": "gemma3:4b",
    "smol": "smollm2:1.7b",
}


def probe(path):
    source = list(map(json.loads, Path("tapes/tap.jsonl").read_text().splitlines()))
    with path.open("x") as out:
        for name, model in FIELD.items():
            for n in (1, 19, 22):
                facts = source[n]["facts"]
                for clean in (False, True):
                    try:
                        result = {"move": ask(model, facts, 30, 4, True, clean=clean)}
                    except (ValueError, KeyError) as exc:
                        result = {"error": str(exc)}
                    row = {"driver": name, "model": model, "n": n, "clean": clean, "facts": facts, **result}
                    print(json.dumps(row), file=out, flush=True)
                    print(name, n, clean, result, flush=True)


if __name__ == "__main__":
    probe(Path(sys.argv[1]))
