"""Elasticity of passengers to the fare: plain regression and instrumental variables, with city-by-quarter effects."""

import numpy as np
import pandas as pd


def demean(values: np.ndarray, groups: list[np.ndarray], rounds: int = 500, tolerance: float = 1e-8) -> np.ndarray:
    """Take out the mean of every group, in turns, until nothing is left to take out."""
    values = values.copy()
    sizes = [np.bincount(g) for g in groups]
    for _ in range(rounds):
        largest = 0.0
        for g, size in zip(groups, sizes):
            for column in range(values.shape[1]):
                means = np.bincount(g, values[:, column]) / size
                values[:, column] -= means[g]
                largest = max(largest, np.abs(means).max())
        if largest < tolerance:
            break
    return values


def city_quarters(rows: pd.DataFrame) -> list[np.ndarray]:
    """One effect for each city in each quarter. It absorbs what moves demand in either city, on all its routes."""
    return [pd.factorize(rows[c].astype("int64") * 100_000 + rows.t)[0] for c in ("citymarketid_1", "citymarketid_2")]


def clustered(score: np.ndarray, route: np.ndarray, slope: float) -> float:
    codes = pd.factorize(route)[0]
    return float(np.sqrt((np.bincount(codes, score) ** 2).sum()) / abs(slope))


def elasticity(rows: pd.DataFrame, instrument: str | None = None) -> dict:
    """Percent change in passengers for a 1% higher fare, with standard errors clustered by route."""
    names = ["dq", "dp"] + ([instrument] if instrument else [])
    rows = rows.dropna(subset=names)
    clean = demean(rows[names].to_numpy(float), city_quarters(rows))
    y, x = clean[:, 0], clean[:, 1]
    z = clean[:, 2] if instrument else x
    slope = z @ x
    estimate = (z @ y) / slope
    error = clustered(z * (y - estimate * x), rows.route, slope)
    result = {"elasticity": estimate, "se": error, "low": estimate - 1.96 * error, "high": estimate + 1.96 * error, "rows": len(rows)}
    if instrument:
        first, reduced = slope / (z @ z), (z @ y) / (z @ z)
        first_error = clustered(z * (x - first * z), rows.route, z @ z)
        result |= {"fare_change": first, "passenger_change": reduced, "first_stage_t": first / first_error}
        result["treated"] = int((rows[instrument] != 0).sum()) if set(rows[instrument].unique()) <= {0.0, 1.0} else None
    return result
