import unittest

import numpy as np
import pandas as pd

from airfare.estimate import demean, elasticity


def planted(true: float, seed: int = 0) -> pd.DataFrame:
    """Routes between 30 cities whose demand pushes the fare up, and a cost that moves the fare and nothing else."""
    rng = np.random.default_rng(seed)
    pairs = [(a, b) for a in range(30) for b in range(a + 1, 30)]
    frames = []
    for t in range(8):
        city = rng.normal(0, 0.1, 30)
        a, b = np.array(pairs).T
        demand, cost = rng.normal(0, 0.1, len(pairs)), rng.normal(0, 0.1, len(pairs))
        dp = 0.5 * demand + cost + 0.3 * (city[a] + city[b])
        dq = true * dp + demand + city[a] + city[b]
        frames.append(pd.DataFrame({"route": range(len(pairs)), "t": t, "citymarketid_1": a, "citymarketid_2": b, "dq": dq, "dp": dp, "cost": cost}))
    return pd.concat(frames, ignore_index=True)


class Elasticity(unittest.TestCase):
    def test_the_instrument_finds_the_planted_value_and_the_plain_estimate_does_not(self):
        rows = planted(-1.2)
        found = elasticity(rows, "cost")
        self.assertAlmostEqual(found["elasticity"], -1.2, delta=0.08)
        self.assertGreater(elasticity(rows)["elasticity"], -1.0)

    def test_the_interval_covers_the_truth_about_as_often_as_it_says(self):
        hits = sum(r["low"] <= -1.2 <= r["high"] for r in (elasticity(planted(-1.2, s), "cost") for s in range(60)))
        self.assertGreaterEqual(hits, 51)

    def test_city_effects_do_not_matter(self):
        rows = planted(-0.8)
        moved = rows.assign(dq=rows.dq + 5 * rows.citymarketid_1 * rows.t, dp=rows.dp - rows.citymarketid_2 * rows.t)
        self.assertAlmostEqual(elasticity(rows, "cost")["elasticity"], elasticity(moved, "cost")["elasticity"], places=5)

    def test_demean_leaves_no_group_mean(self):
        rng = np.random.default_rng(1)
        groups = [rng.integers(0, 9, 500), rng.integers(0, 7, 500)]
        clean = demean(rng.normal(size=(500, 2)), groups)
        for g in groups:
            self.assertLess(np.abs(np.bincount(g, clean[:, 0]) / np.bincount(g)).max(), 1e-6)


if __name__ == "__main__":
    unittest.main()
