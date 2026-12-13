"""Learn a vision controller by ranking whole qualifying attempts in the emulator."""

import argparse
import json
import random
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

from cabinet import Cabinet


def sense(c):
    # RGB565 asphalt. Estimate the center from visible edges on each scan line.
    a = np.frombuffer(c.pixels, dtype="<u2").reshape(224, -1)[:, :256]
    obs = []
    for y in [163, 143, 131, 122]:
        xs = np.flatnonzero(a[y] == 0x528A)
        if len(xs) < 6:
            obs.append(obs[-1] if obs else 0.0)
            continue
        left, right = int(xs[0]), int(xs[-1])
        half = (y - 108) * 1.7
        obs.append(
            (right - half if left == 0 else left + half if right == 255 else 0.5 * (left + right)) - 131.0
        )
    return obs


class Driver:
    def __init__(self, p):
        self.p = p
        self.prev = 0.0
        self.high = False

    def act(self, c):
        step, gain, lead, far, damp, dead, top, minimum, shift = self.p[:9]
        bias, slow = self.p[9:11] or [0, 1.4]
        hud = c.hud()
        speed = hud["speed"]
        x, m, u, _ = sense(c)
        slope = m - x
        y = bias + x + lead * slope + far * (u - m) + damp * (x - self.prev)
        self.prev = x
        steer = 0 if abs(y) < dead else (128 if y > 0 else 64)
        pulse = min(step, max(1, round(abs(y) * gain)))
        target = top - min(top - minimum, abs(slope) * slow)
        gas = 2048 if speed < target else (1024 if speed > target + 20 else 0)
        high = speed >= shift or (self.high and speed >= 130)
        change = int(self.high != high)
        self.high = high
        return [gas | (steer if i < pulse else 0) | (change if i == 0 else 0) for i in range(step)]


def run(p):
    d = Driver(p)
    c = Cabinet()
    c.start()
    peak = 0
    try:
        for i in range(0, 3570, p[0]):
            a = d.act(c)
            for mask in a[: 3570 - i]:
                c.run(1, mask)
            hud = c.hud()
            peak = max(peak, hud["score"])
            if hud["time"] == 0:
                break
        return [peak, hud["time"], hud["speed"]]
    finally:
        c.close()


def trial(p):
    out = subprocess.check_output([sys.executable, __file__, "--play", json.dumps(p)], text=True)
    return json.loads(out), p


def train(path, seed, generations, size, lane):
    rng = random.Random(seed)

    def rand():
        if lane:
            return [
                rng.choice([4, 6, 8, 10]),
                rng.uniform(0.06, 0.19),
                rng.uniform(-0.4, 1.2),
                rng.uniform(-0.3, 0.8),
                rng.uniform(0.4, 5),
                rng.uniform(2, 12),
                rng.randrange(295, 317),
                rng.randrange(183, 255),
                rng.randrange(146, 182),
                rng.uniform(-66, 66),
                rng.uniform(0.45, 2),
            ]
        return [
            rng.choice([4, 6, 8, 10]),
            rng.uniform(0.03, 0.27),
            rng.uniform(-0.3, 2),
            rng.uniform(-0.25, 1.4),
            rng.uniform(0.1, 5),
            rng.uniform(1, 16),
            rng.randrange(240, 311),
            rng.randrange(140, 235),
            rng.randrange(153, 189),
        ]

    population = [rand() for _ in range(size)]
    best = []
    with path.open("x") as log, ThreadPoolExecutor(5) as pool:
        for gen in range(generations):
            results = list(pool.map(trial, population))
            print(json.dumps(results), file=log, flush=True)
            best = sorted(best + results, reverse=True)[: max(4, size // 4)]
            print(gen, max(results)[0], best[0], flush=True)
            population = []
            for _ in range(size):
                parent = rng.choice(best)[1]
                donor = rng.choice(best)[1]
                candidate = [
                    rng.choice([a, a, b]) if rng.random() > 0.20 else r
                    for a, b, r in zip(parent, donor, rand())
                ]
                if candidate == parent or rng.random() < 0.12:
                    candidate = rand()
                population.append(candidate)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--play")
    ap.add_argument("--log", type=Path, default=Path("build/training.jsonl"))
    ap.add_argument("--seed", type=int, default=1213)
    ap.add_argument("--generations", type=int, default=10)
    ap.add_argument("--size", type=int, default=20)
    ap.add_argument("--lane", action="store_true")
    args = ap.parse_args()
    if args.play:
        print(json.dumps(run(json.loads(args.play))))
    else:
        train(args.log, args.seed, args.generations, args.size, args.lane)
