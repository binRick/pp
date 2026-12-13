"""Mutate segment boundaries, shift points, steering and speed of the qualifying policy."""

import json
import random
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from pole import trial


def refine():
    rng = random.Random(6133)
    start = json.loads(Path("tapes/racer/fastest.plan").read_text())
    bank = [(6133, start)]
    tried = set()
    with ThreadPoolExecutor(5) as pool, open("build/refine.jsonl", "x") as out:
        for n in range(30):
            pop = []
            while len(pop) < 25:
                _, base = rng.choice(bank)
                plan = [[end, list(weights)] for end, weights in base]
                ix = rng.choice([0, 0, 1, 1, 1, 2, 3, 4])
                p = plan[ix][1]
                for _ in range(rng.randint(1, 3)):
                    j = rng.choice([1, 2, 3, 4, 5, 6, 6, 7, 8, 9, 10, 10, 11])
                    if j == 11:
                        if ix < 4:
                            plan[ix][0] = max(
                                (plan[ix - 1][0] if ix else 0) + 48,
                                min(plan[ix + 1][0] - 48, plan[ix][0] + rng.randrange(-20, 21) * 6),
                            )
                    elif j in [6, 7]:
                        p[j] = max(155, min(330, p[j] + rng.randint(-9, 65)))
                    elif j == 8:
                        p[j] = rng.randint(90, 176)
                    elif j == 9:
                        p[j] += rng.randint(-18, 18)
                    else:
                        p[j] *= rng.uniform(0.55, 1.45)
                sig = json.dumps(plan)
                if sig not in tried and plan != base:
                    pop.append(plan)
                    tried.add(sig)
            results = sorted(pool.map(trial, pop))
            print(json.dumps(results), file=out, flush=True)
            bank = sorted(bank + results)[:5]
            print(n, results[0][0], bank[0][0], flush=True)


if __name__ == "__main__":
    refine()
