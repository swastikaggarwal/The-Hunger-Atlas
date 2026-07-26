# Deploy — same stack as the portfolio

> ## ✅ This project is already deployed
>
> **Live:** https://the-hunger-atlas.vercel.app
> **AI:** Llama 3.3 via Groq, answering from `knowledge/hunger-atlas.md`
> **Cost:** ₹0 — Groq free tier + Vercel Hobby
> **Auto-deploy:** every push to `main` on
> [github.com/swastikaggarwal/The-Hunger-Atlas](https://github.com/swastikaggarwal/The-Hunger-Atlas)
>
> The rest of this file is the walkthrough for deploying your own copy, or for
> re-doing any step.

```
hunger-atlas-site/
  index.html                  the whole page, self-contained (743 KB)
  api/chat.js                 Groq backend — key stays server-side
  knowledge/hunger-atlas.md   the AI's source of truth
  js/knowledge.js             offline responder (inlined into index.html)
  js/chat.js                  orchestration (inlined into index.html)
  data/globe_data.json        also a public JSON endpoint
```

**It already works with zero deployment.** Open `index.html` and the ask box
answers from the built-in knowledge base. Deploying only upgrades it from
keyword matching to a real conversational LLM.

---

## Option A — Vercel + Groq (the real AI). ~10 minutes, ₹0

### 1 · Free Groq key

1. https://console.groq.com/keys → sign in with Google
2. **Create API Key** → copy it (starts `gsk_`)

Free tier, no card. Model is `llama-3.3-70b-versatile` — the same one your NISUP
project used.

### 2 · Push to GitHub

```powershell
cd "$env:USERPROFILE\Desktop\hunger-atlas-site"
git init
git add -A
git commit -m "The Hunger Atlas"
git remote add origin https://github.com/YOUR-USERNAME/hunger-atlas.git
git push -u origin main
```

### 3 · Import to Vercel

1. https://vercel.com/new → **Continue with GitHub**
2. Pick `hunger-atlas` → **Import**
3. Framework Preset: **Other**. Leave build command and output directory empty —
   there is nothing to build.
4. **Deploy**

### 4 · Add the key

**Project → Settings → Environment Variables**

| Name | Value | Environments |
|---|---|---|
| `GROQ_API_KEY` | `gsk_…` | Production, Preview, Development |

Then **Deployments → ⋯ → Redeploy**. Environment variables are only picked up on
a fresh build.

### 5 · Confirm it went live

Ask the page a question. The badge beside **"Ask this project anything"** reads:

- **`live AI`** in green → Groq is answering
- **`offline knowledge base`** → the key isn't set, or Groq is unreachable.
  Check Vercel → Deployments → Functions → `api/chat` for the reason.

Your URL: `https://hunger-atlas.vercel.app`

---

## Option B — GitHub Pages / Netlify (no AI)

Serverless functions don't run on either, so `/api/chat` will 404 and the page
falls back to the offline knowledge base. Everything else — globe, all charts,
all 165 countries, per-chart questions — works identically.

- **Netlify:** drag this folder onto https://app.netlify.com/drop
- **GitHub Pages:** push, then Settings → Pages → branch `main`, folder `/ (root)`

Worth knowing: Netlify *does* support functions, but they live in
`netlify/functions/` rather than `api/`. Copy `api/chat.js` there and change the
`ENDPOINT` constant in `js/chat.js` to `/.netlify/functions/chat`.

---

## How the fallback works

```
user asks a question
      │
      ├─ POST /api/chat ──► Groq (llama-3.3-70b) ──► answer     "live AI"
      │        │
      │        └─ 404 / 503 / timeout / no key
      │                    │
      └────────────────────┴──► js/knowledge.js ──► answer     "offline knowledge base"
```

`chat.js` tries the backend once per session. If it fails it stops retrying and
uses the local responder, so there is no repeated delay. **The user never sees an
error** — they get an answer either way.

Country detection always runs locally, because switching the globe is a UI action
that shouldn't depend on a network round-trip or on the model behaving.

---

## Editing what the AI knows

- **`knowledge/hunger-atlas.md`** — what the LLM reads. Edit freely; no rebuild
  needed, the function reads it at request time.
- **`js/knowledge.js`** — the offline responder's chunks. After editing, rerun
  the build so it's re-inlined:

```powershell
cd "$env:USERPROFILE\Desktop\hunger-analytics\src"
python build_globe.py
node test_globe.js ../outputs/hunger_atlas.html
node verify_sync.js
```

The smoke test asserts that **12 known questions still get answered** and that an
unanswerable one **declines instead of inventing** — so a bad edit to the
knowledge base fails the build rather than reaching users.

---

## Swapping Groq for Claude later

In `api/chat.js` change three things:

```js
const ENDPOINT = "https://api.anthropic.com/v1/messages";
const MODEL    = "claude-sonnet-4-5";
// header: "x-api-key": key  +  "anthropic-version": "2023-06-01"
// body:   { model, max_tokens, system: <systemPrompt>, messages: [...] }
// read:   data.content[0].text   instead of data.choices[0].message.content
```

Anthropic takes the system prompt as a top-level `system` field rather than a
message with `role: "system"` — that's the only structural difference.

---

## Cost

| | |
|---|---|
| Groq free tier | ₹0 — generous rate limits, no card |
| Vercel Hobby | ₹0 — includes serverless functions |
| **Total** | **₹0** |

If Groq's rate limit is hit, the page falls back to the offline responder rather
than failing.
