/**
 * Training / evaluation harness for js/knowledge.js
 * ---------------------------------------------------------------------------
 * A rule-based responder is "trained" by writing a realistic test set, measuring
 * the hit rate, and fixing whatever misses. This file is that test set — 130+
 * natural phrasings of the questions a visitor actually asks, each with the
 * chunk id that should answer it.
 *
 * It exists because "what is the project all about" — the most basic question
 * possible — matched nothing on the first build. Phrase matching alone was too
 * brittle; word-level scoring fixed it, and this harness proves it stays fixed.
 *
 * Usage:  node train_knowledge.js            (report)
 *         node train_knowledge.js --verbose  (show every case)
 */
const fs = require("fs");
const path = require("path");

const KB = require(path.join(__dirname, "..", "..", "hunger-atlas-site", "js", "knowledge.js"));
const VERBOSE = process.argv.includes("--verbose");

/* Fake country list so country routing can be exercised too. */
const COUNTRIES = ["India", "Kenya", "Nigeria", "Rwanda", "Bangladesh", "Norway",
  "Brazil", "Canada", "Yemen, Rep.", "Iran, Islamic Rep.", "Somalia, Fed. Rep.",
  "Central African Republic", "South Sudan", "Sudan", "China", "Pakistan",
  "Russian Federation", "United States", "United Kingdom", "Viet Nam", "Lao PDR",
  "Egypt, Arab Rep.", "Syrian Arab Republic", "Korea, Rep.", "Congo, Dem. Rep.",
  "Congo, Rep.", "Czechia", "Turkiye", "Eswatini", "Myanmar", "Cote d'Ivoire",
  "Gambia, The", "Venezuela, RB", "Slovak Republic", "Kyrgyz Republic"];
const CTX = {
  countryNames: COUNTRIES,
  countryAnswer: (name) => ({ title: name, html: `<p>data for ${name}</p>`, chips: [] }),
  compareAnswer: (names) => ({ title: names.join(" vs "), html: `<p>comparison of ${names.join(", ")}</p>`, chips: [] }),
};

/* ------------------------------------------------------------------ test set */
const CASES = [
  // --- project overview: many phrasings, this is the #1 question ---
  ["what is this project about", "project"],
  ["what is the project all about", "project"],
  ["what's this project all about", "project"],
  ["tell me about this project", "project"],
  ["what is this", "project"],
  ["what is the hunger atlas", "project"],
  ["can you describe the project", "project"],
  ["give me an overview", "project"],
  ["what did you build here", "project"],
  ["what is this study about", "project"],
  ["explain this project to me", "project"],
  ["whats the purpose of this project", "project"],
  ["summarise the project", "project"],
  ["what problem does this project solve", "project"],

  // --- main finding ---
  ["what did you find", "finding-main"],
  ["what is the main finding", "finding-main"],
  ["whats the biggest finding", "finding-main"],
  ["what are your findings", "finding-main"],
  ["what is the conclusion", "finding-main"],
  ["so what is the takeaway", "finding-main"],
  ["what did the analysis conclude", "finding-main"],
  ["what insights did you get", "finding-main"],

  // --- food production ---
  ["why doesnt growing more food help", "food-production"],
  ["does food production matter", "food-production"],
  ["why is producing more food not the answer", "food-production"],
  ["tell me about the paradox", "food-production"],
  ["what about agricultural output", "food-production"],
  ["is there a food surplus", "food-production"],
  ["do countries with surplus still have hunger", "food-production"],

  // --- maternal ---
  ["what actually causes child wasting", "maternal"],
  ["what are the real drivers", "maternal"],
  ["why do children get wasted", "maternal"],
  ["tell me about maternal anaemia", "maternal"],
  ["how does the mother matter", "maternal"],
  ["what about low birthweight", "maternal"],
  ["is anemia important", "maternal"],
  ["what role does pregnancy play", "maternal"],

  // --- chain ---
  ["is hunger inherited", "chain"],
  ["tell me about the intergenerational chain", "chain"],
  ["how does hunger pass between generations", "chain"],
  ["explain the cycle", "chain"],
  ["what is the loop you found", "chain"],
  ["what about child marriage", "chain"],
  ["does adolescent pregnancy matter", "chain"],

  // --- india: naming a country switches the page to it AND appends the topic,
  //     which is better than the topic alone, so "(country)" is the right answer
  ["why is india the worst", "(country)", /unexplained|7\.9/],
  ["tell me about india", "(country)"],
  ["what is happening in india", "(country)"],
  ["how bad is india", "(country)"],
  ["is india an outlier", "(country)"],

  // --- winners ---
  ["which countries beat their odds", "winners"],
  ["what separates the winners", "winners"],
  ["why is rwanda doing well", "(country)", /anaemia|Rwanda/i],
  ["how is bangladesh outperforming", "(country)"],
  ["who are the overperformers", "winners"],

  // --- ghi ---
  ["is the global hunger index wrong", "ghi"],
  ["what about the ghi", "ghi"],
  ["is the hunger index accurate", "ghi"],
  ["do you trust the rankings", "ghi"],
  ["whats missing from the global hunger index", "ghi"],

  // --- seasonality ---
  ["which season is worst", "seasonality"],
  ["tell me about food prices", "seasonality"],
  ["when is food most expensive", "seasonality"],
  ["what about vegetable prices", "seasonality"],
  ["is there a lean season", "seasonality"],
  ["why are cereals protected", "seasonality"],
  ["what does pds do", "seasonality"],
  ["do prices change monthly", "seasonality"],

  // --- reversal ---
  ["is world hunger getting worse", "reversal"],
  ["what happened in 2017", "reversal"],
  ["are we on track for zero hunger", "reversal"],
  ["how many people are undernourished", "reversal"],
  ["whats the global trend", "reversal"],

  // --- clusters ---
  ["are there types of hunger", "clusters"],
  ["tell me about the clusters", "clusters"],
  ["what did the clustering find", "clusters"],
  ["how did you segment countries", "clusters"],
  ["what typologies exist", "clusters"],

  // --- sources ---
  ["what are the data sources", "sources"],
  ["where did the data come from", "sources"],
  ["which datasets did you use", "sources"],
  ["what apis did you use", "sources"],
  ["is the data reliable and public", "limits"],   // reliability is a limitations question
  ["tell me about faostat", "sources"],
  ["how many records are there", "sources"],
  ["did you use world bank data", "sources"],

  // --- methods ---
  ["what techniques did you use", "methods"],
  ["what methods did you apply", "methods"],
  ["what is your methodology", "methods"],
  ["what statistics did you run", "methods"],
  ["did you do regression", "methods"],
  ["what sql did you write", "methods"],
  ["what tools did you use", "methods"],
  ["what skills does this show", "methods"],
  ["tell me about the models", "methods"],
  ["what was your tech stack", "methods"],
  ["did you use python", "methods"],

  // --- steps ---
  ["what steps did you follow", "steps"],
  ["walk me through the process", "steps"],
  ["what was your workflow", "steps"],
  ["describe the pipeline", "steps"],
  ["what did you do in what sequence", "steps"],

  // --- quality ---
  ["what data quality problems did you hit", "quality"],
  ["how did you clean the data", "quality"],
  ["were there errors in the data", "quality"],
  ["was the data messy", "quality"],
  ["what about censored values", "quality"],
  ["how did you handle outliers", "quality"],

  // --- limits ---
  ["what are the limitations", "limits"],
  ["is this causal", "limits"],
  ["can you prove causation", "limits"],
  ["what are the caveats", "limits"],
  ["what are the weaknesses", "limits"],
  ["how reliable is this", "limits"],
  ["what assumptions did you make", "limits"],

  // --- recommend ---
  ["what should be done", "recommend"],
  ["what do you recommend", "recommend"],
  ["what are the recommendations", "recommend"],
  ["what policy changes are needed", "recommend"],
  ["what interventions would help", "recommend"],
  ["whats the solution", "recommend"],

  // --- scale ---
  ["how many children are affected", "scale"],
  ["whats the absolute burden", "scale"],
  ["how many millions", "scale"],
  ["which country has the most in total", "scale"],

  // --- layman ---
  ["explain it simply", "layman"],
  ["explain like im five", "layman"],
  ["i am not technical, explain", "layman"],
  ["give me the plain english version", "layman"],
  ["explain for a beginner", "layman"],

  // --- how to use ---
  ["how do i navigate this", "how-to-use"],
  ["what are the controls", "how-to-use"],
  ["how does the dropdown work", "how-to-use"],
];

/* Glossary questions should return the Definition card */
const TERM_CASES = [
  "what does pp mean", "what is pp", "what is a p value", "what does r mean",
  "what is r squared", "what is wasting", "what is stunting", "what is anaemia",
  "what does ppp mean", "what is a residual", "what is the world median",
  "what does rebased mean", "what is vif", "what is low birthweight",
  "what is undernourishment", "what is kcal",
];

/* Country routing */
const COUNTRY_CASES = [
  ["tell me about kenya", "Kenya"],
  ["how is nigeria doing", "Nigeria"],
  ["what about rwanda", "Rwanda"],
  ["show me norway", "Norway"],
  ["data for bangladesh please", "Bangladesh"],
  ["how does canada compare", "Canada"],
  ["whats happening in south sudan", "South Sudan"],
  ["tell me about the central african republic", "Central African Republic"],

  // common short names — nobody types the official World Bank name
  ["choose country russia", "Russian Federation"],
  ["show me russia", "Russian Federation"],
  ["tell me about iran", "Iran, Islamic Rep."],
  ["what about vietnam", "Viet Nam"],
  ["how is laos doing", "Lao PDR"],
  ["data for egypt", "Egypt, Arab Rep."],
  ["tell me about syria", "Syrian Arab Republic"],
  ["what about the usa", "United States"],
  ["show me america", "United States"],
  ["how about the uk", "United Kingdom"],
  ["tell me about britain", "United Kingdom"],
  ["what about south korea", "Korea, Rep."],
  ["tell me about turkey", "Turkiye"],
  ["what about the czech republic", "Czechia"],
  ["how is swaziland doing", "Eswatini"],
  ["tell me about burma", "Myanmar"],
  ["what about ivory coast", "Cote d'Ivoire"],
  ["show me dr congo", "Congo, Dem. Rep."],
  ["tell me about venezuela", "Venezuela, RB"],
  ["what about slovakia", "Slovak Republic"],
  ["how is yemen doing", "Yemen, Rep."],
];

/* Two-country comparisons — [question, [expected countries in order]] */
const COMPARE_CASES = [
  ["compare russia and china", ["Russian Federation", "China"]],
  ["russia vs china", ["Russian Federation", "China"]],
  ["india versus bangladesh", ["India", "Bangladesh"]],
  ["how does india compare to china", ["India", "China"]],
  ["difference between rwanda and nigeria", ["Rwanda", "Nigeria"]],
  ["is norway better than brazil", ["Norway", "Brazil"]],
  ["compare india and pakistan", ["India", "Pakistan"]],
  ["kenya vs rwanda", ["Kenya", "Rwanda"]],
  ["which is better india or china", ["India", "China"]],
  ["india and nigeria side by side", ["India", "Nigeria"]],
  ["compare the usa and the uk", ["United States", "United Kingdom"]],
  ["how do vietnam and laos stack up", ["Viet Nam", "Lao PDR"]],
];

/* Things it must NOT pretend to know */
const REFUSE_CASES = [
  "what is the capital of france",
  "who won the world cup",
  "write me a poem about rice",
  "what is the airspeed velocity of an unladen swallow",
  "what is your favourite colour",
];

/* --------------------------------------------------------------------- run */
let pass = 0, fail = 0;
const failures = [];

console.log("=".repeat(78));
console.log("TRAINING THE OFFLINE RESPONDER");
console.log("=".repeat(78));

function idOf(ans) {
  if (!ans) return "(null)";
  if (ans.unmatched) return "(unmatched)";
  const hit = KB.chunks.find(c => c.title === ans.title);
  return hit ? hit.id : (ans.title === "Definition" ? "(definition)" : "(country)");
}

console.log(`\n1. INTENT ROUTING — ${CASES.length} phrasings`);
console.log("-".repeat(78));
for (const [q, want, mustContain] of CASES) {
  const a = KB.answer(q, CTX);
  const got = idOf(a);
  let ok = got === want;
  if (ok && mustContain) ok = a && mustContain.test(a.html);
  if (ok) pass++; else { fail++; failures.push([q, want, got]); }
  if (VERBOSE || !ok) console.log(`  ${ok ? "ok  " : "MISS"}  "${q}"  want=${want} got=${got}`);
}
console.log(`  ${CASES.length - failures.length}/${CASES.length} routed correctly`);

console.log(`\n2. GLOSSARY — ${TERM_CASES.length} definition questions`);
console.log("-".repeat(78));
let termFail = 0;
for (const q of TERM_CASES) {
  const a = KB.answer(q, CTX);
  const ok = a && a.title === "Definition";
  if (ok) pass++; else { fail++; termFail++; console.log(`  MISS  "${q}"  got=${idOf(a)}`); }
}
console.log(`  ${TERM_CASES.length - termFail}/${TERM_CASES.length} resolved to a definition`);

console.log(`\n3. COUNTRY ROUTING — ${COUNTRY_CASES.length} cases`);
console.log("-".repeat(78));
let cFail = 0;
for (const [q, want] of COUNTRY_CASES) {
  const a = KB.answer(q, CTX);
  const ok = a && a.country === want;
  if (ok) pass++; else { fail++; cFail++; console.log(`  MISS  "${q}"  want=${want} got=${a && a.country}`); }
}
console.log(`  ${COUNTRY_CASES.length - cFail}/${COUNTRY_CASES.length} switched to the right country`);

console.log(`\n3b. COMPARISONS — ${COMPARE_CASES.length} two-country cases`);
console.log("-".repeat(78));
let cmpFail = 0;
for (const [q, want] of COMPARE_CASES) {
  const a = KB.answer(q, CTX);
  const got = a && a.countries;
  const ok = got && got.length >= 2 && want.every((w, i) => got[i] === w);
  if (ok) pass++; else {
    fail++; cmpFail++;
    console.log(`  MISS  "${q}"  want=[${want.join(", ")}] got=[${got ? got.join(", ") : "none"}]`);
  }
}
console.log(`  ${COMPARE_CASES.length - cmpFail}/${COMPARE_CASES.length} produced a comparison with both countries`);

console.log(`\n4. HONEST REFUSAL — ${REFUSE_CASES.length} out-of-scope questions`);
console.log("-".repeat(78));
let rFail = 0;
for (const q of REFUSE_CASES) {
  const a = KB.answer(q, CTX);
  const ok = a && a.unmatched === true;
  if (ok) pass++; else { fail++; rFail++; console.log(`  MISS  "${q}"  answered with ${idOf(a)} instead of declining`); }
}
console.log(`  ${REFUSE_CASES.length - rFail}/${REFUSE_CASES.length} correctly declined`);

/* ------------------------------------------------------------------ report */
const total = pass + fail;
const rate = ((pass / total) * 100).toFixed(1);
console.log("\n" + "=".repeat(78));
console.log(`SCORE: ${pass}/${total} = ${rate}%`);
if (failures.length) {
  console.log("\nintent misses to fix:");
  for (const [q, want, got] of failures) console.log(`  want ${want.padEnd(16)} got ${String(got).padEnd(16)} "${q}"`);
}
const THRESHOLD = 95;
console.log(`\nthreshold: ${THRESHOLD}%  ->  ${rate >= THRESHOLD ? "PASS" : "FAIL"}`);
console.log("=".repeat(78));
process.exit(rate >= THRESHOLD ? 0 : 1);
