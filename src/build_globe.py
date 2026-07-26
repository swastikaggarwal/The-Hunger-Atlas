"""
Step 8b - inject the data payload into the globe template.

The page must be fully self-contained (the Artifact CSP blocks every external
request), so the JSON is embedded rather than fetched.
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = Path(__file__).resolve().parent
OUT = ROOT / "outputs"

template = (SRC / "globe_template.html").read_text(encoding="utf-8")
data = (ROOT / "data" / "processed" / "globe_data.json").read_text(encoding="utf-8")

# guard against the payload breaking out of the <script> element
data = data.replace("</script>", "<\\/script>")

if "/*__DATA__*/" not in template:
    raise SystemExit("placeholder /*__DATA__*/ missing from template")

html = template.replace("/*__DATA__*/", data)

OUT.mkdir(parents=True, exist_ok=True)
out = OUT / "hunger_atlas.html"
out.write_text(html, encoding="utf-8")

# Also write repo-root index.html — this is what GitHub Pages serves.
# Same self-contained file, so it works from file://, Pages, or anywhere.
site = ROOT / "index.html"
site.write_text(html, encoding="utf-8")

size = out.stat().st_size
print(f"wrote {out}")
print(f"wrote {site}   <- GitHub Pages entry point")
print(f"  {size:,} bytes ({size / 1024 / 1024:.2f} MB)")
