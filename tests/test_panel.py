import unittest

import numpy as np
import pandas as pd

from airfare.panel import SHUTDOWNS, changes, lost, network_price, quarter


def fares(rows: list[tuple]) -> pd.DataFrame:
    """route, t, city 1, city 2, passengers, fare, largest airline, its share, its fare, cheapest airline"""
    names = ["route", "t", "citymarketid_1", "citymarketid_2", "passengers", "fare", "carrier_lg", "large_ms", "fare_lg", "carrier_low"]
    return pd.DataFrame(rows, columns=names).assign(nsmiles=700)


class Changes(unittest.TestCase):
    def test_a_route_is_compared_with_the_same_quarter_a_year_before(self):
        both = changes(fares([(1, 8000, 1, 2, 100, 200.0, "AA", 0.5, 200.0, "AA"), (1, 8004, 1, 2, 50, 400.0, "AA", 0.5, 400.0, "AA"), (1, 8005, 1, 2, 9, 9.0, "AA", 1, 9.0, "AA")]))
        self.assertEqual(both.t.tolist(), [8004])
        self.assertAlmostEqual(both.dq.iloc[0], np.log(0.5))
        self.assertAlmostEqual(both.dp.iloc[0], np.log(2))

    def test_entry_needs_no_low_cost_airline_before(self):
        rows = [(r, t, 1, 2 + r, 100, 200.0, "AA", 0.5, 200.0, low) for r, pair in enumerate([("AA", "WN"), ("NK", "WN"), ("WN", "AA")]) for t, low in zip((8000, 8004), pair)]
        self.assertEqual(changes(fares(rows)).sort_values("route").entry.tolist(), [1.0, 0.0, 0.0])

    def test_a_shutdown_counts_for_four_quarters_on_the_routes_the_airline_was_on(self):
        end = quarter(*SHUTDOWNS["DH"])
        rows = [(1, t, 1, 2, 100, 200.0, "DH" if t <= end else "UA", 0.5, 200.0, "UA") for t in range(end - 8, end + 9)]
        both = changes(fares(rows))
        self.assertEqual(both[lost(both, "DH", end)].t.tolist(), [end + 1, end + 2, end + 3, end + 4])


class NetworkPrice(unittest.TestCase):
    def test_routes_that_share_a_city_are_left_out(self):
        # The airline raises fares 10% on 25 far routes and 50% on routes that touch city 1
        rows = []
        for r in range(25):
            rows += [(r, 8000, 100 + 2 * r, 101 + 2 * r, 50, 100.0, "AA", 0.8, 100.0, "AA"), (r, 8004, 100 + 2 * r, 101 + 2 * r, 50, 110.0, "AA", 0.8, 110.0, "AA")]
        for r in range(25, 28):
            rows += [(r, 8000, 1, r, 50, 100.0, "AA", 0.8, 100.0, "AA"), (r, 8004, 1, r, 50, 150.0, "AA", 0.8, 150.0, "AA")]
        both = changes(fares(rows))
        value = both.assign(z=network_price(both)).set_index("route").z
        self.assertAlmostEqual(value[25], 0.8 * np.log(1.1))
        self.assertTrue(value[0] > 0.8 * np.log(1.1))


if __name__ == "__main__":
    unittest.main()
