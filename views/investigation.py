"""Investigation: compare two counties side by side."""
from html import escape

import plotly.graph_objects as go
import streamlit as st

from lib.scoring import FACTORS, KEYS, get_weights, load_data, normalize, pct_col, rank_counties
from lib.theme import FACTOR_COLORS, GREEN, RED_LT, heading, note, title

df = load_data()
weights = get_weights()
have_weights = sum(weights.values()) > 0
ranked, excluded = rank_counties(df, weights) if have_weights else (None, 0)

title("Investigation", kicker="STEP 3 OF 3 · SIDE-BY-SIDE",
      sub="Pick two counties. The better value on each factor is marked ★.")

names = df.sort_values("county_name")["county_name"].tolist()
default_a = ranked.iloc[0]["county_name"] if have_weights else "Benton County, Arkansas"
default_b = "Benton County, Arkansas" if default_a != "Benton County, Arkansas" else names[0]
st.session_state.setdefault("cmp_a", default_a)
st.session_state.setdefault("cmp_b", default_b)

c1, c2 = st.columns(2)
a_name = c1.selectbox("Subject A", names, key="cmp_a")
b_name = c2.selectbox("Subject B", names, key="cmp_b")
A = df[df["county_name"] == a_name].iloc[0]
B = df[df["county_name"] == b_name].iloc[0]


def standing(row):
    if not have_weights:
        return "No ranking yet: answer the Assessment first."
    hit = ranked[ranked["fips"] == row["fips"]]
    if hit.empty:
        return "Not ranked: no published homicide rate while Safety counts."
    h = hit.iloc[0]
    return f"Fit score {h['fit']:.1f} / 100 · rank {int(h['rank']):,} of {len(ranked):,}"


def folder(row, other, tab):
    lines = ""
    for k in KEYS:
        f = FACTORS[k]
        v, o = row[f["col"]], other[f["col"]]
        shown = f["fmt"].format(v).replace("$", "&#36;") if v == v else "no data"
        star = ""
        if v == v and o == o and v != o and ((v < o) == (f["direction"] < 0)):
            star = " ★"
        sc = row[pct_col(k)]
        sc = f"{sc:.0f}" if sc == sc else "–"
        lines += (f"<tr><td>{f['label']}<br><span style='font-size:.7rem;color:#555'>{escape(f['unit'])}</span></td>"
                  f"<td style='text-align:right'><b>{shown}{star}</b></td><td style='text-align:right'>{sc}</td></tr>")
    afford = row["affordability_pct"]
    return (
        f"<div class='rl-folder' data-tab='{tab}'><div class='paper'>"
        f"<h4>{escape(row['county_name'])}</h4>"
        f"<div class='meta'>FIPS {row['fips']} · population {int(row['population']):,}<br>{escape(standing(row))}</div>"
        f"<table style='width:100%;border-collapse:collapse;font-size:.85rem'>"
        f"<tr><td><b>Factor</b></td><td style='text-align:right'><b>Value</b></td>"
        f"<td style='text-align:right'><b>Score</b></td></tr>{lines}</table>"
        f"<div class='meta' style='margin-top:.6rem'>A year of median rent equals {afford:.0f}% of median bachelor's earnings.</div>"
        f"</div></div>"
    )


f1, f2 = st.columns(2, gap="large")
f1.markdown(folder(A, B, "SUBJECT A"), unsafe_allow_html=True)
f2.markdown(folder(B, A, "SUBJECT B"), unsafe_allow_html=True)
st.caption("Score = percentile score, 0–100, where 100 is the best county on that factor. "
           "★ marks the better value: lower rent and homicide rate, higher earnings and culture.")

heading("SCORE READOUT")
labels = [FACTORS[k]["label"] for k in KEYS]
fig = go.Figure()
for row, color in [(A, RED_LT), (B, GREEN)]:
    fig.add_bar(y=labels, x=[row[pct_col(k)] for k in KEYS], name=row["county_name"], orientation="h",
                marker_color=color, hovertemplate="%{y}: %{x:.0f} / 100<extra>%{fullData.name}</extra>")
fig.update_layout(barmode="group", title="Percentile score by factor (100 = best county)", height=360,
                  xaxis=dict(title="Percentile score (0–100)", range=[0, 100]), yaxis=dict(autorange="reversed"),
                  legend=dict(orientation="h", y=-0.25))
st.plotly_chart(fig, use_container_width=True)
if any(row[pct_col("safety")] != row[pct_col("safety")] for row in (A, B)):
    note("A county with no Safety bar has no published homicide rate.")
