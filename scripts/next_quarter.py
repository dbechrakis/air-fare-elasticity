"""Look for a quarter newer than the committed snapshot. If there is one, score the open predictions on it.

Writes the text of a GitHub issue to the file given as argument, and nothing when there is no news.
"""

import json
import subprocess
import sys
from pathlib import Path
from urllib.request import urlopen

from airfare.data import DATA, FARES, fetch

ROOT = Path(__file__).resolve().parents[1]


def main(target: str) -> None:
    known = json.loads((DATA / "manifest.json").read_text())["last_quarter"]
    with urlopen(f"{FARES.replace('.csv', '.json')}?$select=year,quarter&$order=year%20DESC,quarter%20DESC&$limit=1", timeout=60) as response:
        last = json.load(response)[0]
    newest = f"{int(last['year'])}Q{int(last['quarter'])}"
    print(f"In the repository: {known}. Published: {newest}")
    if newest <= known:
        return
    fetch()
    subprocess.run([sys.executable, "-m", "airfare.spirit"], cwd=ROOT, check=True)
    scores = json.loads((ROOT / "results" / "spirit.json").read_text())
    lines = [f"{newest} is published, and the repository stops at {known}.", ""]
    for name in ("2026Q3", "2026Q4"):
        lines += [f"**{name}**", "```json", json.dumps(scores[name], indent=1), "```"]
    lines += ["The rules are in PREDICTIONS.md. To record it, run `python -m airfare.data` and the three modules, and commit the result."]
    Path(target).write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main(sys.argv[1])
