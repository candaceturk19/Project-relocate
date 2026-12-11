"""Data Lab: charts that explain the ranking."""
import plotly.graph_objects as go
import streamlit as st

from lib.scoring import FACTORS, KEYS, get_weights, load_county_shapes, load_data, normalize, rank_counties
from lib.theme import FACTOR_COLORS, heading, note, title

df = load_data()
weights = get_weights()

title("Data Lab", kicker="SIGNAL ANALYSIS", sub="Charts that show what drives your ranking.")

if sum(weights.values()) == 0:
    note("No weights set. Go to the Assessment and set at least one factor above 0.")
    st.stop()

ranked, excluded = rank_counties(df, weights)
w = normalize(weights)

heading("FIELD MAP")
shapes = load_county_shapes()
options = {"Fit score": None} | {f"{FACTORS[k]['label']} ({FACTORS[k]['unit']})": k for k in KEYS}
choice = st.radio("Colour the map by", list(options), horizontal=True)
key = options[choice]

all_fips = [f["id"] for f in shapes["features"]]
fig_map = go.Figure()
# base layer: every U.S. county in dark grey, so unranked counties are visible
fig_map.add_trace(go.Choropleth(
    geojson=shapes, locations=all_fips, z=[0] * len(all_fips), featureidkey="id",
    colorscale=[[0, "#1A2236"], [1, "#1A2236"]], showscale=False, marker_line_width=0.15,
    marker_line_color="#0A0E1A", hoverinfo="skip",
))
retro = [[0, "#14203A"], [0.35, "#2E6F9E"], [0.65, "#FFB347"], [1, "#FF4D55"]]
if key is None:
    data = ranked
    z, title_txt, scale = data["fit"], "Fit score (0–100)", retro
    hover = "%{customdata[0]}<br>Fit score %{z:.1f} · rank %{customdata[1]:,}<extra></extra>"
    custom = data[["county_name", "rank"]]
else:
    f = FACTORS[key]
    data = df[df[f["col"]].notna()]
    z, title_txt = data[f["col"]], f["unit"]
    scale = retro if f["direction"] > 0 else [[1 - p, c] for p, c in retro][::-1]  # red = better either way
    money = "$" in f["unit"]
    num = "$%{z:,.0f} " + f["unit"].replace("$ ", "") if money else "%{z:,.1f} " + f["unit"]
    hover = f"%{{customdata[0]}}<br>{f['label']}: {num}<extra></extra>"
    custom = data[["county_name"]]
fig_map.add_trace(go.Choropleth(
    geojson=shapes, locations=data["fips"], z=z, featureidkey="id", colorscale=scale,
    zmin=float(z.quantile(0.02)), zmax=float(z.quantile(0.98)),
    marker_line_width=0.15, marker_line_color="#0A0E1A", customdata=custom, hovertemplate=hover,
    colorbar=dict(title=dict(text=title_txt, side="top"), orientation="h", x=0.5, xanchor="center",
                  y=-0.02, yanchor="top", thickness=10, len=0.6),
))
fig_map.update_geos(scope="usa", bgcolor="#0D1424", lakecolor="#0D1424", landcolor="#1A2236",
                    showlakes=True, subunitcolor="#2E4A6B")
fig_map.update_layout(height=560, margin=dict(l=0, r=0, t=40, b=70), geo=dict(bgcolor="#0D1424"),
                      title=f"{choice} by county" + (" (counties you can be matched with)" if key is None else ""))
st.plotly_chart(fig_map, use_container_width=True)
if key is None:
    grey = "Grey counties are not ranked: under 20,000 residents"
    if excluded:
        grey += ", or no published homicide rate while Safety counts"
else:
    grey = "Grey counties have under 20,000 residents or no published value"
st.caption(grey + ". Red means better: for rent and homicides that is a lower value. "
           "The colour scale is capped at the 2nd and 98th percentiles so a few extreme counties do not wash out "
           "the rest. Boundaries: U.S. Census Bureau 2023 cartographic boundary files.")

heading("WHAT BUILDS EACH TOP SCORE")
top = ranked.head(15).iloc[::-1]
fig = go.Figure()
for k in KEYS:
    if w[k] == 0:
        continue
    fig.add_bar(y=top["county_name"], x=top[f"contrib_{k}"], name=f"{FACTORS[k]['label']} ({w[k]*100:.0f}% weight)",
                orientation="h", marker_color=FACTOR_COLORS[k],
                hovertemplate="%{y}<br>%{x:.1f} points<extra>%{fullData.name}</extra>")
fig.update_layout(barmode="stack", height=560, title="Top 15 counties: fit score split into points from each factor",
                  xaxis=dict(title="Fit score points (0–100)", range=[0, 100]),
                  legend=dict(orientation="h", y=-0.15), margin=dict(l=10, r=10, t=50, b=10))
st.plotly_chart(fig, use_container_width=True)
st.caption("Points from a factor = its weight × the county's percentile score on it. The points add up to the fit score.")

heading("RENT VS. GRADUATE PAY")
fig2 = go.Figure(go.Scatter(
    x=ranked["rent_usd"], y=ranked["earn_bach_usd"], mode="markers", text=ranked["county_name"],
    marker=dict(size=7, color=ranked["fit"], colorscale=[[0, "#1B2A4A"], [0.6, "#FFB347"], [1, "#FF4D55"]],
                cmin=0, cmax=100, colorbar=dict(title="Fit score"), line=dict(width=0)),
    hovertemplate="%{text}<br>Rent $%{x:,.0f}/month<br>Earnings $%{y:,.0f}/year<extra></extra>",
))
fig2.update_layout(height=480, title="Each dot is a ranked county, coloured by fit score",
                   xaxis=dict(title="Median gross rent ($ per month)", tickprefix="$"),
                   yaxis=dict(title="Median bachelor's earnings ($ per year)", tickprefix="$"))
st.plotly_chart(fig2, use_container_width=True)
st.caption("Top-left counties pay graduates well for low rent. Hover over a dot to see the county.")

heading("HOW SCORES ARE SPREAD")
fig3 = go.Figure(go.Histogram(x=ranked["fit"], xbins=dict(start=0, end=100, size=5), marker_color="#5CFF8A",
                              hovertemplate="Fit %{x}<br>%{y} counties<extra></extra>"))
fig3.update_layout(height=340, title=f"Fit scores of all {len(ranked):,} ranked counties",
                   xaxis=dict(title="Fit score (0–100)", range=[0, 100]), yaxis=dict(title="Number of counties"),
                   bargap=0.05)
st.plotly_chart(fig3, use_container_width=True)
if excluded:
    st.caption(f"{excluded:,} counties without a published homicide rate are not ranked while Safety counts.")
