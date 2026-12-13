"""Beam search over successive sections of a deterministic Fuji qualifying run."""

import json
import random
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

from cabinet import Cabinet
from racer import Driver


def evaluate(plan):
    c = Cabinet()
    c.start()
    d = Driver(plan[0][1])
    at = 0
    crashes = 0
    prev = 0
    try:
        for stop, p in plan:
            d.p = p
            while at < stop:
                for mask in d.act(c):
                    c.run(1, mask)
                at += 6
                hud = c.hud()
                if hud["speed"] == 0 and prev > 0:
                    crashes += 1
                prev = hud["speed"]
        return [hud["score"] + hud["speed"] * 0.8 - crashes * 120, hud, crashes]
    finally:
        c.close()


def test(p):
    return json.loads(subprocess.check_output([sys.executable, __file__, json.dumps(p)])), p


def fit():
    rng = random.Random(201)
    with open("build/lane.jsonl") as f:
        initial = max(t for line in f for t in json.loads(line))[1]
    best = [[[1110, initial]]]
    with open("build/sections.jsonl", "x") as log, ThreadPoolExecutor(5) as pool:
        for stop in [1584, 2010, 2430, 2850, 3210, 3570]:
            plans = [b + [[stop, initial]] for b in best]
            for _ in range(59):
                parent = rng.choice(best)
                p = initial.copy()
                p[1] = rng.uniform(0.08, 0.23)
                p[2] = rng.uniform(-0.5, 1.55)
                p[3] = rng.uniform(-0.35, 1.0)
                p[4] = rng.uniform(0.7, 3.3)
                p[6] = rng.randrange(206 if stop == 1584 else 260, 320)
                p[7] = rng.randrange(154, 232)
                p[9] = rng.randrange(-65, 65)
                p[10] = rng.uniform(0.15, 1.9)
                plans.append(parent + [[stop, p]])
            results = sorted(pool.map(test, plans), key=lambda x: x[0][0], reverse=True)
            print(json.dumps(results), file=log, flush=True)
            print(stop, [r[0] for r in results[:2]], flush=True)
            best = [r[1] for r in results[:4]]


if __name__ == "__main__":
    if len(sys.argv) > 1:
        print(json.dumps(evaluate(json.loads(sys.argv[1]))))
    else:
        fit()
