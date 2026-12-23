"""Estimate the elasticities on 1997 to 2019 and turn the airline shutdowns into a prediction for Spirit.

    python -m airfare.history            # write results/history.json
    python -m airfare.history --check    # fail when it differs from the committed file
"""

import json
import sys
from pathlib import Path

import numpy as np
from scipy.stats import t as student

from airfare.data import load
from airfare.estimate import elasticity
from airfare.panel import SHUTDOWNS, changes, lost, quarter

RESULTS = Path(__file__).resolve().parents[1] / "results"
LAST_YEAR = 2019
METHODS = {"plain": None, "network": "network", "entry": "entry", "shutdown": "shutdown"}


def rounded(value):
    if isinstance(value, dict):
        return {k: rounded(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [rounded(v) for v in value]
    if isinstance(value, np.bool_):
        return bool(value)
    return round(float(value), 4) if isinstance(value, (float, np.floating)) else value


def write(name: str, content: dict) -> None:
    """Write a result, or with --check compare it with the committed one."""
    path = RESULTS / f"{name}.json"
    content = rounded(content)
    if "--check" in sys.argv:
        if not same(json.loads(path.read_text()), json.loads(json.dumps(content))):
            raise SystemExit(f"{path.name} does not follow from the data")
        print(f"{path.name} follows from the data")
    else:
        RESULTS.mkdir(exist_ok=True)
        path.write_text(json.dumps(content, indent=1) + "\n")


def same(a, b) -> bool:
    """Equal up to the last digit, which can differ between machines."""
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(same(a[k], b[k]) for k in a)
    if isinstance(a, list):
        return len(a) == len(b) and all(map(same, a, b))
    if isinstance(a, float) or isinstance(b, float):
        return abs(a - b) < 2e-4
    return a == b


def next_event(values: list[float], sampling: float) -> dict:
    """What a new shutdown should show: the mean of the past ones, and a 90% interval for a single new one."""
    n = len(values)
    spread = np.sqrt(np.var(values, ddof=1) * (1 + 1 / n) + sampling**2)
    width = student.ppf(0.95, n - 1) * spread
    return {"mean": np.mean(values), "low": np.mean(values) - width, "high": np.mean(values) + width}


def main() -> None:
    fares = load()
    rows = changes(fares[fares.year <= LAST_YEAR])
    result = {"methods": {name: elasticity(rows, instrument) for name, instrument in METHODS.items()}}
    busy = rows[rows.passengers_0 >= 50]
    result["routes_with_50_passengers_a_day"] = {name: elasticity(busy, instrument) for name, instrument in METHODS.items()}
    events = {}
    for airline, last in SHUTDOWNS.items():
        end = quarter(*last)
        window = rows[rows.t.between(end + 1, end + 4)].assign(event=lambda r: lost(r, airline, end).astype(float))  # noqa: B023
        events[airline] = elasticity(window, "event")
    result["shutdowns"] = events
    # Skybus was the main airline on 7 routes only, too few to say anything about the next event
    used = [e for e in events.values() if e["treated"] >= 50]
    result["next_shutdown"] = {
        "events_used": len(used),
        "fare_change": next_event([e["fare_change"] for e in used], 0.02),
        "passenger_change": next_event([e["passenger_change"] for e in used], 0.03),
        "elasticity": next_event([e["elasticity"] for e in used], 0.25),
    }
    write("history", result)


if __name__ == "__main__":
    main()
