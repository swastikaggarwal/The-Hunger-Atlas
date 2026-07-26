/**
 * Does asking for a comparison actually rebuild the CHARTS for both countries,
 * or only the text answer? (It used to only do the text.)
 */
const fs = require("fs");
const path = require("path");
const vm = require("vm");

const html = fs.readFileSync(path.join(__dirname, "..", "outputs", "hunger_atlas.html"), "utf8");
const realIds = new Set([...html.matchAll(/\sid="([^"]+)"/g)].map(m => m[1]));
const payload = html.match(/<script id="payload" type="application\/json">([\s\S]*?)<\/script>/)[1];
const grab = id => html.match(new RegExp(`<script id="${id}"[^>]*>([\\s\\S]*?)<\\/script>`))[1];

const els = {}, listeners = {};
const noop = () => {};
const ctx2d = new Proxy({}, { get(_, p) {
  if (p === "canvas") return { width: 640, height: 640 };
  if (p === "createRadialGradient" || p === "createLinearGradient") return () => ({ addColorStop: noop });
  if (p === "measureText") return () => ({ width: 10 });
  return noop; }, set() { return true; } });
const makeEl = id => ({ id, innerHTML: id === "payload" ? payload : "", textContent: id === "payload" ? payload : "",
  value: "", hidden: false, style: {}, clientWidth: 640, clientHeight: 640,
  classList: { add: noop, remove: noop, toggle: noop, contains: () => false },
  addEventListener(ev, fn) { (listeners[id] ||= {})[ev] = fn; },
  removeEventListener: noop, setAttribute: noop, getAttribute: () => null,
  appendChild: noop, remove: noop, blur: noop, focus: noop,
  setPointerCapture: noop, releasePointerCapture: noop,
  getBoundingClientRect: () => ({ left: 0, top: 0, width: 640, height: 640 }),
  getContext: () => ctx2d, querySelector: () => makeEl("x"), querySelectorAll: () => [],
  scrollIntoView: noop, closest: () => null });
const document = {
  getElementById: id => realIds.has(id) ? (els[id] ||= makeEl(id)) : null,
  querySelector: () => makeEl("q"), querySelectorAll: () => [], createElement: () => makeEl("t"),
  documentElement: { style: {} }, addEventListener(ev, fn) { (listeners.__doc ||= {})[ev] = fn; },
};
let raf = 0;
const sandbox = { document, console: { log: noop, error: console.error, warn: noop, info: noop },
  JSON, Math, Object, Array, String, Number, Boolean, Date, Set, Map, Proxy, RegExp, Promise, Error,
  isNaN, parseFloat, parseInt, encodeURIComponent, decodeURIComponent,
  performance: { now: () => 0 }, devicePixelRatio: 1, innerWidth: 1400, innerHeight: 900,
  matchMedia: () => ({ matches: false, addEventListener: noop }),
  requestAnimationFrame: fn => { if (raf++ < 2) fn(0); return raf; },
  addEventListener: noop, setTimeout: fn => { if (typeof fn === "function") fn(); return 0; },
  clearTimeout: noop, fetch: () => Promise.reject(new Error("no backend")),
  AbortController: class { constructor() { this.signal = {}; } abort() {} } };
sandbox.window = sandbox; sandbox.globalThis = sandbox;
vm.createContext(sandbox);
for (const id of ["kb", "chatjs", "atlas"])
  new vm.Script(grab(id), { filename: id + ".js" }).runInContext(sandbox, { timeout: 30000 });

const askSubmit = listeners["askForm"] && listeners["askForm"]["submit"];
if (!askSubmit) { console.error("FAIL: ask form not wired"); process.exit(1); }

async function ask(q) {
  els["askInput"].value = q;
  askSubmit({ preventDefault: noop, target: els["askForm"] });
  await new Promise(r => setImmediate(r));
  await new Promise(r => setImmediate(r));
  await new Promise(r => setImmediate(r));
}

const CASES = [
  ["compare russia and china", ["Russian Federation", "China"]],
  ["india versus bangladesh", ["India", "Bangladesh"]],
  ["how do vietnam and laos stack up", ["Viet Nam", "Lao PDR"]],
  ["kenya vs rwanda", ["Kenya", "Rwanda"]],
];

(async () => {
  let failed = false;
  console.log("COMPARISON MODE — do the CHARTS rebuild for both countries?\n");
  console.log("question                          answer  title   charts  legend  scatter");
  console.log("-".repeat(78));

  for (const [q, want] of CASES) {
    await ask(q);
    const ans = els["askAnswer"].innerHTML;
    const grid = els["dashgrid"].innerHTML;
    const title = els["dashTitle"].textContent || "";

    const r = {
      answer:  want.every(n => ans.includes(n)) && /Verdict/.test(ans),
      title:   want.every(n => title.includes(n)),
      charts:  want.every(n => grid.includes(n)),
      legend:  (grid.match(/class="swatch"/g) || []).length >= 2,
      scatter: /stroke-dasharray="4 3"/.test(grid),   // the connector line
    };
    const m = v => v ? " ok " : "MISS";
    if (!Object.values(r).every(Boolean)) failed = true;
    console.log(`${q.padEnd(34)}${m(r.answer)}   ${m(r.title)}   ${m(r.charts)}   ${m(r.legend)}   ${m(r.scatter)}`);
  }

  // and selecting a single country afterwards must LEAVE comparison mode
  await ask("tell me about norway");
  const backSingle = (els["dashTitle"].textContent || "").includes("in context");
  console.log(`\n  returns to single-country mode afterwards: ${backSingle ? "ok" : "MISS"}`);
  if (!backSingle) failed = true;

  console.log(failed ? "\nCOMPARISON TEST FAILED" : "\nCOMPARISON TEST PASSED");
  process.exit(failed ? 1 : 0);
})();
