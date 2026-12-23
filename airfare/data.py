"""Fetch the US airfare table and the price index, and read them back.

    python -m airfare.data      # downloads the current tables and writes data/

The committed files are a snapshot, because the source revises old quarters. manifest.json records its date and hashes.
"""

import datetime
import hashlib
import io
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

import pandas as pd

DATA = Path(__file__).resolve().parents[1] / "data"
FARES = "https://data.transportation.gov/resource/yj5y-b2ir.csv"
CPI = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=CPIAUCSL"
COLUMNS = {
    "year": "int16", "quarter": "int8", "citymarketid_1": "int32", "citymarketid_2": "int32", "nsmiles": "int16",
    "passengers": "float32", "fare": "float32", "carrier_lg": "category", "large_ms": "float32", "fare_lg": "float32",
    "carrier_low": "category", "lf_ms": "float32", "fare_low": "float32",
}  # fmt: skip
KEY = ["year", "quarter", "citymarketid_1", "citymarketid_2"]
PAGE = 100_000


def page(offset: int) -> pd.DataFrame:
    query = {"$select": ",".join(COLUMNS), "$order": "tbl6pk", "$limit": PAGE, "$offset": offset}
    with urlopen(f"{FARES}?{urlencode(query)}", timeout=120) as response:
        return pd.read_csv(io.BytesIO(response.read()))


def fetch() -> None:
    DATA.mkdir(exist_ok=True)
    pages, offset = [], 0
    with ThreadPoolExecutor(4) as pool:
        while not pages or len(pages[-1]) == PAGE:
            pages += pool.map(page, range(offset, offset + 4 * PAGE, PAGE))
            offset += 4 * PAGE
    fares = pd.concat([p for p in pages if len(p)]).drop_duplicates(KEY).astype(COLUMNS).sort_values(KEY)
    fares.to_parquet(DATA / "fares.parquet", index=False, compression="zstd", compression_level=19)
    with urlopen(CPI, timeout=60) as response:
        (DATA / "cpi.csv").write_bytes(response.read())
    files = {n: hashlib.sha256((DATA / n).read_bytes()).hexdigest() for n in ("fares.parquet", "cpi.csv")}
    last = fares[["year", "quarter"]].iloc[-1]
    manifest = {
        "downloaded": datetime.datetime.now(datetime.UTC).date().isoformat(),
        "rows": len(fares),
        "last_quarter": f"{last.year}Q{last.quarter}",
        "sources": {"fares.parquet": FARES, "cpi.csv": CPI},
        "sha256": files,
    }
    (DATA / "manifest.json").write_text(json.dumps(manifest, indent=1) + "\n")
    print(manifest)


def load() -> pd.DataFrame:
    """One row per city pair and quarter, with the fare in dollars of the last month of the price index."""
    fares = pd.read_parquet(DATA / "fares.parquet")
    cpi = pd.read_csv(DATA / "cpi.csv", parse_dates=["observation_date"])
    cpi["CPIAUCSL"] = pd.to_numeric(cpi["CPIAUCSL"], errors="coerce")
    cpi = cpi.dropna()
    quarterly = cpi.groupby([cpi.observation_date.dt.year, cpi.observation_date.dt.quarter]).CPIAUCSL.mean()
    deflator = quarterly.reindex(pd.MultiIndex.from_arrays([fares.year, fares.quarter])).to_numpy() / cpi.CPIAUCSL.iloc[-1]
    for name in ("fare", "fare_lg", "fare_low"):
        fares[name] = fares[name] / deflator
    fares["t"] = fares.year.astype(int) * 4 + fares.quarter - 1
    fares["route"] = fares.groupby(["citymarketid_1", "citymarketid_2"]).ngroup()
    return fares


if __name__ == "__main__":
    fetch()
