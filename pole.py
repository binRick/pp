"""Optimize against the game's own LAP TIME result instead of points."""

import ctypes as C
import json
import random
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

from cabinet import Cabinet
from racer import Driver


def result(c):
    tiles = C.POINTER(C.c_uint16).in_dll(c.lib, "polepos_alpha16_memory")
    row = [tiles[22 * 32 + i] & 255 for i in range(32)]
    if row[9:12] != [21, 10, 25]:
        return None
    digits = [x for x in row if x < 10]
    if len(digits) == 4:
        return sum(x * 10 ** (3 - i) for i, x in enumerate(digits))


def grid_position(c):
    """Read the highlighted grid number from the cabinet’s results panel."""
    tiles = C.POINTER(C.c_uint16).in_dll(c.lib, "polepos_alpha16_memory")
    row = [tiles[24 * 32 + 11 + 2 * place] for place in range(1, 9)]
    if [x & 255 for x in row] != list(range(1, 9)):
        return None
    places = [x & 255 for x in row if x & 0x3800 == 0x3800]
    return places[0] if len(places) == 1 else None


def evaluate(plan):
    c = Cabinet()
    c.start()
    d = Driver(plan[0][1])
    at = 0
    try:
        for stop, p in plan:
            d.p = p
            while at < stop:
                for mask in d.act(c):
                    c.run(1, mask)
                at += 6
                if at >= 2100:
                    t = result(c)
                    if t:
                        return t
        return 9999
    finally:
        c.close()


def trial(plan):
    out = subprocess.check_output([sys.executable, __file__, json.dumps(plan)], text=True)
    return int(out), plan


def optimize():
    rng = random.Random(91)
    with open("build/sections.jsonl") as f:
        origin = json.loads(f.readlines()[2])[0][1]
    best, bank = [], []
    with ThreadPoolExecutor(5) as pool, open("build/pole.jsonl", "x") as out:
        for n in range(5):
            pop = []
            for i in range(24):
                base = origin if n == 0 else rng.choice(best)
                plan = [[k, list(p)] for k, p in base]
                if n == 0:
                    plan[-1][0] = rng.choice([2172, 2232, 2280, 2310, 2352])
                    p = plan[-1][1].copy()
                    p[9] = rng.randrange(-55, 60)
                    plan.append([3570, p])
                else:
                    ix = rng.choice([1, 2, 3, 4])
                    p = plan[ix][1]
                    for _ in range(rng.randint(1, 3)):
                        j = rng.choice([1, 2, 3, 6, 7, 9, 10])
                        if j in [6, 7]:
                            p[j] = min(320, p[j] + rng.randint(-12, 45))
                        elif j == 9:
                            p[j] += rng.randint(-14, 14)
                        else:
                            p[j] *= rng.uniform(0.65, 1.45)
                pop.append(plan)
            results = sorted(pool.map(trial, pop))
            print(json.dumps(results), file=out, flush=True)
            print(n, [s for s, p in results], flush=True)
            bank = sorted(results + (bank if n else []))[:5]
            best = [p for s, p in bank]


def finish_time(c):
    """Race time in hundredths as printed below the checkered goal."""
    tiles = C.POINTER(C.c_uint16).in_dll(c.lib, "polepos_alpha16_memory")
    digits = [tiles[24 * 32 + i] & 255 for i in range(32)]
    digits = [x for x in digits if x < 10]
    if len(digits) == 5:
        return int("".join(map(str, digits)))


if __name__ == "__main__":
    if len(sys.argv) > 1:
        print(evaluate(json.loads(sys.argv[1])))
    else:
        optimize()
