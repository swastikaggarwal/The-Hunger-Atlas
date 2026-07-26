"""
Step 8b - build the Hunger Atlas page and the deployable site.

Emits:

  outputs/hunger_atlas.html    BARE fragment. Claude's Artifact host wraps this
                               in its own <!doctype><html><head>…</head><body>.

  index.html                   FULL standalone document. What a real web server
                               serves. MUST declare its own charset, or browsers
                               fall back to Windows-1252 and every em dash
                               renders as '—'.

  ../hunger-atlas-site/        Deployable Vercel site:
      index.html               (the full document)
      api/chat.js              Groq serverless function (key from env var)
      knowledge/hunger-atlas.md  the AI's source of truth
      data/globe_data.json     also a public JSON endpoint

The client scripts js/knowledge.js and js/chat.js are INLINED into the page from
the site folder, so those files stay the single source and the page remains one
self-contained file that works from file://, localhost, Pages or Vercel.
"""

import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = Path(__file__).resolve().parent
OUT = ROOT / "outputs"
SITE = ROOT.parent / "hunger-atlas-site"

template = (SRC / "globe_template.html").read_text(encoding="utf-8")
data = (ROOT / "data" / "processed" / "globe_data.json").read_text(encoding="utf-8")

# guard against any payload breaking out of its <script> element
esc_script = lambda s: s.replace("</script>", "<\\/script>")

knowledge_js = (SITE / "js" / "knowledge.js").read_text(encoding="utf-8")
chat_js = (SITE / "js" / "chat.js").read_text(encoding="utf-8")

for token in ("/*__DATA__*/", "/*__KNOWLEDGE_JS__*/", "/*__CHAT_JS__*/"):
    if token not in template:
        raise SystemExit(f"placeholder {token} missing from template")

body = (template
        .replace("/*__DATA__*/", esc_script(data))
        .replace("/*__KNOWLEDGE_JS__*/", esc_script(knowledge_js))
        .replace("/*__CHAT_JS__*/", esc_script(chat_js)))

# ---------------------------------------------------------------- artifact
OUT.mkdir(parents=True, exist_ok=True)
artifact = OUT / "hunger_atlas.html"
artifact.write_text(body, encoding="utf-8")

# ---------------------------------------------------------------- standalone
HEAD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="An interactive globe of global hunger. 987,000 records from five public sources, asking why countries that grow enough food still have starving children.">
<meta name="color-scheme" content="light dark">
<meta property="og:title" content="The Hunger Atlas">
<meta property="og:description" content="Why the world is solving the wrong hunger problem - 165 countries, five data sources.">
<meta property="og:type" content="website">
<link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><text y='.9em' font-size='90'>&#127757;</text></svg>">
<style>html,body{margin:0;padding:0}*,*::before,*::after{box-sizing:border-box}</style>
</head>
<body>
"""
TAIL = "\n</body>\n</html>\n"
full_doc = HEAD + body + TAIL

site_index = ROOT / "index.html"
site_index.write_text(full_doc, encoding="utf-8")

# ---------------------------------------------------------------- deploy dir
(SITE / "data").mkdir(parents=True, exist_ok=True)
(SITE / "index.html").write_text(full_doc, encoding="utf-8")
shutil.copyfile(ROOT / "data" / "processed" / "globe_data.json", SITE / "data" / "globe_data.json")

# ---------------------------------------------------------------- checks
problems = []
if 'charset="utf-8"' not in full_doc:
    problems.append("index.html missing <meta charset='utf-8'> - text will mojibake")
if not full_doc.lstrip().lower().startswith("<!doctype html>"):
    problems.append("index.html missing its doctype")
if "<!doctype" in body.lower():
    problems.append("artifact copy must NOT contain a doctype")
if "window.HungerKB" not in body:
    problems.append("knowledge.js was not inlined")
if "window.HungerChat" not in body:
    problems.append("chat.js was not inlined")
# Written as escapes on purpose. Spelled literally, these mojibake sequences
# get "repaired" by _fix_encoding.py, which then makes this check reject
# perfectly good em dashes. Escapes are immune to that.
MOJIBAKE = (
    "â€”",   # em dash  U+2014 misread as cp1252
    "â€“",   # en dash  U+2013
    "â–²",   # up triangle U+25B2
    "â–¼",   # down triangle U+25BC
    "Â·",         # middle dot U+00B7
)
for bad in MOJIBAKE:
    if bad in full_doc:
        problems.append(f"mojibake {bad!r} present in output")
if problems:
    raise SystemExit("BUILD FAILED:\n  " + "\n  ".join(problems))

print(f"wrote {artifact}")
print(f"  {artifact.stat().st_size:,} bytes   (bare fragment, Artifact host)")
print(f"wrote {site_index}")
print(f"  {site_index.stat().st_size:,} bytes   (standalone document)")
print(f"wrote {SITE / 'index.html'}")
print(f"  deploy folder: {SITE}")
for f in sorted(SITE.rglob("*")):
    if f.is_file():
        print(f"    {f.relative_to(SITE).as_posix():<34} {f.stat().st_size:>9,} bytes")
print("\nchecks: doctype ok - charset ok - no mojibake - knowledge.js + chat.js inlined")
