"""Year-on-year changes per route, and the three sources of fare changes that did not start on the route itself."""

import numpy as np
import pandas as pd

LOW_COST = {"WN", "NK", "F9", "B6", "G4", "FL", "SY", "TZ", "DH", "MX", "SX", "NJ", "W7", "J7", "WV"}

# Low-cost airlines that stopped flying altogether, with their last quarter that was not cut short.
# Airlines that merged are left out: their planes kept flying under another name.
SHUTDOWNS = {
    "WV": (1997, 2),  # Air South, August 1997
    "W7": (1997, 4),  # Western Pacific, February 1998
    "NJ": (2002, 2),  # Vanguard, July 2002
    "DH": (2005, 4),  # Independence Air, January 2006
    "SX": (2008, 1),  # Skybus, April 2008
}
SPIRIT_LAST = (2026, 1)  # Spirit, 2 May 2026


def quarter(year: int, number: int) -> int:
    return year * 4 + number - 1


def changes(fares: pd.DataFrame) -> pd.DataFrame:
    """Each route and quarter next to the same quarter a year before."""
    keep = ["route", "t", "passengers", "fare", "carrier_lg", "large_ms", "fare_lg", "carrier_low"]
    base = fares[keep].copy()
    base["t"] += 4
    both = fares.merge(base, on=["route", "t"], suffixes=("", "_0"))
    for name in ("carrier_lg", "carrier_low", "carrier_lg_0", "carrier_low_0"):
        both[name] = both[name].astype(object).fillna("")
    both["dq"] = np.log(both.passengers / both.passengers_0)
    both["dp"] = np.log(both.fare / both.fare_0)
    both["band"] = np.digitize(both.nsmiles, [500, 1000, 1600])
    both["network"] = network_price(both)
    both["entry"] = low_cost_entry(both)
    both["shutdown"] = np.zeros(len(both))
    for airline, last in SHUTDOWNS.items():
        both.loc[lost(both, airline, quarter(*last)), "shutdown"] = 1.0
    return both


def present(both: pd.DataFrame, airline: str, when: str) -> pd.Series:
    """The table names only the largest and the cheapest airline of a route, so present means one of the two."""
    suffix = "_0" if when == "before" else ""
    return (both[f"carrier_lg{suffix}"] == airline) | (both[f"carrier_low{suffix}"] == airline)


def lost(both: pd.DataFrame, airline: str, last: int) -> pd.Series:
    """Routes the airline was on a year earlier, in the four quarters after its last full one."""
    return present(both, airline, "before") & both.t.between(last + 1, last + 4)


def low_cost_entry(both: pd.DataFrame) -> pd.Series:
    now = both.carrier_lg.isin(LOW_COST) | both.carrier_low.isin(LOW_COST)
    before = both.carrier_lg_0.isin(LOW_COST) | both.carrier_low_0.isin(LOW_COST)
    return (now & ~before).astype(float)


def network_price(both: pd.DataFrame, least: int = 20) -> np.ndarray:
    """How the route's leading airline moved its fares elsewhere, times its share on the route a year before.

    Elsewhere means routes of the same length band that share neither city with this one, so local demand is left out.
    """
    own = np.log(both.fare_lg / both.fare_lg_0).where((both.carrier_lg == both.carrier_lg_0) & (both.carrier_lg != ""))
    own = own.where(own.abs() < 1)
    rows = pd.DataFrame({"t": both.t, "airline": both.carrier_lg_0, "band": both.band, "a": both.citymarketid_1, "b": both.citymarketid_2, "own": own})
    group = ["t", "airline", "band"]
    known = rows.dropna(subset=["own"])
    total = known.groupby(group).own.agg(["sum", "count"])
    ends = pd.concat([known[[*group, "own", end]].rename(columns={end: "city"}) for end in ("a", "b")])
    city = ends.groupby([*group, "city"]).own.agg(["sum", "count"])

    def look(table: pd.DataFrame, columns: list[str]) -> np.ndarray:
        return table.reindex(pd.MultiIndex.from_frame(rows[columns])).fillna(0).to_numpy()

    mine = np.c_[own.fillna(0), own.notna()]
    rest = look(total, group) - look(city, [*group, "a"]) - look(city, [*group, "b"]) + mine
    return np.where(rest[:, 1] >= least, rest[:, 0] / np.maximum(rest[:, 1], 1), np.nan) * both.large_ms_0
