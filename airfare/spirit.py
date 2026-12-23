"""Score the predictions of PREDICTIONS.md on the routes Spirit left. Written and pushed before its first run.

    python -m airfare.spirit            # write results/spirit.json
    python -m airfare.spirit --check    # fail when it differs from the committed file

A window whose quarter is not published yet is reported as waiting.
"""

import json

from airfare.data import load
from airfare.estimate import elasticity
from airfare.history import RESULTS, write
from airfare.panel import SPIRIT_LAST, changes, present, quarter

FIRST_YEAR = 2023  # year-on-year changes before it still contain the recovery from the pandemic
WINDOWS = {
    "withdrawals": "Routes Spirit left while it was still flying, first quarter of 2023 to first of 2026",
    "2026Q2": "All its routes of a year before, in the quarter it stopped (it flew one month of three)",
    "2026Q3": "All its routes of a year before, first full quarter without it",
    "2026Q4": "All its routes of a year before, second full quarter without it",
}


def score(outcome: dict, history: dict) -> dict:
    """Which past number is nearer, and whether the changes have the predicted sign and size."""
    price, service = history["methods"]["network"]["elasticity"], history["next_shutdown"]["elasticity"]["mean"]
    expected = history["next_shutdown"]
    return {
        "fare_rose": outcome["fare_change"] > 0,
        "nearer_to_shutdowns_than_to_price_only": outcome["elasticity"] < (price + service) / 2,
        "passengers_in_interval": expected["passenger_change"]["low"] <= outcome["passenger_change"] <= expected["passenger_change"]["high"],
        "fare_in_interval": expected["fare_change"]["low"] <= outcome["fare_change"] <= expected["fare_change"]["high"],
    }


def main() -> None:
    history = json.loads((RESULTS / "history.json").read_text())
    fares = load()
    rows = changes(fares[fares.year >= FIRST_YEAR - 1])
    rows = rows[rows.year >= FIRST_YEAR]
    before, now = present(rows, "NK", "before"), present(rows, "NK", "now")
    result = {}
    for name, meaning in WINDOWS.items():
        if name == "withdrawals":
            window = rows.t <= quarter(*SPIRIT_LAST)
            event = before & ~now
        else:
            window = rows.t == quarter(int(name[:4]), int(name[-1]))
            event = before
        if not window.any():
            result[name] = {"meaning": meaning, "status": "waiting for the data"}
            continue
        outcome = elasticity(rows[window].assign(event=event[window].astype(float)), "event")
        result[name] = {"meaning": meaning, "outcome": outcome, "score": score(outcome, history)}
    write("spirit", result)
    print(json.dumps(json.loads((RESULTS / "spirit.json").read_text()), indent=1))


if __name__ == "__main__":
    main()
