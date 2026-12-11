"""Home: title screen."""
import streamlit as st

from lib.scoring import FACTORS, KEYS, load_data
from lib.theme import heading, title

df = load_data()

st.write("")
title("Project Relocate", kicker="FILE 85-4 · EYES ONLY", big=True)
st.markdown(
    '<div class="rl-screen"><div class="rl-term"><span class="rl-type">'
    "&gt; WHERE SHOULD A FINANCE GRADUATE LIVE?_</span></div></div>",
    unsafe_allow_html=True,
)
st.markdown(
    f"""
It is 1985. Our research station has collected files on **{len(df):,} U.S. counties**. Answer four questions
about what matters to you: rent, pay, safety and culture. The terminal will rank every county by how well it fits you.
Then open the files side by side and investigate.
"""
)
c1, c2, _ = st.columns([1, 1, 1])
if c1.button("BEGIN ASSESSMENT ▶", type="primary", use_container_width=True):
    st.switch_page("views/assessment.py")
if c2.button("HOW IT WORKS", use_container_width=True):
    st.switch_page("views/how_it_works.py")

heading("WHAT THE TERMINAL MEASURES")
cols = st.columns(len(KEYS))
for col, k in zip(cols, KEYS):
    f = FACTORS[k]
    col.markdown(
        f"<div class='rl-screen'><div class='rl-kicker'>{f['label'].upper()}</div>"
        f"<div style='font-size:.85rem'>{f['what']}.</div>"
        f"<div style='font-size:.75rem;color:#9FB3CF;margin-top:.4rem'>{f['better']} is better · {f['period']}</div></div>",
        unsafe_allow_html=True,
    )
