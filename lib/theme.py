"""Shared 1985 'Project RELOCATE' look: CSS, small HTML pieces, chart style.

Every page calls apply_theme() first. Nothing here touches the scoring.
All text that comes from data passes through html.escape before display.
"""
from html import escape
from pathlib import Path

import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st

# ---- palette (contrast-checked against BG: text 14.9:1, red-lt 5.9:1, green 14.8:1, amber 10.8:1)
BG, PANEL, BORDER = "#0A0E1A", "#121A2E", "#2E4A6B"
RED, RED_LT = "#E3262E", "#FF4D55"
TEXT, MUTED = "#E8E2D0", "#9FB3CF"
GREEN, AMBER, BLUE = "#5CFF8A", "#FFB347", "#6FA8DC"
FACTOR_COLORS = {"rent": AMBER, "income": GREEN, "safety": BLUE, "culture": RED_LT}

FONTS = (
    "https://fonts.googleapis.com/css2?family=Playfair+Display:wght@900"
    "&family=Press+Start+2P&family=VT323&family=IBM+Plex+Mono:wght@400;600"
    "&family=IBM+Plex+Sans:wght@400;600&display=swap"
)

CSS = f"""
<style>
@import url('{FONTS}');
:root {{
  --bg:{BG}; --panel:{PANEL}; --border:{BORDER}; --red:{RED}; --red-lt:{RED_LT};
  --text:{TEXT}; --muted:{MUTED}; --green:{GREEN}; --amber:{AMBER};
}}
html, body, [data-testid="stAppViewContainer"] {{ background: var(--bg); }}
[data-testid="stAppViewContainer"] * {{ font-family: 'IBM Plex Sans', sans-serif; }}
[data-testid="stAppViewContainer"] .material-symbols-rounded,
[data-testid="stAppViewContainer"] [data-testid="stIconMaterial"] {{ font-family: 'Material Symbols Rounded' !important; }}
[data-testid="stHeader"] {{ background: rgba(10,14,26,.92); border-bottom: 1px solid var(--border); }}

/* CRT scan lines + film grain: fixed, faint, never blocks clicks */
[data-testid="stAppViewContainer"]::before {{
  content:""; position:fixed; inset:0; pointer-events:none; z-index:999990;
  background: repeating-linear-gradient(to bottom, rgba(255,255,255,.025) 0 1px, transparent 1px 3px);
}}
[data-testid="stAppViewContainer"]::after {{
  content:""; position:fixed; inset:-50%; pointer-events:none; z-index:999991; opacity:.05;
  background-image:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='160' height='160'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2'/></filter><rect width='100%' height='100%' filter='url(%23n)'/></svg>");
  animation: grain 1.2s steps(4) infinite;
}}
@keyframes grain {{ 0%{{transform:translate(0,0)}} 25%{{transform:translate(-3%,2%)}} 50%{{transform:translate(2%,-3%)}} 75%{{transform:translate(-2%,-1%)}} }}

/* headings */
h1, h2, h3 {{ color: var(--text); }}
.rl-title {{
  font-family:'Playfair Display', serif !important; font-weight:900; text-transform:uppercase;
  letter-spacing:.04em; line-height:1.05; color:transparent; -webkit-text-stroke: 2px var(--red);
  text-shadow: 0 0 12px rgba(227,38,46,.55), 0 0 32px rgba(227,38,46,.25);
  margin:.2rem 0 .4rem; font-size: clamp(1.8rem, 5.5vw, 3.4rem);
  overflow-wrap: normal; word-break: keep-all; hyphens: none;
}}
.rl-title.big {{ font-size: clamp(2.1rem, 8.5vw, 5.8rem); }}
.rl-title .bar {{ display:block; height:3px; background:var(--red); box-shadow:0 0 10px var(--red); margin-top:.35rem; }}
.rl-kicker {{ font-family:'Press Start 2P', monospace !important; font-size:.68rem; color:var(--amber);
  letter-spacing:.12em; margin-bottom:.2rem; }}
.rl-sub {{ font-family:'IBM Plex Mono', monospace !important; color:var(--muted); font-size:1rem; }}
.rl-h {{ font-family:'Press Start 2P', monospace !important; font-size:.85rem; color:var(--red-lt);
  letter-spacing:.08em; margin:1.6rem 0 .6rem; border-bottom:1px dashed var(--border); padding-bottom:.5rem; }}

/* panels: "computer screen" */
.rl-screen {{ background:var(--panel); border:2px solid var(--border); border-radius:10px; padding:1rem 1.2rem;
  box-shadow: inset 0 0 40px rgba(0,0,0,.6), 0 0 0 1px #000; margin-bottom:1rem; }}
.rl-screen, .rl-screen * {{ font-family:'IBM Plex Mono', monospace !important; }}
.rl-term {{ font-family:'VT323', monospace !important; color:var(--green); font-size:1.35rem; line-height:1.25;
  text-shadow:0 0 6px rgba(92,255,138,.45); }}
.rl-note {{ border-left:4px solid var(--amber); background:rgba(255,179,71,.07); padding:.7rem 1rem; border-radius:4px;
  font-family:'IBM Plex Mono', monospace !important; color:var(--text); margin:.6rem 0 1rem; }}

/* case-file cards */
.rl-grid {{ display:grid; grid-template-columns:repeat(auto-fill, minmax(260px,1fr)); gap:14px; }}
.rl-card {{ position:relative; background:#E9DFC4; color:#1B1B1B; border-radius:4px 14px 4px 4px; padding:1rem 1rem .8rem;
  box-shadow: 0 6px 0 #B9AA84, 0 10px 18px rgba(0,0,0,.5); }}
.rl-card * {{ font-family:'IBM Plex Mono', monospace !important; color:#1B1B1B; }}
.rl-card .tab {{ position:absolute; top:-12px; left:14px; background:#E9DFC4; padding:2px 10px; border-radius:6px 6px 0 0;
  font-size:.7rem; font-weight:600; letter-spacing:.08em; }}
.rl-card .rank {{ font-family:'Press Start 2P', monospace !important; font-size:.75rem; color:#8E1116; }}
.rl-card .name {{ font-weight:600; font-size:1.02rem; margin:.35rem 0 .15rem; line-height:1.25; }}
.rl-card .fit {{ font-family:'VT323', monospace !important; font-size:2.1rem; color:#8E1116; line-height:1; }}
.rl-card table {{ width:100%; font-size:.78rem; border-collapse:collapse; margin-top:.4rem; }}
.rl-card td {{ padding:2px 0; border-bottom:1px dotted #9C8F6E; }}
.rl-card td.r {{ text-align:right; }}
.rl-stamp {{ position:absolute; right:10px; top:12px; transform:rotate(8deg); border:3px solid #B3141B; color:#B3141B !important;
  font-family:'Press Start 2P', monospace !important; font-size:.55rem; padding:4px 6px; opacity:.85; letter-spacing:.06em; }}

/* folder (comparison) */
.rl-folder {{ background:#C9A86A; border-radius:4px 16px 6px 6px; padding:1.1rem 1rem 1rem; position:relative;
  box-shadow: 0 8px 18px rgba(0,0,0,.55); margin-top:14px; }}
.rl-folder:before {{ content:attr(data-tab); position:absolute; top:-14px; left:0; background:#C9A86A; padding:3px 14px;
  border-radius:8px 8px 0 0; font-family:'Press Start 2P', monospace; font-size:.55rem; color:#3B2A0C; }}
.rl-folder .paper {{ background:#F3EEDF; border-radius:3px; padding:.9rem 1rem; }}
.rl-folder .paper, .rl-folder .paper * {{ font-family:'IBM Plex Mono', monospace !important; color:#1B1B1B; }}
.rl-folder h4 {{ margin:0 0 .3rem; font-size:1.05rem; }}
.rl-folder .meta {{ font-size:.78rem; color:#4A4A4A !important; margin-bottom:.5rem; }}

/* buttons: arcade controls */
[data-testid="stPageLink"] a {{ padding:.45rem .8rem !important; }}
.stButton > button, .stFormSubmitButton > button, [data-testid="stPageLink"] a {{
  font-family:'Press Start 2P', monospace !important; font-size:.7rem !important; letter-spacing:.06em;
  border:2px solid var(--red) !important; border-radius:6px !important; box-shadow: 0 4px 0 #6E0E12;
  transition: transform .08s, box-shadow .08s;
}}
.stButton > button p, .stFormSubmitButton > button p, [data-testid="stPageLink"] a p, .stDownloadButton > button p {{
  font-family:'Press Start 2P', monospace !important; font-size:.7rem !important; line-height:1.5;
  white-space:normal !important; overflow:visible !important; text-overflow:clip !important; }}
.stDownloadButton > button {{ border:2px solid var(--border) !important; border-radius:6px !important; }}
.stButton > button[kind="primary"] {{ background:var(--red) !important; color:#fff !important; }}
.stButton > button:active {{ transform: translateY(3px); box-shadow: 0 1px 0 #6E0E12; }}
.stButton > button:focus-visible {{ outline:3px solid var(--amber) !important; outline-offset:2px; }}

/* sliders + labels */
[data-testid="stSlider"] label p, [data-testid="stSelectbox"] label p, [data-testid="stCheckbox"] label p {{
  font-family:'IBM Plex Mono', monospace !important; color:var(--text) !important; font-size:.95rem; }}

/* status light */
.rl-status {{ font-family:'VT323', monospace !important; color:var(--green); font-size:1.15rem; display:flex; align-items:center; gap:.5rem;
  margin-bottom:.8rem; }}
.rl-dot {{ width:10px; height:10px; border-radius:50%; background:var(--green); box-shadow:0 0 8px var(--green); animation: blink 1.6s steps(2) infinite; }}
@keyframes blink {{ 50% {{ opacity:.25; }} }}

/* typewriter (home page only) */
.rl-type {{ display:inline-block; overflow:hidden; white-space:nowrap; border-right:3px solid var(--green); max-width:100%;
  animation: type 2.6s steps(48) .3s both, caret 1s step-end 4; }}
@keyframes type {{ from {{ width:0 }} to {{ width:100% }} }}
@keyframes caret {{ 50% {{ border-color: transparent }} }}

/* weight meter */
.rl-meter {{ display:grid; grid-template-columns: 92px 1fr 64px; align-items:center; gap:10px; margin:.35rem 0; }}
.rl-meter .lab {{ font-family:'Press Start 2P', monospace !important; font-size:.6rem; color:var(--text); }}
.rl-meter .track {{ height:16px; background:#060912; border:1px solid var(--border); border-radius:3px; overflow:hidden; }}
.rl-meter .fill {{ height:100%; background: repeating-linear-gradient(90deg, currentColor 0 10px, transparent 10px 12px); }}
.rl-meter .val {{ font-family:'VT323', monospace !important; font-size:1.4rem; color:var(--text); text-align:right; }}

/* soundtrack player: small cassette-deck strip at the top right */
.st-key-rl_soundtrack {{ max-width: 340px; margin-left:auto; background:var(--panel); border:1px solid var(--border);
  border-radius:8px; padding:.45rem .6rem .2rem; gap:.25rem; }}
.rl-music-label {{ font-family:'Press Start 2P', monospace !important; font-size:.55rem; color:var(--amber); letter-spacing:.08em;
  line-height:1.7; display:block; padding-bottom:.9rem; }}
.st-key-rl_soundtrack audio {{ width:100%; height:36px; filter: invert(.88) hue-rotate(180deg) saturate(.6); }}
@media (max-width: 640px) {{ .st-key-rl_soundtrack {{ max-width:none; }} }}

/* dataframe frame */
[data-testid="stDataFrame"] {{ border:2px solid var(--border); border-radius:8px; }}

@media (max-width: 640px) {{
  .rl-meter {{ grid-template-columns: 74px 1fr 56px; }}
  .rl-type {{ white-space:normal; border-right:none; animation:none; }}
}}
@media (prefers-reduced-motion: reduce) {{
  *, *::before, *::after {{ animation:none !important; transition:none !important; }}
}}
</style>
"""


def apply_theme():
    st.markdown(CSS, unsafe_allow_html=True)


SOUNDTRACK = Path(__file__).resolve().parent.parent / "assets" / "soundtrack.wav"


def soundtrack():
    """Original synth loop (made by scripts/make_soundtrack.py). Plays only when the visitor presses play."""
    if not SOUNDTRACK.exists():
        return
    with st.container(key="rl_soundtrack"):
        st.markdown('<div class="rl-music-label">&#9835; SOUNDTRACK</div>', unsafe_allow_html=True)
        st.audio(str(SOUNDTRACK), format="audio/wav", loop=True)


STATUS = '<div class="rl-status"><span class="rl-dot"></span>SYSTEM ONLINE · TERMINAL 85</div>'


def title(text: str, kicker: str = "", sub: str = "", big: bool = False):
    k = f'<div class="rl-kicker">{escape(kicker)}</div>' if kicker else ""
    s = f'<div class="rl-sub">{escape(sub)}</div>' if sub else ""
    cls = "rl-title big" if big else "rl-title"
    st.markdown(f'{STATUS}{k}<div class="{cls}" role="heading" aria-level="1">{escape(text)}<span class="bar"></span></div>{s}',
                unsafe_allow_html=True)


def heading(text: str):
    st.markdown(f'<div class="rl-h" role="heading" aria-level="2">&#9658; {escape(text)}</div>', unsafe_allow_html=True)


def note(html_text: str):
    """Amber notice box. Caller passes trusted, already-escaped HTML."""
    st.markdown(f'<div class="rl-note">{html_text}</div>', unsafe_allow_html=True)


def weight_meter(weights_pct: dict, labels: dict):
    rows = []
    for key, pct in weights_pct.items():
        color = FACTOR_COLORS[key]
        rows.append(
            f'<div class="rl-meter"><span class="lab">{escape(labels[key]).upper()}</span>'
            f'<span class="track" role="img" aria-label="{escape(labels[key])} weight {pct:.0f} percent">'
            f'<span class="fill" style="display:block;width:{pct:.1f}%;color:{color}"></span></span>'
            f'<span class="val">{pct:.0f}%</span></div>'
        )
    st.markdown('<div class="rl-screen">' + "".join(rows) + "</div>", unsafe_allow_html=True)


# ---- Plotly chart style used by every chart
pio.templates["relocate"] = go.layout.Template(
    layout=dict(
        paper_bgcolor=PANEL, plot_bgcolor="#0D1424",
        font=dict(family="IBM Plex Mono, monospace", color=TEXT, size=13),
        title=dict(font=dict(family="IBM Plex Mono, monospace", size=15, color=TEXT)),
        colorway=[RED_LT, GREEN, AMBER, BLUE, "#C792EA"],
        xaxis=dict(gridcolor="#1F2C45", zerolinecolor=BORDER, linecolor=BORDER),
        yaxis=dict(gridcolor="#1F2C45", zerolinecolor=BORDER, linecolor=BORDER),
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color=TEXT)),
        hoverlabel=dict(bgcolor="#060912", font=dict(family="IBM Plex Mono, monospace", color=GREEN)),
        margin=dict(l=10, r=10, t=50, b=10),
    )
)
pio.templates.default = "relocate"
