"""Build the public page in _site/ from site/ and results/.

python scripts/build_site.py
"""

import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def build(target: Path) -> None:
    if target.exists():
        shutil.rmtree(target)
    shutil.copytree(ROOT / "site", target)
    data = {name: json.loads((ROOT / "results" / f"{name}.json").read_text()) for name in ("history", "explore", "spirit")}
    (target / "data.js").write_text(f"const DATA = {json.dumps(data, separators=(',', ':'))};\n")
    print(f"Built {target}")


if __name__ == "__main__":
    build(ROOT / "_site")
