"""Data loading and the fit-score logic. No styling lives here.

Method (approved 2026-12-08, explained on the "How This Works" page):
  1. Percentile score per factor, 0-100, computed once over the full file:
     score = average rank / number of counties with a value x 100, where rank 1
     is the worst county. The best county scores 100; ties share the average rank.
     Rent and homicide rate are ranked so that LOWER values score higher.
     Safety is ranked among the counties that have a homicide rate only.
  2. Weights: each slider (0-10) divided by the sum of the sliders, so the
     weights add up to 100%.
  3. Fit score = sum(weight x percentile score) over the four factors.
  4. Strict safety rule: when the safety weight is above 0, only counties with
     a published homicide rate are ranked. When it is 0, all counties are ranked.
"""
from pathlib import Path

import pandas as pd
import streamlit as st

DATA = Path(__file__).resolve().parent.parent / "data_clean" / "county_2023_us_factors_pop20k.csv"

# key -> settings for one factor. `direction` is +1 when higher is better.
FACTORS = {
    "rent": dict(
        col="rent_usd", label="Rent", unit="$ per month", direction=-1, fmt="${:,.0f}",
        what="Median gross monthly rent (rent plus utilities)",
        better="Lower", source="U.S. Census Bureau, American Community Survey 5-year estimates, Table B25064",
        period="2019–2023 survey years, in 2023 dollars",
    ),
    "income": dict(
        col="earn_bach_usd", label="Income", unit="$ per year", direction=1, fmt="${:,.0f}",
        what="Median yearly earnings of residents aged 25+ with a bachelor's degree",
        better="Higher", source="U.S. Census Bureau, American Community Survey 5-year estimates, Table B20004",
        period="2019–2023 survey years, in 2023 dollars",
    ),
    "safety": dict(
        col="homicide_per_100k", label="Safety", unit="homicides per 100,000 residents", direction=-1, fmt="{:,.1f}",
        what="Deaths due to homicide per 100,000 residents per year",
        better="Lower", source="County Health Rankings & Roadmaps, 2025 release (NCHS mortality files)",
        period="2016–2022",
    ),
    "culture": dict(
        col="culture_per_10k", label="Culture", unit="venues per 10,000 residents", direction=1, fmt="{:,.1f}",
        what="Arts, entertainment and recreation businesses (NAICS 71) per 10,000 residents",
        better="Higher", source="U.S. Census Bureau, County Business Patterns",
        period="2023",
    ),
}
KEYS = list(FACTORS)


def pct_col(key):
    return f"pct_{key}"


@st.cache_data
def load_data() -> pd.DataFrame:
    df = pd.read_csv(DATA, dtype={"fips": str, "state_fips": str, "GEO_ID": str})
    for key, f in FACTORS.items():
        s = df[f["col"]] * f["direction"]  # flip so that higher is always better
        df[pct_col(key)] = s.rank(pct=True, method="average") * 100  # blanks stay blank
    df["label"] = df["county_name"]
    df["affordability_pct"] = df["rent_usd"] * 12 / df["earn_bach_usd"] * 100
    return df


def normalize(raw: dict) -> dict:
    """Slider values (0-10) -> weights as fractions that add up to 1."""
    total = sum(raw.values())
    if total == 0:
        return {k: 0.0 for k in raw}
    return {k: v / total for k, v in raw.items()}


def rank_counties(df: pd.DataFrame, raw: dict) -> tuple[pd.DataFrame, int]:
    """Return (ranked table, number of counties left out by the strict safety rule)."""
    w = normalize(raw)
    out = df.copy()
    excluded = 0
    if w["safety"] > 0:
        keep = out[FACTORS["safety"]["col"]].notna()
        excluded = int((~keep).sum())
        out = out[keep].copy()
    out["fit"] = 0.0
    for key in KEYS:
        out[f"contrib_{key}"] = w[key] * out[pct_col(key)].fillna(0) if w[key] > 0 else 0.0
        out["fit"] += out[f"contrib_{key}"]
    out = out.sort_values(["fit", "population"], ascending=[False, False])
    out["rank"] = out["fit"].rank(ascending=False, method="min").astype(int)
    return out, excluded


MAP_FILE = Path(__file__).resolve().parent.parent / "assets" / "us_counties_2023_20m.geojson"


@st.cache_data
def load_county_shapes() -> dict:
    """County outlines (Census 2023 cartographic boundaries), feature id = FIPS text."""
    import json
    return json.loads(MAP_FILE.read_text(encoding="utf-8"))


DEFAULT_WEIGHTS ={"rent": 5, "income": 5, "safety": 5, "culture": 5}


def get_weights() -> dict:
    """Slider values kept in session state so every page sees the same answers."""
    if "weights" not in st.session_state:
        st.session_state["weights"] = dict(DEFAULT_WEIGHTS)
    return st.session_state["weights"]
