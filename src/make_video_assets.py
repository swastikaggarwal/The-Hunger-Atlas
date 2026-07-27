"""
Build the assets the video slide deck needs.

  video/world-data.js    window.WORLD  — same structure the NISUP deck used,
                         generated from this project's own simplified geometry
  video/hunger-data.js   window.HUNGER — per-country values so the slide maps
                         are coloured by the real analysis, not decoration
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed" / "globe_data.json"
OUT = ROOT.parent / "video"


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    d = json.loads(DATA.read_text(encoding="utf-8"))
    shapes, facts = d["shapes"], d["facts"]

    features = [
        {"id": iso, "geometry": {"type": "MultiPolygon", "coordinates": [[r] for r in rings]}}
        for iso, rings in shapes.items() if iso != "ATA"
    ]
    (OUT / "world-data.js").write_text(
        "window.WORLD=" + json.dumps({"type": "FeatureCollection", "features": features},
                                     separators=(",", ":")) + ";",
        encoding="utf-8")

    def v(iso, code):
        return (facts.get(iso, {}).get("ind", {}).get(code) or {}).get("v")

    hunger = {}
    for iso in shapes:
        f = facts.get(iso)
        if not f:
            continue
        rec = {"n": f.get("name"), "w": v(iso, "wasting_u5_pct"), "s": v(iso, "stunting_u5_pct"),
               "a": v(iso, "anemia_women_nonpreg_pct"), "b": v(iso, "low_birthweight_pct"),
               "sur": v(iso, "calorie_surplus_kcal"), "wc": v(iso, "wasted_children_millions")}
        if f.get("resid") is not None:
            rec["r"] = f["resid"]
        hunger[iso] = {k: val for k, val in rec.items() if val is not None}

    (OUT / "hunger-data.js").write_text(
        "window.HUNGER=" + json.dumps(hunger, separators=(",", ":")) + ";", encoding="utf-8")

    paradox = sorted((i for i, r in hunger.items() if r.get("sur", 0) > 0 and r.get("w", 0) > 8),
                     key=lambda i: -hunger[i]["w"])
    print(f"wrote world-data.js   {(OUT / 'world-data.js').stat().st_size:,} bytes  ({len(features)} countries)")
    print(f"wrote hunger-data.js  {(OUT / 'hunger-data.js').stat().st_size:,} bytes  ({len(hunger)} with values)")
    print(f"  paradox countries: {len(paradox)}")
    print("  " + ", ".join(f"{hunger[i]['n']} {hunger[i]['w']}%" for i in paradox[:5]))


if __name__ == "__main__":
    main()
