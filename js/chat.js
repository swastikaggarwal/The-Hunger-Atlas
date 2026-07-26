/* ===========================================================================
   chat.js — ask-anything orchestration for The Hunger Atlas
   ---------------------------------------------------------------------------
   Same pattern as the portfolio:

     1. try  POST /api/chat   → Groq (llama-3.3-70b-versatile), key server-side
     2. if that fails for ANY reason → fall back to js/knowledge.js

   So the page answers questions when deployed to Vercel with a GROQ_API_KEY,
   AND when opened as a plain file with no backend at all. The fallback is not a
   degraded mode you should hide — it is why the page never appears broken.

   The chat is wired into the atlas: if a question names a country, the globe,
   the readout and every dashboard switch to it.
   =========================================================================== */
(function () {
  "use strict";

  const ENDPOINT = "/api/chat";
  let apiAvailable = null;      // null = untried, true/false once known
  const history = [];           // [{role, content}] for LLM context

  /* --------------------------------------------------------------- helpers */
  const esc = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");

  function mdToHtml(md) {
    // The LLM is told to answer in light markdown. Convert the small subset we
    // allow; everything else is escaped so a reply can never inject markup.
    let t = esc(md);
    t = t.replace(/```([\s\S]*?)```/g, (_, c) => `<pre>${c.trim()}</pre>`);
    t = t.replace(/\*\*([^*]+)\*\*/g, "<b>$1</b>");
    t = t.replace(/(^|[\s(])\*([^*\n]+)\*/g, "$1<i>$2</i>");
    t = t.replace(/`([^`]+)`/g, "<code>$1</code>");
    const lines = t.split("\n");
    let out = "", inList = false;
    for (const ln of lines) {
      const li = ln.match(/^\s*[-•*]\s+(.*)$/) || ln.match(/^\s*\d+[.)]\s+(.*)$/);
      if (li) {
        if (!inList) { out += "<ul>"; inList = true; }
        out += `<li>${li[1]}</li>`;
      } else {
        if (inList) { out += "</ul>"; inList = false; }
        if (ln.trim()) out += `<p>${ln}</p>`;
      }
    }
    if (inList) out += "</ul>";
    return out || `<p>${t}</p>`;
  }

  /* ---------------------------------------------------------- the LLM call */
  async function askApi(question, contextBlock) {
    const res = await fetch(ENDPOINT, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        question,
        context: contextBlock,
        history: history.slice(-6),
      }),
    });
    if (!res.ok) throw new Error("api " + res.status);
    const data = await res.json();
    if (!data || !data.answer) throw new Error("empty answer");
    return data.answer;
  }

  /* ------------------------------------------------------------ public API */
  const Chat = {
    /**
     * ctx supplies everything the answerer needs from the page:
     *   countryNames  : [names]
     *   countryAnswer : name -> {title, html, chips}
     *   selected      : () -> current country name
     *   contextBlock  : () -> short factual string about the current selection,
     *                   handed to the LLM so it can answer about what's on screen
     *   onCountry     : name -> switch the page to that country
     */
    async ask(question, ctx) {
      question = String(question || "").trim();
      if (!question) return null;

      // The offline responder runs FIRST for country detection, because
      // switching the page is a UI action the LLM shouldn't be trusted with.
      const local = window.HungerKB ? window.HungerKB.answer(question, ctx) : null;
      if (local && local.country && ctx.onCountry) ctx.onCountry(local.country);

      // Try the real model unless we already know it isn't there
      if (apiAvailable !== false) {
        try {
          const block = ctx.contextBlock ? ctx.contextBlock() : "";
          const raw = await askApi(question, block);
          apiAvailable = true;
          history.push({ role: "user", content: question });
          history.push({ role: "assistant", content: raw });
          return {
            title: null,
            html: mdToHtml(raw),
            chips: (local && local.chips) || [],
            source: "groq",
            country: local && local.country,
          };
        } catch (err) {
          apiAvailable = false;   // don't retry on every keystroke
          console.info("Hunger Atlas: /api/chat unavailable, using offline knowledge base.", err.message);
        }
      }

      return local;
    },

    /** Has the backend been reached in this session? null until first attempt. */
    apiState() { return apiAvailable; },
  };

  if (typeof window !== "undefined") window.HungerChat = Chat;
})();
