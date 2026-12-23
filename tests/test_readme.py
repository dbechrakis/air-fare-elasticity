"""The figures quoted in the README must be the ones in results/."""

import json
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]


class Readme(unittest.TestCase):
    def setUp(self):
        self.text = " ".join((ROOT / "README.md").read_text().split())
        self.history, self.explore, self.spirit = (json.loads((ROOT / "results" / f"{n}.json").read_text()) for n in ("history", "explore", "spirit"))

    def test_the_event(self):
        last = self.explore["routes_still_flown_in_2026Q1"][-1]
        self.assertIn(f"fares rose **{np.expm1(last['fare']):.0%}**", self.text)
        self.assertIn(f"passengers fell **{-np.expm1(last['passengers']):.0%}**", self.text)

    def test_the_table(self):
        now = self.explore["periods"]["2023 to 2026"]
        rows = [
            ("An airline changes its fares across its network", self.history["methods"]["network"], now["network"]),
            ("A low-cost airline arrives", self.history["methods"]["entry"], now["entry"]),
            ("A low-cost airline shuts down", self.history["methods"]["shutdown"], self.spirit["2026Q2"]["outcome"]),
        ]
        for name, then, new in rows:
            cells = " | ".join(f"{-m['elasticity']:.2f} ({-m['high']:.2f} to {-m['low']:.2f})" for m in (then, new))
            self.assertIn(f"| {name} | {cells} |", self.text)

    def test_the_scoreboard(self):
        a, b = self.spirit["withdrawals"], self.spirit["2026Q2"]
        checks = [w["score"][k] for w in (a, b) for k in ("fare_rose", "nearer_to_shutdowns_than_to_price_only")]
        self.assertEqual(checks, [True, True, True, False])
        self.assertIn("Three passed and one failed", self.text)


if __name__ == "__main__":
    unittest.main()
