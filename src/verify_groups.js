/**
 * Group / continent handling:
 *   continent vs continent   "Asia vs Europe"
 *   continent vs country     "Asia vs China"
 *   income band vs band      "rich countries vs poor countries"
 *   a group on its own       "tell me about Africa"
 *
 * Also checks the aggregation is population-weighted rather than a plain mean,
 * and that every chart card carries a "What this says" conclusion.
 */
const fs = require("fs");
const path = require("path");
const vm = require("vm");

const html = fs.readFileSync(path.join(__dirname, "..", "outputs", "hunger_atlas.html"), "utf8");
const ids = new Set([...html.matchAll(/\sid="([^"]+)"/g)].map(m => m[1]));
const payload = html.match(/<script id="payload" type="application\/json">([\s\S]*?)<\/script>/)[1];
const grab = id => {
  const m = html.match(new RegExp(`<script id="${id}"[^>]*>([\\s\\S]*?)<\\/script>`));
  if (!m) { console.error(`FAIL: script #${id} not found`); process.exit(1); }
  return m[1];
};

const els = {}, L = {}, noop = () => {};
const ctx2d = new Proxy({}, { get(_, p) {
  if (p === "canvas") return { width: 640, height: 640 };
  if (p === "createRadialGradient" || p === "createLinearGradient") return () => ({ addColorStop: noop });
  if (p === "measureText") return () => ({ width: 10 });
  return noop; }, set() { return true; } });
const mk = id => ({ id, innerHTML: id === "payload" ? payload : "",
  textContent: id === "payload" ? payload : "", value: "", hidden: false, style: {},
  clientWidth: 640, clientHeight: 640,
  classList: { add: noop, remove: noop, toggle: noop, contains: () => false },
  addEventListener(e, f) { (L[id] ||= {})[e] = f; },
  removeEventListener: noop, setAttribute: noop, getAttribute: () => null,
  appendChild: noop, remove: noop, blur: noop, focus: noop, scrollIntoView: noop,
  setPointerCapture: noop, releasePointerCapture: noop,
  getBoundingClientRect: () => ({ left: 0, top: 0, width: 640, height: 640 }),
  getContext: () => ctx2d, querySelector: () => mk("x"), querySelectorAll: () => [], closest: () => null });
const document = { getElementById: i => ids.has(i) ? (els[i] ||= mk(i)) : null,
  querySelector: () => mk("q"), querySelectorAll: () => [], createElement: () => mk("t"),
  documentElement: { style: {} }, addEventListener: noop };
let raf = 0;
const sb = { document, console: { log: noop, error: console.error, warn: noop, info: noop },
  JSON, Math, Object, Array, String, Number, Boolean, Date, Set, Map, Proxy, RegExp, Promise, Error,
  isNaN, isFinite, parseFloat, parseInt, performance: { now: () => 0 }, devicePixelRatio: 1,
  innerWidth: 1400, innerHeight: 900,
  matchMedia: () => ({ matches: false, addEventListener: noop }),
  requestAnimationFrame: f => { if (raf++ < 2) f(0); return raf; },
  addEventListener: noop, setTimeout: f => { if (typeof f === "function") f(); return 0; },
  clearTimeout: noop, fetch: () => Promise.reject(new Error("no backend")),
  AbortController: class { constructor() { this.signal = {}; } abort() {} } };
sb.window = sb; sb.globalThis = sb;
vm.createContext(sb);
for (const id of ["kb", "chatjs", "atlas"])
  new vm.Script(grab(id), { filename: id + ".js" }).runInContext(sb, { timeout: 30000 });

const fire = L["askForm"] && L["askForm"]["submit"];
if (!fire) { console.error("FAIL: ask form not wired"); process.exit(1); }
async function ask(q) {
  els["askInput"].value = q;
  fire({ preventDefault: noop, target: els["askForm"] });
  for (let i = 0; i < 4; i++) await new Promise(r => setImmediate(r));
  return els["askAnswer"].innerHTML;
}

let failed = false;
const check = (name, ok, extra) => {
  console.log(`  ${ok ? "PASS" : "FAIL"}  ${name}${extra ? "   " + extra : ""}`);
  if (!ok) failed = true;
};

(async () => {
  console.log("GROUP / CONTINENT SUPPORT\n");

  console.log("1. comparisons involving groups");
  console.log("-".repeat(72));
  const CASES = [
    ["compare asia and europe", ["Asia", "Europe"], "continent vs continent"],
    ["asia vs china", ["Asia", "China"], "continent vs country"],
    ["africa versus europe", ["Africa", "Europe"], "continent vs continent"],
    ["india vs africa", ["India", "Africa"], "country vs continent"],
    ["compare south asia and sub-saharan africa", ["South Asia", "Sub-Saharan Africa"], "region vs region"],
    ["rich countries vs poor countries", ["Rich countries", "Poor countries"], "income band"],
  ];
  for (const [q, want, kind] of CASES) {
    const a = await ask(q);
    const named = want.every(n => a.includes(n));
    const hasTable = /<table/.test(a);
    const hasVerdict = /Verdict/.test(a);
    const weighted = /weighted by population/.test(a) || want.every(n => !n.match(/Asia|Europe|Africa|countries/));
    check(`${q.padEnd(44)}`, named && hasTable && hasVerdict && weighted, `(${kind})`);
  }

  console.log("\n2. a group on its own");
  console.log("-".repeat(72));
  for (const q of ["tell me about africa", "what about europe", "tell me about south asia"]) {
    const a = await ask(q);
    check(q.padEnd(44), /<table/.test(a) && /weighted by population/.test(a) && a.length > 600);
  }

  console.log("\n3. aggregation is population-weighted, not a plain mean");
  console.log("-".repeat(72));
  const D = JSON.parse(payload);
  const inRegion = Object.keys(D.facts).filter(i =>
    D.facts[i].region === "South Asia" && D.facts[i].ind.wasting_u5_pct && D.facts[i].ind.population_total);
  let num = 0, den = 0, plain = 0, n = 0;
  for (const i of inRegion) {
    const w = D.facts[i].ind.wasting_u5_pct.v, p = D.facts[i].ind.population_total.v;
    num += w * p; den += p; plain += w; n++;
  }
  const weighted = num / den, mean = plain / n;
  const a = await ask("tell me about south asia");
  const printed = (a.match(/Child wasting[\s\S]{0,120}?>([\d.]+)%/) || [])[1];
  const near = v => printed && Math.abs(parseFloat(printed) - v) < 0.35;
  console.log(`     population-weighted = ${weighted.toFixed(2)}%   plain mean = ${mean.toFixed(2)}%   page shows = ${printed}%`);
  check("uses the population-weighted figure", near(weighted) && !(near(mean) && !near(weighted)));

  console.log("\n4. every chart card carries a conclusion");
  console.log("-".repeat(72));
  await ask("tell me about india");
  const grid = els["dashgrid"].innerHTML;
  const cards = (grid.match(/class="card"/g) || []).length;
  const verdicts = (grid.match(/class="verdict"/g) || []).length;
  const miniAsks = (grid.match(/class="mini-ask"/g) || []).length;
  const miniAns = (grid.match(/class="mini-answer"/g) || []).length;
  check(`conclusion on every card`, cards > 0 && verdicts === cards, `${verdicts}/${cards}`);
  check(`question box on every card`, miniAsks === cards, `${miniAsks}/${cards}`);
  check(`in-place answer area on every card`, miniAns === cards, `${miniAns}/${cards}`);

  console.log(failed ? "\nGROUP TEST FAILED" : "\nGROUP TEST PASSED");
  process.exit(failed ? 1 : 0);
})();
