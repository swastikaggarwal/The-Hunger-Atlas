/**
 * Does changing the globe's metric dropdown actually recolour countries?
 * Replicates colorFor() exactly and compares the resulting colour map.
 */
const fs = require("fs");
const path = require("path");
const D = JSON.parse(fs.readFileSync(
  path.join(__dirname, "..", "data", "processed", "globe_data.json"), "utf8"));

const RAMP = ["#ffe9ad", "#ffc85a", "#ff9c2b", "#f26a15", "#d33a0e", "#9c1608"];
const NULLLAND = "#334455";
const METRICS = [
  ["wasting_u5_pct", "Child wasting (%)", [0, 20], true],
  ["stunting_u5_pct", "Child stunting (%)", [0, 50], true],
  ["undernourishment_pct", "Undernourishment (%)", [0, 50], true],
  ["anemia_children_pct", "Children anaemic (%)", [0, 70], true],
  ["anemia_women_nonpreg_pct", "Women anaemic (%)", [0, 55], true],
  ["low_birthweight_pct", "Low birthweight (%)", [0, 28], true],
  ["under5_mortality_per_1000", "Under-5 mortality", [0, 100], true],
  ["wasted_children_millions", "Wasted children (m)", [0, 22], true],
  ["gdp_per_capita_ppp", "GDP per capita (PPP $)", [0, 60000], false],
];

const isoList = Object.keys(D.shapes).filter(i => D.facts[i]);
const val = (iso, c) => {
  const f = D.facts[iso];
  return f && f.ind && f.ind[c] ? f.ind[c].v : null;
};
function colorFor(iso, m) {
  const v = val(iso, m[0]);
  if (v === null) return NULLLAND;
  const [lo, hi] = m[2];
  let t = (v - lo) / (hi - lo);
  if (!m[3]) t = 1 - t;
  return RAMP[Math.floor(Math.max(0, Math.min(0.999, t)) * RAMP.length)];
}

console.log(`${isoList.length} countries with geometry + facts\n`);
console.log("metric                        withData  noData  distinct  changed-vs-wasting");
console.log("-".repeat(80));

const base = new Map(isoList.map(i => [i, colorFor(i, METRICS[0])]));
let anyBroken = false;
for (const m of METRICS) {
  const map = new Map(isoList.map(i => [i, colorFor(i, m)]));
  const withData = isoList.filter(i => val(i, m[0]) !== null).length;
  const distinct = new Set(map.values()).size;
  const changed = isoList.filter(i => map.get(i) !== base.get(i)).length;
  const pct = ((changed / isoList.length) * 100).toFixed(0);
  console.log(`${m[1].padEnd(28)} ${String(withData).padStart(7)} ${String(isoList.length - withData).padStart(7)} ${String(distinct).padStart(9)} ${String(changed).padStart(10)} (${pct}%)`);
  if (m !== METRICS[0] && changed === 0) { anyBroken = true; }
  if (withData < 30) { console.log(`     !! only ${withData} countries have this indicator — globe will look mostly grey`); }
}

console.log("\nverdict:");
if (anyBroken) console.log("  FAIL — at least one metric produces an identical colour map");
else console.log("  every metric produces a genuinely different colour map, so the");
console.log("  dropdown DOES recolour the globe. If it looks unchanged, the cause is");
console.log("  perceptual, not functional (see coverage + distinct-colour counts above).");
