"""Train in actual race traffic from the verified third-place qualifying lap."""

import json
import random
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from cabinet import Cabinet
from racer import Driver


def qualifying():
    plan = json.loads(Path("tapes/racer/refined.plan").read_text())
    plan[-1][0] = 3240
    return plan


def evaluate(plan):
    # Score the portion being trained. The original search starts after
    # a shared launch crash. Full start-to-finish stops come from replay.
    start = plan[4][0]
    c = Cabinet()
    try:
        c.start()
        d = Driver(plan[0][1])
        at = 0
        stops = previous = laps = 0
        last_time = 75
        for stop, weights in plan:
            d.p = weights
            while at < stop:
                for mask in d.act(c):
                    c.run(1, mask)
                at += 6
                if at <= start:
                    continue
                hud = c.hud()
                if hud["time"] == 0:
                    return [0, hud, laps, stops]
                if hud["time"] > last_time + 5:
                    laps += 1
                last_time = hud["time"]
                if not hud["speed"] and previous:
                    stops += 1
                previous = hud["speed"]
        return [hud["score"] + previous * 1.2 - stops * 120 + 1500 * laps, hud, laps, stops]
    finally:
        c.close()


def trial(plan):
    return json.loads(subprocess.check_output([sys.executable, __file__, json.dumps(plan)])), plan


def fit(sprint=False, precision=False, launch=False, final=False, pass_cars=False):
    rng = random.Random(6033)
    base = qualifying()
    best = [base]
    log_name = "sprint" if sprint else "grandprix"
    stops = range(3600, 14200, 240) if sprint else range(3660, 14200, 420)
    if precision:
        # Reopen the strongest approaches to the bend that stopped the sprint.
        with open("build/sprint.jsonl") as f:
            best = [row[1] for row in json.loads(f.readlines()[3])[:4]]
        log_name = "precision"
        stops = [
            4440,
            4530,
            4620,
            4710,
            4800,
            4920,
            5040,
            5280,
            5520,
            5700,
            5880,
            6060,
            6300,
            6480,
            6660,
            6840,
            6960,
            7050,
            7140,
            7230,
            7320,
            7440,
            7560,
            7740,
            7920,
            8100,
            8220,
            *range(8460, 13500, 240),
        ]
    if launch:
        base[-1][0] = 2892
        straight = base[-1][1].copy()
        straight[5] = 1e5  # suppress steering until the car clears the grid
        best = [base + [[3270, straight]]]
        log_name = "launch"
        stops = range(3480, 13300, 210)
        rng.seed(3270)
    if final:
        # Branch from the second time extension, before the traffic on lap 3.
        with open("build/launch.jsonl") as f:
            group = next(g for line in f if (g := json.loads(line))[0][1][-1][0] == 8100)
        best = [row[1] for row in group if row[0][2] == 2][:4]
        log_name = "final"
        stops = [
            8394,
            8712,
            8892,
            9072,
            9252,
            9462,
            9672,
            9882,
            10092,
            10302,
            10512,
            10722,
            *range(10932, 13260, 210),
        ]
        rng.seed(8712)
    if pass_cars:
        # Try an earlier lane change to avoid the second cluster of cars.
        with open("build/final.jsonl") as f:
            start = next(g for line in f if (g := json.loads(line))[0][1][-1][0] == 8892)
        best = [start[0][1]]
        log_name = "pass"
        stops = [9414, 9654, 9894, 10134, 10374, 10584, 10800]
        rng.seed(9414)
    with open(f"build/{log_name}.jsonl", "x") as log, ThreadPoolExecutor(4 if launch else 5) as pool:
        for stop in stops:
            plans = []
            for b in best:
                plans.append(b + [[stop, b[-1][1]]])
            for _ in range(16 if launch else 21 if sprint else 24):
                b = rng.choice(best)
                p = rng.choice(base)[1].copy()
                p[1] = rng.uniform(0.09, 0.22)
                p[2] = rng.uniform(-0.45, 1.45)
                p[3] = rng.uniform(-0.25, 0.95)
                p[4] = rng.uniform(0.7, 3.3)
                p[6] = rng.randrange(275, 330)
                p[7] = rng.randrange(164, 253)
                p[9] = rng.randrange(-64, 65)
                p[10] = rng.uniform(0.2, 1.65)
                if sprint:
                    p[1] = rng.uniform(0.11, 0.20)
                    p[2] = rng.uniform(-0.3, 0.6)
                    p[3] = rng.uniform(-0.2, 0.6)
                    p[6] = rng.randint(307, 333)
                    p[7] = rng.randint(235, 305)
                    p[9] = rng.randint(-62, 62) if precision or launch else rng.randint(-44, 44)
                    p[10] = rng.uniform(0.15, 0.83)
                plans.append(b + [[stop, p]])
            if pass_cars and stop == 9414:
                for offset in range(-54, 55, 9):
                    p = base[0][1].copy()
                    p[9] = offset
                    plans.append(best[0] + [[stop, p]])
            if final and stop == 8394:
                # Leave room to change lanes before a close pass.
                for offset in (-60, -40, -24, 0, 24, 40, 60):
                    p = base[0][1].copy()
                    p[9] = offset
                    plans.append(best[0] + [[stop, p]])
            results = sorted(pool.map(trial, plans), key=lambda row: row[0][0], reverse=True)
            print(json.dumps(results), file=log, flush=True)
            print(stop, results[0][0], flush=True)
            if results[0][0][0] == 0:
                break
            best = [p for _, p in results[:4]]
            if final and stop == 8394:
                best = [p for _, p in results if abs(p[-1][1][9]) >= 26][:3] + best[:1]


def select(name):
    """Keep the path that reached the most checkpoints, then the highest final score."""
    if name not in ("grandprix", "sprint", "precision", "launch", "final", "pass"):
        raise ValueError(name)
    with Path("build", name + ".jsonl").open() as f:
        history = [json.loads(line) for line in f]
    output = Path("tapes/racer")
    stats = [[r[0] for r in batch] for batch in history]
    (output / (name + ".json")).write_text(json.dumps(stats) + "\n")

    def rank(row):
        _, hud, laps, stops = row[0]
        return laps, hud["score"], -stops

    result, plan = max(history[-1], key=rank)
    # Include the score display after time expires.
    plan[-1][0] += 420
    (output / (name + ".plan")).write_text(json.dumps(plan) + "\n")
    print(name, result)
    control = qualifying()
    control[-1][0] = 6660
    (output / "unchanged.plan").write_text(json.dumps(control) + "\n")


if __name__ == "__main__":
    if "--select" in sys.argv:
        select(sys.argv[2])
    elif "--pass" in sys.argv:
        fit(sprint=True, launch=True, pass_cars=True)
    elif "--final" in sys.argv:
        fit(sprint=True, launch=True, final=True)
    elif "--launch" in sys.argv:
        fit(sprint=True, launch=True)
    elif "--precision" in sys.argv:
        fit(sprint=True, precision=True)
    elif "--sprint" in sys.argv:
        fit(sprint=True)
    elif len(sys.argv) > 1:
        print(json.dumps(evaluate(json.loads(sys.argv[1]))))
    else:
        fit()
