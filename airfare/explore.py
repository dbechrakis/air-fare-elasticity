"""Looks at the data after the predictions were scored. Nothing here was predicted, so read it as a description.

    python -m airfare.explore            # write results/explore.json
    python -m airfare.explore --check    # fail when it differs from the committed file
"""

import numpy as np
import pandas as pd

from airfare.data import load
from airfare.estimate import city_quarters, demean, elasticity
from airfare.history import write
from airfare.panel import changes, present, quarter

PERIODS = {"1997 to 2003": (1997, 2003), "2004 to 2009": (2004, 2009), "2010 to 2019": (2010, 2019), "2023 to 2026": (2023, 2026)}
BANDS = ["under 500 miles", "500 to 1,000 miles", "1,000 to 1,600 miles", "over 1,600 miles"]


def label(t: int) -> str:
    return f"{t // 4}Q{t % 4 + 1}"


def level_path(fares: pd.DataFrame, routes: set, first: int, base: int) -> list[dict]:
    """Fares and passengers on a fixed set of routes against other routes of the same cities, quarter by quarter.

    Each route is compared with its own mean over the four quarters that end at base, matched on nothing else, so the season is
    taken out by comparing with the other routes.
    """
    rows = fares[fares.t >= first].copy()
    reference = rows[rows.t.between(base - 3, base)].groupby("route").agg(p=("fare", "mean"), q=("passengers", "mean"), n=("t", "size"))
    rows = rows.merge(reference[reference.n == 4], left_on="route", right_index=True)
    rows["dp"], rows["dq"] = np.log(rows.fare / rows.p), np.log(rows.passengers / rows.q)
    rows["event"] = rows.route.isin(routes).astype(float)
    path = []
    for t, window in rows.groupby("t"):
        clean = demean(window[["dp", "dq", "event"]].to_numpy(float), city_quarters(window))
        z = clean[:, 2]
        path.append({"quarter": label(t), "fare": z @ clean[:, 0] / (z @ z), "passengers": z @ clean[:, 1] / (z @ z), "routes": int(window.event.sum())})
    return path


def main() -> None:
    fares = load()
    rows = changes(fares)
    rows = rows[~rows.year.between(2020, 2022)]
    result = {"periods": {}, "bands": {}, "spirit_by_quarter": []}
    for name, (first, last) in PERIODS.items():
        window = rows[rows.year.between(first, last)]
        result["periods"][name] = {m: elasticity(window, z) for m, z in {"plain": None, "network": "network", "entry": "entry"}.items()}
    for band, name in enumerate(BANDS):
        window = rows[(rows.band == band) & (rows.year <= 2019)]
        result["bands"][name] = {m: elasticity(window, z) for m, z in {"plain": None, "network": "network", "entry": "entry", "shutdown": "shutdown"}.items()}
    recent = rows[rows.year >= 2023]
    recent = recent.assign(event=present(recent, "NK", "before").astype(float))
    for t, window in recent.groupby("t"):
        result["spirit_by_quarter"].append({"quarter": label(t)} | elasticity(window, "event"))
    flown = fares[(fares.t == quarter(2026, 1)) & ((fares.carrier_lg == "NK") | (fares.carrier_low == "NK"))]
    result["routes_still_flown_in_2026Q1"] = level_path(fares, set(flown.route), quarter(2023, 1), quarter(2026, 1))
    write("explore", result)


if __name__ == "__main__":
    main()
