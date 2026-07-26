/**
 * Smoke test for hunger_atlas.html
 * -------------------------------------------------------------------------
 * `node --check` only validates SYNTAX. It happily passes a page whose script
 * throws on the first line — which is exactly what shipped once: a <datalist>
 * element was deleted from the HTML while the code filling it stayed, so
 * getElementById returned null and every statement after it silently died.
 *
 * This harness EXECUTES the page script against a minimal DOM shim. Any
 * element the script asks for that does not exist in the HTML is a hard fail,
 * as is any runtime exception.
 *
 * Usage:  node test_globe.js ../outputs/hunger_atlas.html
 */
const fs = require("fs");
const path = require("path");
const vm = require("vm");

const file = process.argv[2] || path.join(__dirname, "..", "outputs", "hunger_atlas.html");
const html = fs.readFileSync(file, "utf8");

// ---- 1. every id present in the markup -----------------------------------
const realIds = new Set([...html.matchAll(/\sid="([^"]+)"/g)].map(m => m[1]));
console.log(`ids declared in HTML: ${[...realIds].join(", ")}`);

// ---- 2. pull out payload + script ----------------------------------------
const payloadMatch = html.match(/<script id="payload" type="application\/json">([\s\S]*?)<\/script>/);
if (!payloadMatch) { console.error("FAIL: payload script tag not found"); process.exit(1); }
const payloadText = payloadMatch[1];

// three script blocks now, run in document order: knowledge base, chat
// orchestration, then the atlas itself
function block(id) {
  const m = html.match(new RegExp(`<script id="${id}"[^>]*>([\\s\\S]*?)<\\/script>`));
  if (!m) { console.error(`FAIL: <script id="${id}"> not found`); process.exit(1); }
  return m[1];
}
const kbCode = block("kb");
const chatCode = block("chatjs");
const code = block("atlas");

// ---- 3. DOM shim ---------------------------------------------------------
const asked = new Set();
const missing = [];
const listeners = {};

function makeEl(id) {
  const el = {
    id,
    innerHTML: "", textContent: id === "payload" ? payloadText : "",
    value: "", hidden: false, style: {}, dataset: {},
    clientWidth: 640, clientHeight: 640,
    classList: { add(){}, remove(){}, toggle(){}, contains(){ return false; } },
    addEventListener(ev, fn) { (listeners[id] ||= {})[ev] = fn; },
    removeEventListener(){}, setAttribute(){}, getAttribute(){ return null; },
    appendChild(){}, remove(){}, blur(){}, focus(){},
    setPointerCapture(){}, releasePointerCapture(){},
    getBoundingClientRect: () => ({ left: 0, top: 0, width: 640, height: 640 }),
    getContext: () => ctx2d,
    // real elements have these; the shim needs them too or it reports
    // failures the browser would never hit
    querySelector: () => makeEl("child"),
    querySelectorAll: () => [],
    children: [], parentNode: null,
  };
  return el;
}

const noop = () => {};
const ctx2d = new Proxy({}, {
  get(_, prop) {
    if (prop === "canvas") return { width: 640, height: 640 };
    if (prop === "createRadialGradient" || prop === "createLinearGradient")
      return () => ({ addColorStop: noop });
    if (prop === "measureText") return () => ({ width: 10 });
    return noop;
  },
  set() { return true; },
});

const els = {};
const document = {
  getElementById(id) {
    asked.add(id);
    if (!realIds.has(id)) { missing.push(id); return null; }
    return (els[id] ||= makeEl(id));
  },
  querySelector: () => null,
  querySelectorAll: () => [],
  createElement: () => makeEl("tmp"),
  documentElement: { style: {} },
  addEventListener: noop,
};

let rafCount = 0;
let fetchCalls = 0;
const sandbox = {
  document, console,
  JSON, Math, Object, Array, String, Number, Boolean, Date, Set, Map, Proxy, RegExp,
  Promise, Error, isNaN, parseFloat, parseInt, encodeURIComponent, decodeURIComponent,
  performance: { now: () => 0 },
  devicePixelRatio: 1,
  matchMedia: () => ({ matches: false, addEventListener: noop }),
  requestAnimationFrame: (fn) => { if (rafCount++ < 2) fn(0); return rafCount; },
  addEventListener: noop,
  setTimeout: (fn) => { if (typeof fn === "function") fn(); return 0; },
  clearTimeout: noop,
  // No backend in the test harness. Rejecting here exercises the offline
  // fallback path, which is the one that must never break.
  fetch: () => { fetchCalls++; return Promise.reject(new Error("no backend in test")); },
  AbortController: class { constructor() { this.signal = {}; } abort() {} },
};
sandbox.window = sandbox;
sandbox.globalThis = sandbox;

// ---- 4. run --------------------------------------------------------------
let failed = false;
try {
  vm.createContext(sandbox);
  new vm.Script(kbCode, { filename: "knowledge.js" }).runInContext(sandbox, { timeout: 20000 });
  new vm.Script(chatCode, { filename: "chat.js" }).runInContext(sandbox, { timeout: 20000 });
  new vm.Script(code, { filename: "hunger_atlas.js" }).runInContext(sandbox, { timeout: 20000 });
} catch (err) {
  console.error("\nFAIL: script threw at runtime");
  console.error("  " + err.message);
  if (err.stack) console.error(err.stack.split("\n").slice(1, 4).join("\n"));
  failed = true;
}

// ---- 5. report -----------------------------------------------------------
console.log(`\nelements requested: ${[...asked].join(", ")}`);
if (missing.length) {
  console.error(`\nFAIL: script requested ${missing.length} element(s) NOT in the HTML:`);
  missing.forEach(id => console.error(`  #${id}  <-- getElementById returns null`));
  failed = true;
}

// did the page actually produce output?
const readout = els["readout"];
const grid = els["dashgrid"];
const metric = els["metric"];
if (!failed) {
  const checks = [
    ["country readout rendered", readout && readout.innerHTML.length > 400],
    ["dashboard grid rendered", grid && grid.innerHTML.length > 2000],
    ["metric dropdown filled", metric && metric.innerHTML.includes("<option")],
    ["country datalist filled", els["countries"] && els["countries"].innerHTML.includes("<option")],
    ["charts contain <svg>", grid && grid.innerHTML.includes("<svg")],
  ];
  console.log("");
  for (const [name, ok] of checks) {
    console.log(`  ${ok ? "PASS" : "FAIL"}  ${name}`);
    if (!ok) failed = true;
  }
  if (grid) {
    const svgs = (grid.innerHTML.match(/<svg/g) || []).length;
    console.log(`\n  dashboard SVG charts rendered: ${svgs}`);
    console.log(`  readout HTML: ${readout.innerHTML.length.toLocaleString()} chars`);
  }

  // ---- 6. does the page actually REACT to selecting another country? -----
  // Regression guard: the dashboards were once static and ignored the
  // selection entirely, which looked like the page was broken.
  const title = els["dashTitle"];
  const claim = els["heroClaim"], kpis = els["heroKpis"];
  const before = {
    dash: grid.innerHTML, readout: readout.innerHTML,
    title: title && title.textContent,
    claim: claim && claim.innerHTML, kpis: kpis && kpis.innerHTML,
  };
  const fire = listeners["search"] && listeners["search"]["change"];
  if (!fire) {
    console.error("\nFAIL: no change handler bound to the search box");
    failed = true;
  } else {
    try {
      els["search"].value = "Iran, Islamic Rep.";
      fire({ target: els["search"] });
    } catch (err) {
      console.error("\nFAIL: selecting a country threw: " + err.message);
      failed = true;
    }
    const reactChecks = [
      ["hero headline updates on selection", claim && claim.innerHTML !== before.claim],
      ["hero KPI tiles update on selection", kpis && kpis.innerHTML !== before.kpis],
      ["new country name appears in headline", claim && /Iran/.test(claim.innerHTML)],
      ["dashboard title updates on selection", title && title.textContent !== before.title],
      ["dashboard charts rebuild on selection", grid.innerHTML !== before.dash],
      ["country readout rebuilds on selection", readout.innerHTML !== before.readout],
      ["new country name appears in readout", /Iran/.test(readout.innerHTML)],
      ["new country name appears in dashboards", /Iran/.test(grid.innerHTML)],
    ];
    console.log("");
    for (const [name, ok] of reactChecks) {
      console.log(`  ${ok ? "PASS" : "FAIL"}  ${name}`);
      if (!ok) failed = true;
    }
    if (title) console.log(`\n  title: "${before.title}"  ->  "${title.textContent}"`);
  }

  // ---- 7. the ask layer, with NO backend (the fallback path) --------------
  console.log("\n  --- ask anything (offline fallback) ---");
  const answerEl = els["askAnswer"], stateEl = els["askState"], chipsEl = els["askChips"];
  const askSubmit = listeners["askForm"] && listeners["askForm"]["submit"];
  const askChecks = [];

  askChecks.push(["knowledge base loaded", !!sandbox.window.HungerKB]);
  askChecks.push(["chat orchestrator loaded", !!sandbox.window.HungerChat]);
  askChecks.push(["preset chips rendered", chipsEl && chipsEl.innerHTML.includes("chipbtn")]);
  askChecks.push(["submit handler bound", !!askSubmit]);

  if (sandbox.window.HungerKB) {
    const KB = sandbox.window.HungerKB;
    const cases = [
      ["what is this project about", /987,000|five public sources/i],
      ["what techniques did you use", /standardised|VIF|k-means/i],
      ["what are the data sources", /FAOSTAT|World Bank/i],
      ["what steps did you follow", /Define the problem|seven steps/i],
      ["why doesn't growing more food help", /0\.028|not significant/i],
      ["what are the limitations", /[Cc]orrelational/],
      ["what does pp mean", /percentage points/i],
      ["explain it simply", /mothers problem|too thin/i],
      ["what should be done", /production problem|before pregnancy/i],
      ["is the global hunger index wrong", /anaemia is not|0\.552/i],
      ["which season is worst", /November|56 pp/i],
      ["tell me about the clusters", /Enough food, wrong food/i],
    ];
    let kbFail = 0;
    for (const [q, re] of cases) {
      const a = KB.answer(q, {});
      const ok = a && !a.unmatched && re.test(a.html);
      if (!ok) { kbFail++; console.log(`      MISS  "${q}"  -> ${a ? a.title : "null"}`); }
    }
    askChecks.push([`${cases.length} knowledge questions answered`, kbFail === 0]);

    // an unanswerable question must say so, not invent
    const nonsense = KB.answer("what is the airspeed velocity of an unladen swallow", {});
    askChecks.push(["unknown question declines honestly",
      nonsense && nonsense.unmatched === true && /won't invent/i.test(nonsense.html)]);
  }

  for (const [name, ok] of askChecks) {
    console.log(`  ${ok ? "PASS" : "FAIL"}  ${name}`);
    if (!ok) failed = true;
  }
  console.log(`\n  fetch attempts made: ${fetchCalls} (0 expected until a question is asked)`);
}

console.log(failed ? "\nSMOKE TEST FAILED" : "\nSMOKE TEST PASSED");
process.exit(failed ? 1 : 0);
