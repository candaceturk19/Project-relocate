# Project RELOCATE, 1985: Where Should a Finance Graduate Live?

A Streamlit website that ranks U.S. counties by how well they fit a recent finance graduate's priorities.
Built for the FINN 43203 Financial Data Analytics I capstone (Sam M. Walton College of Business,
University of Arkansas), with an original 1980s "research station" theme.

**Live site:** https://project-relocate-kb7r56fvvzwa9nter88u4v.streamlit.app/

## What the site does

| Page | What it does |
|---|---|
| Home | Title screen and introduction |
| Assessment | Four 0–10 questions; the answers become factor weights that add up to 100% |
| Case Files | Counties ranked by fit score, top 10 as case-file cards, full sortable table |
| Investigation | Two counties side by side, with the better value on each factor marked |
| Data Lab | County map, what builds each top score, rent vs. graduate pay, score spread |
| How This Works | Sources, data years, the fit-score method, and caveats |

## The four factors

| Factor | Measure | Better | Source | Years |
|---|---|---|---|---|
| Rent | Median gross rent, $ per month | Lower | Census ACS 5-year, Table B25064 | 2019–2023 |
| Income | Median earnings, bachelor's degree, age 25+, $ per year | Higher | Census ACS 5-year, Table B20004 | 2019–2023 |
| Safety | Homicides per 100,000 residents | Lower | County Health Rankings 2025 | 2016–2022 |
| Culture | Arts, entertainment and recreation businesses (NAICS 71) per 10,000 residents | Higher | Census County Business Patterns | 2023 |

1,813 counties with at least 20,000 residents (50 states and DC). Every source is joined by the 5-digit
county FIPS code, kept as text.

## Fit score

Each factor becomes a percentile score from 0 to 100 (100 = best county). The fit score is the weighted
average of those scores, using the visitor's weights. When Safety has a weight above 0, only the 1,282
counties with a published homicide rate are ranked. Full details are on the site's How This Works page.

## Repository layout

```
app.py                  entry point (streamlit run app.py)
views/                  one file per page
lib/scoring.py          data loading and fit-score logic
lib/theme.py            retro theme: CSS, page elements, chart style
.streamlit/config.toml  theme colours
data_clean/             cleaned county tables (the site reads county_2023_us_factors_pop20k.csv)
assets/                 county outlines for the map, original synth soundtrack
scripts/                download, cleaning, join, map and soundtrack scripts
output/cleaning_log.md  every cleaning step and filter with row counts
```

Raw downloads are not stored in this repository. The `scripts/pull_*.py` files download them again from
the official sources, and the build, join and filter scripts recreate every file in `data_clean/`.

## Run locally

```
pip install -r requirements.txt
streamlit run app.py
```

The soundtrack is generated in code (`scripts/make_soundtrack.py`), and the theme is an original design
not affiliated with any film or television show.
