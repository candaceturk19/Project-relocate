"""How This Works: the methodology page, styled as a declassified report."""
import pandas as pd
import streamlit as st

from lib.scoring import FACTORS, KEYS, get_weights, load_data, normalize, pct_col, rank_counties
from lib.theme import heading, note, title

df = load_data()
n = len(df)
n_safety = int(df[FACTORS["safety"]["col"]].notna().sum())
n_zero_culture = int((df["arts_est"] == 0).sum())

title("How This Works", kicker="DECLASSIFIED · RESEARCH REPORT 85-4",
      sub="The data, the sources, how your answers become weights, how the fit score is computed, and the caveats.")

heading("SECTION 1 · THE DATA")
st.markdown(
    f"""
The site ranks **{n:,} U.S. counties**, every county and county-equivalent in the 50 states and Washington, DC
with at least **20,000 residents**. Each county is identified by its 5-digit FIPS code, and every data source was
joined to the county table by that code, never by name. Population comes from the American Community Survey
2019–2023 5-year estimates (Table B01003).

Counties under 20,000 residents (1,331 counties) and Puerto Rico (78 municipios) were left out. In very small
counties the survey estimates are unreliable and per-resident rates swing wildly. Connecticut appears as its
9 planning regions, the county-level units the Census Bureau uses since 2022.
"""
)

heading("SECTION 2 · THE FOUR FACTORS")
rows = []
for k in KEYS:
    f = FACTORS[k]
    have = int(df[f["col"]].notna().sum())
    rows.append({"Factor": f["label"], "What it measures": f["what"], "Unit": f["unit"],
                 "Better when": f["better"], "Source": f["source"], "Data years": f["period"],
                 "Counties with a value": f"{have:,} of {n:,}"})
st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)
st.markdown(
    "Rent and income come from the Census Bureau's ACS summary files. The homicide rate (County Health Rankings) "
    "and the culture count (County Business Patterns) are separate sources downloaded and joined by FIPS code. "
    "The map's county outlines come from the U.S. Census Bureau's 2023 cartographic boundary files "
    "(1:20,000,000 scale), also matched by FIPS code."
)

heading("SECTION 3 · FROM YOUR ANSWERS TO WEIGHTS")
st.markdown(
    """
On the Assessment you rate each factor from **0 to 10**. Each weight is your answer divided by the sum of your
four answers, so the weights always add up to 100%.

> Example: answers Rent 10, Income 5, Safety 5, Culture 0 add up to 20, so the weights are
> Rent 50%, Income 25%, Safety 25%, Culture 0%.

The weights in use are shown on the Assessment and at the top of the Case Files.
"""
)

heading("SECTION 4 · THE FIT SCORE")
st.markdown(
    f"""
**Step 1: a percentile score for each factor.** Counties are ordered from worst to best on each factor. For rent
and homicides, lower is better; for earnings and culture, higher is better. A county's score is its position in that
order as a percentage: **score = rank ÷ number of counties × 100**, where the best county is rank N and so scores 100.
Tied counties share the average rank. A score of 80 means the county does better than or equal to about 80% of
counties on that factor. Scores are computed once over all {n:,} counties, and for Safety over the {n_safety:,}
counties that have a homicide rate.

**Step 2: the weighted average.** **Fit score = Σ (weight × percentile score)**, which runs from 0 to 100.

**Why percentiles?** A few extreme counties, such as Teton County, Wyoming for culture or St. Louis city for
homicides, would squeeze every other county together on a min–max scale. Percentiles are not affected by outliers.
The tradeoff is that they show order, not distance: two counties a few dollars apart in rent can be several
points apart in score.

**Missing safety data: the strict rule.** When Safety has a weight above 0, only counties with a published
homicide rate are ranked ({n_safety:,} counties), so every ranked county is scored on the same factors. When Safety
is 0, all {n:,} counties are ranked. Re-weighting the other three factors for counties without a homicide rate was
tested and rejected, because those counties then filled the top of the ranking without being checked on safety.
"""
)

weights = get_weights()
if sum(weights.values()) > 0:
    ranked, _ = rank_counties(df, weights)
    top = ranked.iloc[0]
    w = normalize(weights)
    parts = " + ".join(f"{w[k]*100:.0f}% × {top[pct_col(k)]:.1f}" for k in KEYS if w[k] > 0)
    note(f"<b>WORKED EXAMPLE WITH YOUR CURRENT ANSWERS.</b> Rank 1 is {top['county_name']}: "
         f"{parts} = <b>{top['fit']:.1f}</b>.")

st.markdown(
    """
**Reading a fit score.** Around 50 is a middle-of-the-road county for your answers, and 100 would mean the
best county on every factor you weighted. Because the factors pull against each other (cheap counties tend to
pay less), averaging squeezes scores toward the middle: with equal answers the best county scores 77 and only
about 1 in 200 counties reaches 75. A fit score is therefore not a "beats X% of counties" number; use the rank
for that. Scores compare counties with each other, not against an absolute standard, and counties a point or
two apart are practically tied.
"""
)

heading("SECTION 5 · CAVEATS")
st.markdown(
    f"""
- **Rent** is the 2019–2023 survey average in 2023 dollars, for all renters including long-time tenants. It runs
  below today's asking rents, especially in fast-growing areas.
- **Income** covers everyone aged 25+ with a bachelor's degree and any earnings, in any occupation, including
  part-time workers. It shows how well a county pays college graduates compared with other counties. It is **not**
  a forecast of a new finance graduate's salary. About 70 counties have income estimates with a sampling error
  above 15%.
- **Safety** counts homicides only, over 2016–2022. County Health Rankings does not publish a rate for
  **{n - n_safety:,} counties** (a published rate always rests on at least 10 deaths). Those counties most
  likely had few homicides, but with no rate they cannot be scored, so they are left out whenever Safety counts.
- **Culture** counts only businesses with paid employees in NAICS 71 (arts, entertainment and recreation). That
  includes gyms, golf courses, casinos and ski resorts, and leaves out public parks, government-run museums
  and the self-employed. **{n_zero_culture} counties** do not appear in the County Business Patterns file for this
  sector and are counted as having 0 such businesses.
- The rent-to-earnings figure on the Investigation page compares household rent with one person's earnings.
  It is a rough affordability signal, not a budget.
- Data years differ by source (2016–2023), so the factors are not a snapshot of a single year.
"""
)

heading("SECTION 6 · SOUNDTRACK")
st.markdown(
    "The background music is an original synth loop generated in code by `scripts/make_soundtrack.py` "
    "(no samples or recordings). It only plays when you press play, and it loops until you pause it."
)

heading("SECTION 7 · REPRODUCIBILITY")
st.markdown(
    "Every number on this site is computed from the public source files by the scripts in the project's "
    "`scripts/` folder. Each cleaning step and filter, with its row counts, is recorded in `output/cleaning_log.md` "
    "in the GitHub repository."
)
st.caption("Theme: an original 1985 'research station' design for this class project, "
           "not affiliated with any film or television show.")
