"""Case Files: the ranking table."""
from html import escape

import streamlit as st

from lib.scoring import FACTORS, KEYS, get_weights, load_data, normalize, pct_col, rank_counties
from lib.theme import heading, note, title, weight_meter

df = load_data()
weights = get_weights()

title("Case Files", kicker="STEP 2 OF 3 · RANKING REPORT",
      sub="Counties ranked by fit score: how well each county matches your answers, from 0 to 100.")

if sum(weights.values()) == 0:
    note("No weights set. Go to the Assessment and set at least one factor above 0.")
    st.page_link("views/assessment.py", label="OPEN ASSESSMENT")
    st.stop()

w = normalize(weights)
with st.spinner("ACCESSING FILES…"):
    ranked, excluded = rank_counties(df, weights)

heading("WEIGHTS IN USE")
weight_meter({k: w[k] * 100 for k in KEYS}, {k: FACTORS[k]["label"] for k in KEYS})
st.page_link("views/assessment.py", label="CHANGE ANSWERS")

if excluded:
    note(f"<b>REDACTED: {excluded:,} FILES.</b> These counties have no published homicide rate, so they "
         f"cannot be scored on Safety and are left out of this ranking ({len(ranked):,} counties ranked). "
         "Set Safety to 0 on the Assessment to rank all of them.")

with st.expander("WHAT DOES A FIT SCORE MEAN?", expanded=False):
    top, med = ranked.iloc[0], ranked["fit"].median()
    st.markdown(
        f"""
A **fit score** is one number from **0 to 100** that says how well a county matches *your* answers.

- **How it's built.** Each factor first gets a **percentile score**: the share of counties this county does as
  well as or better than on that factor. A rent score of 90 means cheaper rent than about 90% of counties.
  The fit score is the **average of those four scores, weighted by your answers**.
- **How to read it.** Around **50 is a middle-of-the-road county** for you. A perfect 100 would need the
  county to be the best on every factor you weighted. Scores in the 70s are rare when you weight several
  factors, because they pull against each other: cheap counties tend to pay less, and well-paid counties
  tend to cost more. So the fit score is **not** a "beats X% of counties" number; the **rank** tells you that.
- **With your answers:** the top 10% of ranked counties score above **{ranked['fit'].quantile(.9):.1f}**,
  and the top quarter above **{ranked['fit'].quantile(.75):.1f}**.
- **It is relative, not a grade.** The score compares counties with each other. It does not say a county is
  "77% good" in any absolute sense, and two counties a point or two apart are practically tied.
- **It changes with your answers.** Move a slider on the Assessment and every fit score is recalculated.

With your current answers, the top county, {escape(top['county_name'])}, scores **{top['fit']:.1f}**,
and the median ranked county scores **{med:.1f}**.
"""
    )
    st.page_link("views/how_it_works.py", label="FULL METHOD")

heading("TOP 10 FILES")
cards = []
for _, r in ranked.head(10).iterrows():
    body = ""
    for k in KEYS:
        f = FACTORS[k]
        val = r[f["col"]]
        shown = f["fmt"].format(val).replace("$", "&#36;") if val == val else "no data"
        score = r[pct_col(k)]
        sc = f"{score:.0f}" if score == score else "–"
        body += f"<tr><td>{f['label']}</td><td class='r'>{shown}</td><td class='r'>{sc}</td></tr>"
    cards.append(
        f"<div class='rl-card'><span class='tab'>FILE #{int(r['rank']):04d}</span>"
        f"<span class='rl-stamp'>CLASSIFIED</span>"
        f"<div class='rank'>RANK {int(r['rank'])}</div>"
        f"<div class='name'>{escape(r['county_name'])}</div>"
        f"<div class='fit'>{r['fit']:.1f}<span style='font-size:1rem'> / 100 FIT</span></div>"
        f"<table><tr><td><b>Factor</b></td><td class='r'><b>Value</b></td><td class='r'><b>Score</b></td></tr>{body}</table>"
        f"</div>"
    )
st.markdown(f"<div class='rl-grid'>{''.join(cards)}</div>", unsafe_allow_html=True)
st.caption("Value units: rent in dollars per month, income in dollars per year, safety in homicides per 100,000 residents, "
           "culture in venues per 10,000 residents. Score = percentile score, 0–100, where 100 is the best county.")

heading("FULL REPORT")
states = sorted(ranked["state_abbr"].unique())
c1, c2 = st.columns([2, 1])
pick = c1.multiselect("Show only these states (ranks stay national)", states, placeholder="All states")
show_scores = c2.toggle("Show factor scores", value=False, help="Percentile scores from 0 to 100, where 100 is the best county")
table = ranked if not pick else ranked[ranked["state_abbr"].isin(pick)]

cols = ["rank", "county_name", "fit", "rent_usd", "earn_bach_usd", "homicide_per_100k", "culture_per_10k", "population"]
if show_scores:
    cols += [pct_col(k) for k in KEYS]
config = {
    "rank": st.column_config.NumberColumn("Rank", format="%d"),
    "county_name": st.column_config.TextColumn("County"),
    "fit": st.column_config.ProgressColumn("Fit score (0–100)", min_value=0, max_value=100, format="%.1f"),
    "rent_usd": st.column_config.NumberColumn("Rent ($/month)", format="$%,.0f"),
    "earn_bach_usd": st.column_config.NumberColumn("Bachelor's earnings ($/year)", format="$%,.0f"),
    "homicide_per_100k": st.column_config.NumberColumn("Homicides per 100k", format="%.1f"),
    "culture_per_10k": st.column_config.NumberColumn("Culture venues per 10k", format="%.1f"),
    "population": st.column_config.NumberColumn("Population", format="%,d"),
}
for k in KEYS:
    config[pct_col(k)] = st.column_config.NumberColumn(f"{FACTORS[k]['label']} score (0–100)", format="%.0f")
st.dataframe(table[cols], hide_index=True, column_config=config, use_container_width=True, height=460)
st.caption(f"Showing {len(table):,} of {len(ranked):,} ranked counties.")

csv = ranked[["rank", "fips", "county_name", "fit"] + [FACTORS[k]["col"] for k in KEYS]].to_csv(index=False)
st.download_button("DOWNLOAD REPORT (CSV)", csv, file_name="relocate_ranking.csv", mime="text/csv")

st.write("")
if st.button("OPEN INVESTIGATION ▶", type="primary"):
    st.switch_page("views/investigation.py")
