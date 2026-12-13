"""Check the recorded Fuji runs without the game or emulator installed."""

import json
import unittest
from pathlib import Path
from unittest.mock import patch

from racer import Driver

DIRECTORY = Path("tapes/racer")


def read(name):
    return json.loads((DIRECTORY / name).read_text())


class ControllerTests(unittest.TestCase):
    @patch("racer.sense", return_value=(0, 0, 0, 0))
    def test_pedal_and_gear(self, _):
        driver = Driver([6, 0.2, 0, 0, 0, 4, 240, 200, 160])

        class Cabinet:
            def hud(self):
                return {"speed": speed}

        for speed, pedal, shift in [
            (159, 2048, 0),
            (160, 2048, 1),
            (240, 0, 0),
            (261, 1024, 0),
            (130, 2048, 0),
            (129, 2048, 1),
        ]:
            self.assertEqual(driver.act(Cabinet()), [pedal | shift] + [pedal] * 5)

    def test_selection(self):
        for source, count in [("training", 200), ("lane", 320), ("pole", 120), ("refine", 750)]:
            scores = read(source + ".json")
            self.assertEqual(sum(map(len, scores)), count)
            if source in ("pole", "refine"):
                self.assertEqual(min(map(min, scores)), 6133 if source == "pole" else 6033)

    def test_plans(self):
        for source in DIRECTORY.glob("*.proof"):
            proof = read(source.name)
            plan = read(source.stem + ".plan")
            frames = [stop for stop, _ in plan]
            self.assertEqual(sorted(set(frames)), frames)
            self.assertTrue(all(stop % 6 == 0 and p[0] == 6 for stop, p in plan))
            self.assertEqual(len(proof["steps"]) * 6, max(4200, frames[-1]))
            for i, (at, _, _, _, masks, phase) in enumerate(proof["steps"]):
                self.assertEqual(at, i * 6)
                self.assertEqual(phase, sum(stop <= at for stop in frames[:-1]))
                self.assertEqual(len(masks), 6)
                self.assertFalse(any(mask & 1 for mask in masks[1:]))
                self.assertFalse(any(mask & 192 == 192 or mask & 3072 == 3072 for mask in masks))

    def test_qualifying(self):
        for run in ["rookie", "points"]:
            self.assertIsNone(read(run + ".proof")["lap"])
        for run, lap, grid, bonus in [
            ("firstgrid", 6747, 7, 400),
            ("fastest", 6133, 4, 1000),
            ("refined", 6033, 3, 1400),
        ]:
            proof = read(run + ".proof")
            frame, t = proof["lap"]
            self.assertEqual((t, proof["grid"]), (lap, grid))
            end = proof["steps"][frame // 6]
            launch = next(row for row in proof["steps"] if row[0] > frame and row[1] >= 70)
            self.assertEqual(launch[3] - end[3], bonus)
            if run != "firstgrid":
                brake = [r[0] for r in proof["steps"][: frame // 6] if r[4][0] & 1024]
                self.assertEqual(brake, [brake[0], brake[0] + 6, brake[0] + 12])

    def test_race_comparison(self):
        from itertools import pairwise

        base = read("unchanged.proof")["steps"]
        trained = read("grandprix.proof")["steps"]
        self.assertEqual(sum(map(len, read("grandprix.json"))), 333)
        self.assertEqual(base[:540], trained[:540])
        self.assertNotEqual(base[540][4], trained[540][4])
        self.assertEqual((base[-1][3], trained[-1][3]), (18840, 30820))
        for rows, count in [(base, 4), (trained, 1)]:
            # Include the common launch crash before controller settings diverge.
            stops = [r[0] for p, r in pairwise(rows[500:]) if r[1] and p[2] and not r[2]]
            self.assertEqual(stops[0], 3168)
            self.assertEqual(len(stops), count)
        jumps = [(p[1], r[1]) for p, r in pairwise(trained[500:]) if r[1] > p[1]]
        self.assertEqual(jumps, [(4, 54)])

    def test_launch(self):
        from itertools import pairwise

        original = read("grandprix.proof")["steps"]
        proof = read("launch.proof")
        self.assertEqual((proof["grid"], proof["lap"][1]), (3, 6033))
        rows = proof["steps"]
        self.assertEqual(rows[:482], original[:482])
        self.assertEqual((rows[545][2], original[545][2]), (156, 0))
        self.assertTrue(all(not m & 192 for r in rows[482:545] for m in r[4]))
        jumps = [(p[1], r[1]) for p, r in pairwise(rows[500:]) if r[1] > p[1] + 5]
        self.assertEqual(jumps, [(12, 62), (1, 61)])
        self.assertEqual(rows[-1][3], 41940)

    def test_finish(self):
        from itertools import pairwise

        run = read("pass.proof")
        self.assertEqual((run["grid"], run["lap"][1]), (3, 6033))
        self.assertEqual(run["race_centiseconds"], 18578)
        racing = run["steps"][500:1761]
        # A stationary car on the GOAL panel is no longer racing.
        self.assertFalse(any(p[2] and not r[2] for p, r in pairwise(racing)))
        self.assertEqual(sum(r[1] > p[1] + 5 for p, r in pairwise(racing)), 2)
        self.assertEqual(run["steps"][1761][1:4], [1, 0, 41850])
        self.assertEqual(run["steps"][-1][3], 41850 + 27 * 50 + 200)
