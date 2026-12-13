"""Audit the comparison independently of the emulator and Ollama."""

import json
import unittest
from pathlib import Path

from race import advice, inputs


def read(name):
    return list(map(json.loads, Path("tapes", name + ".jsonl").read_text().splitlines()))


class Experiments(unittest.TestCase):
    def test_advice(self):
        for speed, gear, target in [
            (129, "high", "low"),
            (130, "high", "high"),
            (169, "low", "low"),
            (170, "low", "high"),
        ]:
            self.assertEqual(
                advice({"speed": speed, "gear": gear, "near": None, "far": None}), ("gas", target)
            )
        for speed, near, far, pedal in [
            (209, 99, None, "gas"),
            (210, 45, 25, "gas"),
            (210, -46, 0, "brake"),
            (250, 0, -26, "brake"),
            (220, None, 1, "brake"),
            (240, 0, None, "brake"),
        ]:
            self.assertEqual(
                advice({"speed": speed, "gear": "high", "near": near, "far": far}), (pedal, "high")
            )

    def test_controls(self):
        for path in Path("tapes").glob("*.result.json"):
            header, *rows = read(path.name.split(".")[0])
            gear = "low"
            self.assertEqual(len(rows), 119)
            for i, r in enumerate(rows, 1):
                self.assertEqual(r["n"], i)
                self.assertEqual(r["facts"]["gear"], gear)
                self.assertEqual(r["masks"], inputs(r["move"], gear, header["step"], header["pulse"]))
                gear = r["move"]["gear"]
            self.assertEqual(rows[-1]["after"]["time"], 0)

    def test_experimental_controls(self):
        header, *base = read("tap")
        for variant in ["brake", "gear", "both", "recover", "delay"]:
            h, *rows = read(variant)
            self.assertEqual(h["model"], "tap+" + variant)
            for key in ("rom", "core", "step", "pulse"):
                self.assertEqual(header[key], h[key])
            for original, row in zip(base, rows, strict=True):
                # Check actual button bits, including the 26 idle steering frames.
                for a, b in zip(original["masks"], row["masks"], strict=True):
                    self.assertEqual(a & 192, b & 192)
                pedal, target = advice(row["facts"])
                if variant == "delay":
                    target = "high" if row["n"] >= 8 else "low"
                elif variant == "brake" or (variant == "recover" and row["n"] <= 6):
                    target = original["move"]["gear"]
                self.assertEqual(row["move"]["gear"], target)
                self.assertEqual(row["move"]["pedal"], pedal if variant in ("brake", "both") else "gas")

    def test_radio(self):
        header, *rows = read("coach")
        self.assertTrue(header["coach"])
        for row in rows:
            self.assertEqual(advice(row["facts"]), (row["move"]["pedal"], row["move"]["gear"]))
        for row in rows[19:]:
            self.assertGreater(row["facts"]["near"], 8)
            self.assertEqual(row["move"]["steer"], "left")
