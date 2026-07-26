# Publishing to GitHub + free github.io website

The repo is already initialised and committed locally on branch `main`
(69 files, 3.5 MB). These are the only steps left.

---

## 1 · Create the empty repo on GitHub

Go to **https://github.com/new** and set:

| Field | Value |
|---|---|
| Repository name | `hunger-atlas` |
| Description | *Why the world is solving the wrong hunger problem — 987k records, 5 sources* |
| Visibility | **Public** (required for free GitHub Pages) |
| Initialize with README | **leave unticked** — we already have one |
| .gitignore / licence | **None** — we already have both |

Click **Create repository**. Do not add any files on the web page.

---

## 2 · Push

Copy your new repo URL, then in PowerShell:

```powershell
cd "$env:USERPROFILE\Desktop\hunger-analytics"
git remote add origin https://github.com/YOUR-USERNAME/hunger-atlas.git
git push -u origin main
```

Replace `YOUR-USERNAME`. Git will open a browser to authenticate the first time.

> If it says *"remote origin already exists"*, use
> `git remote set-url origin https://github.com/YOUR-USERNAME/hunger-atlas.git`

---

## 3 · Turn on the website

1. On your repo page: **Settings** → **Pages** (left sidebar)
2. Under **Build and deployment → Source**, choose **Deploy from a branch**
3. Branch: **`main`**, folder: **`/ (root)`**
4. **Save**

Wait 1–2 minutes. Your site is then live at:

```
https://YOUR-USERNAME.github.io/hunger-atlas/
```

That serves `index.html` — the full interactive globe, self-contained, no build step.

---

## 4 · You also get a free JSON endpoint

Because `data/processed/globe_data.json` is committed, it's fetchable:

```
https://YOUR-USERNAME.github.io/hunger-atlas/data/processed/globe_data.json
```

That's 165 countries with geometry, indicators, model residuals and cluster
assignments — usable from any other project:

```javascript
const res  = await fetch("https://YOUR-USERNAME.github.io/hunger-atlas/data/processed/globe_data.json");
const data = await res.json();
console.log(data.facts.IND.ind.wasting_u5_pct);   // { v: 18.7, y: 2020, ... }
```

---

## Adding live APIs later

The page is static, which is why it's free to host. To pull live data in, add a
`fetch` inside the page script. Two caveats:

- **CORS** — the API must send `Access-Control-Allow-Origin`. The World Bank and
  Our World in Data do; FAOSTAT bulk downloads do not, so those stay pre-baked.
- **No secrets** — anything in the page is public. A key-protected API needs a
  tiny proxy (Cloudflare Workers / Vercel free tier), not GitHub Pages.

Example — live World Bank figure, no key needed:

```javascript
async function liveWasting(iso3) {
  const url = `https://api.worldbank.org/v2/country/${iso3}` +
              `/indicator/SH.STA.WAST.ZS?format=json&per_page=100`;
  const [, rows] = await (await fetch(url)).json();
  const latest = rows.find(r => r.value !== null);
  return latest && { value: latest.value, year: +latest.date };
}
```

---

## Updating the site after a change

```powershell
cd "$env:USERPROFILE\Desktop\hunger-analytics\src"
python build_globe.py          # rewrites index.html
node test_globe.js ../outputs/hunger_atlas.html   # fast gate
node verify_sync.js            # full 165-country check

cd ..
git add -A
git commit -m "describe the change"
git push
```

GitHub Pages redeploys in about a minute. **Run both tests before pushing** —
they exist because a single missing HTML element once blanked the whole page.

---

## Suggested repo polish

**Topics** (Settings → General, or the ⚙ next to About):
`data-analysis` · `python` · `sql-server` · `power-bi` · `data-visualization` ·
`global-health` · `pandas` · `statistics`

**About → Website:** paste your `github.io` URL so it appears at the top right.

**Pin it** on your profile: profile → Customize your pins → tick `hunger-atlas`.
