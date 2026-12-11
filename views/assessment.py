"""Assessment: the visitor's answers become the factor weights."""
import streamlit as st

from lib.scoring import FACTORS, KEYS, get_weights, normalize
from lib.theme import heading, note, title, weight_meter

weights = get_weights()

PRESETS = {
    "Balanced": {"rent": 5, "income": 5, "safety": 5, "culture": 5},
    "Tight budget": {"rent": 10, "income": 4, "safety": 5, "culture": 2},
    "Career first": {"rent": 3, "income": 10, "safety": 4, "culture": 4},
    "Night owl": {"rent": 4, "income": 5, "safety": 3, "culture": 10},
}

QUESTIONS = {
    "rent": "How much does a LOW RENT matter to you?",
    "income": "How much do HIGH LOCAL PAY levels for graduates matter?",
    "safety": "How much does a LOW HOMICIDE RATE matter?",
    "culture": "How much do ARTS, ENTERTAINMENT and RECREATION matter?",
}


def apply_preset(name):
    for k, v in PRESETS[name].items():
        weights[k] = v
        st.session_state[f"_w_{k}"] = v


def save(key):
    weights[key] = st.session_state[f"_w_{key}"]


title("Recruitment Questionnaire", kicker="STEP 1 OF 3 · CALIBRATION",
      sub="Rate each factor from 0 (do not care) to 10 (essential). Your answers become the weights.")

heading("QUICK PROFILES")
cols = st.columns(len(PRESETS))
for col, name in zip(cols, PRESETS):
    col.button(name, on_click=apply_preset, args=(name,), use_container_width=True)

heading("QUESTIONNAIRE")
left, right = st.columns([3, 2], gap="large")
with left:
    for key in KEYS:
        f = FACTORS[key]
        st.session_state.setdefault(f"_w_{key}", weights[key])
        st.slider(
            f"{QUESTIONS[key]}  ({f['label']}: {f['better'].lower()} is better)",
            min_value=0, max_value=10, step=1, key=f"_w_{key}", on_change=save, args=(key,),
        )

with right:
    st.markdown("**Weights your answers produce**")
    w = normalize(weights)
    if sum(weights.values()) == 0:
        note("All four answers are 0. Set at least one factor above 0 to produce a ranking.")
    else:
        weight_meter({k: w[k] * 100 for k in KEYS}, {k: FACTORS[k]["label"] for k in KEYS})
        st.caption(
            "Each weight = your answer ÷ the sum of your four answers. "
            f"Your answers add up to {sum(weights.values())}, so the weights add up to 100%."
        )
        if w["safety"] > 0:
            note("Safety counts in your ranking, so only counties with a published homicide rate can be ranked. "
                 "Set Safety to 0 to include every county.")

st.write("")
if st.button("RUN ANALYSIS ▶", type="primary", disabled=sum(weights.values()) == 0):
    st.switch_page("views/case_files.py")
