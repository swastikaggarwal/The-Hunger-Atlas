"""
Capture README screenshots with headless Chrome.

Uses the page's deep-link parameters so each shot is reproducible: the same URL
always produces the same view. No manual clicking, no stale images.
"""

from __future__ import annotations

import subprocess
import time
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT.parent / "hunger-atlas-site"
OUT = SITE / "docs" / "images"

CHROME = Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe")
PAGE = (SITE / "index.html").as_uri()

SHOTS = [
    # (filename, query string, viewport, what it shows)
    ("01-overview.png",     "?country=IND",
     (1680, 1150), "Landing view: thesis, glossary, ask box, globe on India"),
    ("02-country-china.png", "?country=CHN",
     (1680, 1150), "Click any country - China selected, globe zoomed, panel rebuilt"),
    ("03-compare.png",      "?compare=RUS,CHN",
     (1680, 1150), "Comparison: Russia vs China, side-by-side table and verdict"),
    ("04-dashboards.png",   "?country=IND#dash",
     (1680, 1500), "The seven analytical dashboards"),
    ("05-ask-project.png",  "?ask=" + quote("what is this project about"),
     (1680, 900),  "Ask box answering a project question"),
    ("06-ask-compare.png",  "?ask=" + quote("compare asia and europe"),
     (1680, 1150), "Continent vs continent comparison"),
    ("07-metric-anaemia.png", "?country=IND&metric=anemia_women_nonpreg_pct",
     (1680, 1150), "Globe recoloured by women's anaemia"),
    ("08-nigeria.png",      "?country=NGA",
     (1680, 1150), "Another country - Nigeria"),
]


def shot(name: str, query: str, size: tuple[int, int], desc: str) -> bool:
    out = OUT / name
    if out.exists():
        out.unlink()
    cmd = [
        str(CHROME),
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",          # required here, or Chrome writes nothing at all
        "--hide-scrollbars",
        "--force-device-scale-factor=1",
        f"--window-size={size[0]},{size[1]}",
        "--virtual-time-budget=9000",
        f"--screenshot={out}",
        PAGE + query,
    ]
    try:
        subprocess.run(cmd, capture_output=True, timeout=120)
    except subprocess.TimeoutExpired:
        print(f"  !! {name}: chrome timed out")
        return False
    time.sleep(0.4)
    if out.exists() and out.stat().st_size > 20000:
        print(f"  ok {name:<24} {out.stat().st_size/1024:>7.0f} KB   {desc}")
        return True
    print(f"  !! {name:<24} not produced (or too small)")
    return False


def main() -> None:
    if not CHROME.exists():
        raise SystemExit(f"Chrome not found at {CHROME}")
    OUT.mkdir(parents=True, exist_ok=True)
    print(f"page   : {PAGE}")
    print(f"output : {OUT}\n")

    ok = sum(shot(*s) for s in SHOTS)
    print(f"\n{ok}/{len(SHOTS)} screenshots captured")
    if ok < len(SHOTS):
        raise SystemExit("some screenshots failed")


if __name__ == "__main__":
    main()
