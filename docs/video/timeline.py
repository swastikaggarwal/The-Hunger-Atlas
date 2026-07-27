"""
Single source of truth for the cut.

build_video.py and make_voiceover.py both import this, so picture and narration
cannot drift apart. They did drift once: the VO was written against one set of
durations and the video built from another, which forced 16 of 19 lines to be
sped up by 18% to fit.

Every `dur` here was set from the MEASURED spoken length of its `vo` text plus
1.5-2.5s of breathing room, so nothing needs tightening beyond ~1.03x.

  kind  "slide" -> slides/<ref>.png     (s01-s15 built, x01-x02 from screenshots)
        "clip"  -> (start, length) seconds of raw-screen-recording.mp4
"""

TIMELINE = [

    # ================= ACT 1 · the problem =================
    ("slide", "s01", 9.0,
     "Nineteen countries grow more food than their people need to eat. "
     "And still cannot feed their children."),

    ("slide", "s02", 9.0,
     "India is the starkest of them. A real food surplus — and the most "
     "malnourished children on Earth."),

    ("slide", "s03", 9.5,
     "Twenty-two point two million wasted children. Thirty-eight percent of "
     "every wasted child on the planet."),

    ("slide", "s04", 10.0,
     "So I went looking for why. And found that four of the most common "
     "explanations don't survive contact with the data."),

    ("slide", "s05", 12.5,
     "Nine hundred and eighty-seven thousand records. Five public sources. "
     "A hundred and sixty-five countries. This is The Hunger Atlas."),

    # ================= the product, live =================
    ("clip", (2, 29), 29.5,
     "This is the site itself. It opens on the contradiction — India grows more "
     "food than it needs, and still has the most malnourished children anywhere. "
     "Below that, a glossary explaining every unit, because most people have "
     "never met the phrase percentage points. Then the globe. A hundred and "
     "sixty-five countries, coloured by child wasting — the darker the red, the "
     "worse it is. India is the darkest country on the map."),

    ("slide", "s06", 25.0,
     "First finding. There are two kinds of malnourished child, and almost "
     "everyone treats them as one. Stunting is chronic — too short for your age, "
     "built up over years. Wasting is acute — too thin for your height, and "
     "dangerous right now. I tested the same four drivers against both. They gave "
     "completely different answers."),

    ("slide", "s07", 23.5,
     "Income and sanitation reduce stunting, strongly. Against wasting, neither "
     "does anything at all. And food production — the answer everyone reaches for "
     "first — correlates minus zero point zero two eight with child wasting. "
     "That is, effectively, zero. Adding it to the model actually makes the model "
     "worse."),

    ("clip", (31, 27), 29.5,
     "Here's the country panel. Every figure carries the year it was measured, and "
     "a warning when a survey is getting old — India's is from twenty twenty, and "
     "the site says so rather than hiding it. The trend chart uses survey years "
     "only. Nothing interpolated, nothing invented. Below it, the same country "
     "benchmarked against its regional median and the world median, so you can see "
     "instantly whether a number is bad, or just normal for where it is."),

    ("slide", "s08", 26.5,
     "So what does drive wasting? The data kept pointing at one place. The mother. "
     "Anaemia in pregnancy, and low birthweight — both significant at p less than "
     "zero point zero zero one. And once you add them, income's coefficient falls "
     "to zero point one two three, at a p-value of zero point eight. Not weak. "
     "Nothing."),

    ("slide", "s09", 14.5,
     "And it doesn't stop at one generation. Every link in this chain holds. An "
     "undernourished girl becomes an undernourished mother, delivers a small baby, "
     "and that baby becomes a wasted child."),

    ("clip", (58, 25), 27.0,
     "Click any country and the whole page rebuilds around it. The globe stops, "
     "flies there, zooms in proportional to the country's size. Here's China — "
     "one point nine percent child wasting, against India's eighteen point seven. "
     "Same continent. Every chart underneath has switched too, and the model check "
     "tells you whether that country is doing better or worse than its own "
     "circumstances predict."),

    ("slide", "s10", 26.0,
     "Here's the test that convinced me it isn't poverty. Bangladesh is poorer "
     "than India, and does far better. Rwanda is poorer still, and does better "
     "than almost everyone. I compared the countries beating their predicted "
     "wasting against those falling short, across fifteen characteristics. "
     "Thirteen showed no significant difference. Only anaemia in women did."),

    ("slide", "s11", 28.5,
     "Then a completely separate dataset said the same thing. Four hundred and "
     "ninety-five thousand monthly food prices. In India, cereal prices barely "
     "move across the year, because the state procures them. Vegetables swing "
     "fifty-six percent. So in the lean season a poor family can still afford "
     "rice, and cannot afford vegetables. They get calories. They don't get "
     "nutrition."),

    ("clip", (83, 25), 28.0,
     "It works for every country, not just the ones I built it around. Brazil. "
     "Peru. The globe recolours by nine different indicators — wasting, stunting, "
     "anaemia, birthweight, mortality, income. And every chart carries a written "
     "conclusion underneath it, generated from that country's own numbers, so you "
     "are never left staring at a graph wondering what it was supposed to tell "
     "you."),

    ("slide", "s12", 25.0,
     "All of it is reproducible. Five public APIs, fetched programmatically. Nine "
     "documented data quality problems, including one where World Bank region "
     "names carry trailing whitespace and silently broke every grouping until I "
     "caught it. A SQL Server star schema. And six automated test suites that run "
     "on every build."),

    ("slide", "s13", 6.0,
     "But the point was never the pipeline. It was this."),

    # ================= comparison + the AI =================
    ("clip", (108, 38), 39.0,
     "You can compare anything. Two countries, two continents, or a continent "
     "against a single country. Here it's Russia against China. It builds the "
     "table, marks the better value on every row, and shows the world median "
     "beside them for scale. Then it writes an actual verdict. It notices, on its "
     "own, that Russia is richer than China and still has more child wasting — "
     "and says so."),

    ("slide", "x01", 15.0,
     "And there's an A.I. trained on the project's own findings, running on Llama "
     "three point three. Ask it to compare Asia and Europe, and it pulls the real "
     "regional coefficients — including the South Asia wasting penalty of two "
     "point eight eight percentage points."),

    ("slide", "x02", 16.0,
     "Ask what techniques were used, and it lists them from the knowledge base — "
     "the regressions, the clustering, the SQL window functions. It's instructed "
     "never to invent a statistic. Ask it something outside the data, and it will "
     "tell you it doesn't know."),

    # ================= close =================
    ("slide", "s14", 19.5,
     "Six things follow from all this. The first is the hardest. Stop treating "
     "hunger as a production problem. Target women before pregnancy, rather than "
     "children after birth. And separate stunting policy from wasting policy, "
     "because they are not the same disease."),

    ("slide", "s15", 11.0,
     "We keep treating hunger as a food problem. The data says it's a mothers "
     "problem — and we've been solving the wrong one. Everything's linked below."),
]


def total_seconds() -> float:
    return sum(d for _, _, d, _ in TIMELINE)


if __name__ == "__main__":
    t = total_seconds()
    slides = sum(1 for k, _, _, _ in TIMELINE if k == "slide")
    clips = [(r, d) for k, r, d, _ in TIMELINE if k == "clip"]
    words = sum(len(v.split()) for _, _, _, v in TIMELINE)
    print(f"{len(TIMELINE)} segments — {int(t // 60)}:{int(t % 60):02d}")
    print(f"  {slides} slides, {len(clips)} live segments")
    print(f"  {sum(d for _, d in clips):.0f}s of your screen capture "
          f"({sum(d for _, d in clips) / t * 100:.0f}% of the film)")
    print(f"  {words} words of narration ({words / (t / 60):.0f} wpm)")
