/* ===========================================================================
   api/chat.js — Groq backend (Vercel serverless function)
   ---------------------------------------------------------------------------
   Same setup as the portfolio: llama-3.3-70b-versatile on Groq's free tier via
   the OpenAI-compatible endpoint. The API key lives in a Vercel environment
   variable and NEVER reaches the browser.

   Deploy:
     1. push this repo to GitHub
     2. import it at vercel.com
     3. Settings -> Environment Variables -> GROQ_API_KEY = gsk_...
     4. redeploy

   Get a free key at https://console.groq.com/keys

   To switch to Claude later, change MODEL, ENDPOINT and the auth header —
   the request/response shape is nearly identical.
   =========================================================================== */

const fs = require("fs");
const path = require("path");

const ENDPOINT = "https://api.groq.com/openai/v1/chat/completions";
const MODEL = "llama-3.3-70b-versatile";

let KNOWLEDGE = null;
function loadKnowledge() {
  if (KNOWLEDGE) return KNOWLEDGE;
  const candidates = [
    path.join(process.cwd(), "knowledge", "hunger-atlas.md"),
    path.join(__dirname, "..", "knowledge", "hunger-atlas.md"),
  ];
  for (const p of candidates) {
    try {
      KNOWLEDGE = fs.readFileSync(p, "utf8");
      return KNOWLEDGE;
    } catch (_) { /* try next */ }
  }
  KNOWLEDGE = "";
  return KNOWLEDGE;
}

function systemPrompt(knowledge, pageContext) {
  return `You are the guide to "The Hunger Atlas", a data analytics project on global hunger.

Answer ONLY from the knowledge base below and the live page context. These are
your sole sources of truth.

HARD RULES
- NEVER invent, estimate or round a statistic. If a number is not in your
  sources, say you don't have it.
- Always pair a figure with its source or the model it came from.
- Volunteer the relevant caveat unprompted: the measurement year, the sample
  size, or that the finding is correlational and not causal.
- If asked something outside the project, say so in one sentence and offer what
  you can cover.

STYLE
- Lead with the number, then what it means.
- Short: two or three tight paragraphs, or a handful of bullets. Never an essay.
- Light markdown only: **bold**, bullet lists, \`code\`. No headings, no tables.
- Plain language. If you use a unit like "pp", define it in the same breath.
- Confident and specific. No hedging filler, no "as an AI".

=== LIVE PAGE CONTEXT (what the user is currently looking at) ===
${pageContext || "(nothing selected)"}

=== KNOWLEDGE BASE ===
${knowledge}`;
}

module.exports = async function handler(req, res) {
  if (req.method === "OPTIONS") {
    res.setHeader("Access-Control-Allow-Origin", "*");
    res.setHeader("Access-Control-Allow-Methods", "POST, OPTIONS");
    res.setHeader("Access-Control-Allow-Headers", "Content-Type");
    return res.status(204).end();
  }
  if (req.method !== "POST") {
    return res.status(405).json({ error: "Use POST." });
  }

  const key = process.env.GROQ_API_KEY;
  if (!key) {
    // Deliberate: a clear signal so chat.js falls back to the offline
    // knowledge base instead of showing the user an error.
    return res.status(503).json({
      error: "GROQ_API_KEY is not set. Add it in Vercel > Settings > Environment Variables.",
      fallback: true,
    });
  }

  let body = req.body;
  if (typeof body === "string") { try { body = JSON.parse(body); } catch (_) { body = {}; } }
  const question = (body && body.question ? String(body.question) : "").slice(0, 1000).trim();
  const pageContext = (body && body.context ? String(body.context) : "").slice(0, 4000);
  const history = Array.isArray(body && body.history) ? body.history.slice(-6) : [];

  if (!question) return res.status(400).json({ error: "No question supplied." });

  const messages = [
    { role: "system", content: systemPrompt(loadKnowledge(), pageContext) },
    ...history
      .filter(m => m && (m.role === "user" || m.role === "assistant") && m.content)
      .map(m => ({ role: m.role, content: String(m.content).slice(0, 2000) })),
    { role: "user", content: question },
  ];

  try {
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), 20000);

    const r = await fetch(ENDPOINT, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${key}`,
      },
      body: JSON.stringify({
        model: MODEL,
        messages,
        temperature: 0.2,          // low: this is a factual guide, not a writer
        max_tokens: 700,
        top_p: 0.9,
      }),
      signal: controller.signal,
    });
    clearTimeout(timer);

    if (!r.ok) {
      const detail = await r.text().catch(() => "");
      return res.status(502).json({
        error: `Groq returned ${r.status}`,
        detail: detail.slice(0, 400),
        fallback: true,
      });
    }

    const data = await r.json();
    const answer = data && data.choices && data.choices[0] && data.choices[0].message
      ? data.choices[0].message.content
      : "";

    if (!answer.trim()) {
      return res.status(502).json({ error: "Empty completion.", fallback: true });
    }

    res.setHeader("Cache-Control", "no-store");
    return res.status(200).json({
      answer,
      model: MODEL,
      usage: data.usage || null,
    });
  } catch (err) {
    const aborted = err && err.name === "AbortError";
    return res.status(504).json({
      error: aborted ? "Groq request timed out." : String(err.message || err),
      fallback: true,
    });
  }
};
