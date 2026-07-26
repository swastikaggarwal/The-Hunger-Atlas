/**
 * Full verification of hunger_atlas.html
 * -------------------------------------------------------------------------
 * Three things are checked, for many countries, rather than assumed:
 *
 *   1. SYNCHRONISATION  - when a country is selected, which regions of the
 *                         page actually rebuild around it?
 *   2. DATA CORRECTNESS - do the numbers printed on screen match the values
 *                         in globe_data.json for that country?
 *   3. LABEL COLLISION  - do any two <text> elements inside one SVG overlap?
 *                         (Estimated from x/y/font-size and character count.)
 *
 * Usage: node verify_sync.js
 */
const fs = require("fs");
const path = require("path");
const vm = require("vm");

const FILE = path.join(__dirname, "..", "outputs", "hunger_atlas.html");
const html = fs.readFileSync(FILE, "utf8");

const realIds = new Set([...html.matchAll(/\sid="([^"]+)"/g)].map(m => m[1]));
const payload = html.match(/<script id="payload" type="application\/json">([\s\S]*?)<\/script>/)[1];
const DATA = JSON.parse(payload);
const grab = (id) => {
  const m = html.match(new RegExp(`<script id="${id}"[^>]*>([\\s\\S]*?)<\\/script>`));
  if (!m) { console.error(`FAIL: <script id="${id}"> not found`); process.exit(1); }
  return m[1];
};
const kbCode = grab("kb"), chatCode = grab("chatjs"), code = grab("atlas");

// ---------------------------------------------------------------- DOM shim
const els = {}, listeners = {};
const noop = () => {};
const ctx2d = new Proxy({}, {
  get(_, p) {
    if (p === "canvas") return { width: 640, height: 640 };
    if (p === "createRadialGradient" || p === "createLinearGradient") return () => ({ addColorStop: noop });
    if (p === "measureText") return () => ({ width: 10 });
    return noop;
  },
  set() { return true; },
});
function makeEl(id) {
  return {
    id, innerHTML: id === "payload" ? payload : "", textContent: id === "payload" ? payload : "",
    value: "", hidden: false, style: {}, clientWidth: 640, clientHeight: 640,
    classList: { add: noop, remove: noop, toggle: noop, contains: () => false },
    addEventListener(ev, fn) { (listeners[id] ||= {})[ev] = fn; },
    removeEventListener: noop, setAttribute: noop, getAttribute: () => null,
    appendChild: noop, remove: noop, blur: noop, focus: noop,
    setPointerCapture: noop, releasePointerCapture: noop,
    getBoundingClientRect: () => ({ left: 0, top: 0, width: 640, height: 640 }),
    getContext: () => ctx2d, querySelector: () => makeEl("child"), querySelectorAll: () => [],
  };
}
const document = {
  getElementById(id) { return realIds.has(id) ? (els[id] ||= makeEl(id)) : null; },
  querySelector: () => null, querySelectorAll: () => [], createElement: () => makeEl("t"),
  documentElement: { style: {} }, addEventListener: noop,
};
let raf = 0;
const sandbox = {
  document, console: { log: noop, error: console.error, warn: noop, info: noop },
  JSON, Math, Object, Array, String, Number, Boolean, Date, Set, Map, Proxy, isNaN, parseFloat, parseInt, RegExp,
  Promise, Error, encodeURIComponent, decodeURIComponent,
  performance: { now: () => 0 }, devicePixelRatio: 1,
  matchMedia: () => ({ matches: false, addEventListener: noop }),
  requestAnimationFrame: (fn) => { if (raf++ < 2) fn(0); return raf; },
  addEventListener: noop,
  setTimeout: (fn) => { if (typeof fn === "function") fn(); return 0; },
  clearTimeout: noop,
  fetch: () => Promise.reject(new Error("no backend")),
  AbortController: class { constructor() { this.signal = {}; } abort() {} },
};
sandbox.window = sandbox; sandbox.globalThis = sandbox;
vm.createContext(sandbox);
new vm.Script(kbCode, { filename: "knowledge.js" }).runInContext(sandbox, { timeout: 30000 });
new vm.Script(chatCode, { filename: "chat.js" }).runInContext(sandbox, { timeout: 30000 });
new vm.Script(code, { filename: "atlas.js" }).runInContext(sandbox, { timeout: 30000 });

// ---------------------------------------------------------------- helpers
const fire = listeners["search"]["change"];
function selectCountry(name) {
  els["search"].value = name;
  fire({ target: els["search"] });
}
const region = {
  hero:    () => els["heroClaim"].innerHTML + els["heroKpis"].innerHTML,
  readout: () => els["readout"].innerHTML,
  dash:    () => els["dashgrid"].innerHTML,
  title:   () => els["dashTitle"].textContent,
  badge:   () => els["nowsel"].innerHTML,
};
const strip = s => s.replace(/<[^>]+>/g, " ").replace(/&[a-z]+;/g, " ").replace(/\s+/g, " ");

// ---------------------------------------------------------------- 1. SYNC
console.log("=".repeat(78));
console.log("1. SYNCHRONISATION  — does each region rebuild when a country is picked?");
console.log("=".repeat(78));

// EVERY country that is both clickable on the globe and present in the facts.
const TEST = Object.keys(DATA.facts)
  .filter(iso => DATA.shapes[iso])
  .map(iso => DATA.facts[iso].name)
  .sort();
console.log(`testing ALL ${TEST.length} selectable countries\n`);

// India is the boot-time selection, so selecting it first would legitimately
// change nothing. Move off it before the loop so every case is a real change.
selectCountry("Kenya");
let syncFail = 0;
const syncProblems = [];
for (const c of TEST) {
  const before = { hero: region.hero(), readout: region.readout(), dash: region.dash(), title: region.title() };
  selectCountry(c);
  const key = c.split(",")[0].split("(")[0].trim();
  const r = {
    hero:    region.hero()    !== before.hero,
    readout: region.readout() !== before.readout,
    dash:    region.dash()    !== before.dash,
    title:   region.title()   !== before.title,
    badge:   region.badge().includes(key),
    named:   strip(region.dash()).includes(key),
  };
  const missing = Object.entries(r).filter(([, v]) => !v).map(([k]) => k);
  if (missing.length) { syncFail++; syncProblems.push(`${c.padEnd(34)} did not update: ${missing.join(", ")}`); }
}
if (syncProblems.length) {
  console.log(`  ${syncFail} of ${TEST.length} countries had a region that did NOT update:\n`);
  syncProblems.forEach(p => console.log("   " + p));
} else {
  console.log(`  PASS — all 5 regions (hero, readout, dashboards, title, badge) update`);
  console.log(`         for every one of the ${TEST.length} countries.`);
}

// ---------------------------------------------------------------- 2. DATA
console.log("\n" + "=".repeat(78));
console.log("2. DATA CORRECTNESS — do printed numbers match globe_data.json?");
console.log("=".repeat(78));
let dataFail = 0;
const isoOf = {};
for (const iso in DATA.facts) isoOf[DATA.facts[iso].name] = iso;

for (const c of TEST) {
  selectCountry(c);
  const iso = isoOf[c], f = DATA.facts[iso];
  if (!f) { console.log(`${c.padEnd(20)} no facts`); continue; }
  const txt = strip(region.readout() + region.hero());
  const checks = [];
  for (const code of ["wasting_u5_pct", "stunting_u5_pct", "anemia_women_nonpreg_pct", "low_birthweight_pct"]) {
    const d = f.ind[code];
    if (!d) continue;
    const want = d.v.toFixed(1);
    checks.push([code.replace(/_/g, " ").slice(0, 22), want, txt.includes(want)]);
  }
  const bad = checks.filter(x => !x[2]);
  if (bad.length) dataFail++;
  console.log(`${c.padEnd(20)} ${checks.length} values checked, ${bad.length} missing` +
    (bad.length ? `  -> ${bad.map(b => b[0] + "=" + b[1]).join(", ")}` : "  ok"));
}
console.log(dataFail ? `\n  ${dataFail} country/countries had a value not rendered` : "\n  every checked value appears on screen");

// ---------------------------------------------------------------- 3. LABELS
console.log("\n" + "=".repeat(78));
console.log("3. LABEL COLLISION — any two <text> nodes overlapping inside one SVG?");
console.log("=".repeat(78));

function textBoxes(svg) {
  const out = [];
  for (const m of svg.matchAll(/<text([^>]*)>([\s\S]*?)<\/text>/g)) {
    const at = m[1], body = m[2].replace(/<[^>]+>/g, "").trim();
    if (!body) continue;
    const x = parseFloat((at.match(/\sx="([-\d.]+)"/) || [])[1] ?? NaN);
    const y = parseFloat((at.match(/\sy="([-\d.]+)"/) || [])[1] ?? NaN);
    const fs = parseFloat((at.match(/font-size="([\d.]+)"/) || [])[1] ?? 10);
    const anchor = (at.match(/text-anchor="(\w+)"/) || [])[1] || "start";
    if (isNaN(x) || isNaN(y)) continue;
    const w = body.length * fs * 0.55, h = fs;
    let x0 = x;
    if (anchor === "middle") x0 = x - w / 2;
    if (anchor === "end") x0 = x - w;
    out.push({ t: body, x0, x1: x0 + w, y0: y - h * 0.8, y1: y + h * 0.25 });
  }
  return out;
}
function overlaps(a, b) {
  const PAD = 1.5;   // tolerate a hair of touching
  return a.x0 < b.x1 - PAD && b.x0 < a.x1 - PAD && a.y0 < b.y1 - PAD && b.y0 < a.y1 - PAD;
}

// self-check: prove the detector actually fires on a known-overlapping pair,
// otherwise "0 overlaps" could just mean it is finding no text at all
const probe = textBoxes('<text x="10" y="20" font-size="10">Cereals</text>'
                      + '<text x="12" y="22" font-size="10">Pulses</text>');
if (probe.length !== 2 || !overlaps(probe[0], probe[1])) {
  console.error("  !! detector self-check FAILED - results below are meaningless");
  process.exit(1);
}
console.log("  detector self-check: correctly flags a known overlapping pair\n");

let collisions = 0, textNodes = 0;
for (const c of TEST) {
  selectCountry(c);
  const svgs = region.dash().match(/<svg[\s\S]*?<\/svg>/g) || [];
  const hits = [];
  let n = 0;
  svgs.forEach((svg, i) => {
    const boxes = textBoxes(svg);
    n += boxes.length;
    for (let a = 0; a < boxes.length; a++)
      for (let b = a + 1; b < boxes.length; b++)
        if (overlaps(boxes[a], boxes[b])) hits.push(`chart${i + 1}: "${boxes[a].t}" x "${boxes[b].t}"`);
  });
  textNodes += n;
  collisions += hits.length;
  console.log(`${c.padEnd(20)} ${svgs.length} charts, ${String(n).padStart(3)} labels, ${hits.length} overlap(s)` +
    (hits.length ? "\n    " + hits.slice(0, 6).join("\n    ") : ""));
}
console.log(`\n  ${textNodes} label positions examined in total`);

// ---------------------------------------------------------------- verdict
console.log("\n" + "=".repeat(78));
const fail = syncFail || dataFail || collisions;
console.log(`VERDICT: sync issues=${syncFail}  data issues=${dataFail}  label overlaps=${collisions}`);
console.log(fail ? "FAILED — fix the items above" : "ALL CHECKS PASSED");
console.log("=".repeat(78));
process.exit(fail ? 1 : 0);
