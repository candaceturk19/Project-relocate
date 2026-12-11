"""Project RELOCATE, 1985: where should a finance graduate live?

Entry point for Streamlit. Run locally with:  streamlit run app.py
"""
import streamlit as st

st.set_page_config(page_title="Project RELOCATE · Where to Live", page_icon="📟", layout="wide",
                   initial_sidebar_state="collapsed")

from lib.theme import apply_theme, soundtrack  # noqa: E402  (set_page_config must run first)

apply_theme()
soundtrack()

pages = [
    st.Page("views/home.py", title="Home", icon=":material/tv:", default=True),
    st.Page("views/assessment.py", title="Assessment", icon=":material/tune:"),
    st.Page("views/case_files.py", title="Case Files", icon=":material/folder_open:"),
    st.Page("views/investigation.py", title="Investigation", icon=":material/compare_arrows:"),
    st.Page("views/data_lab.py", title="Data Lab", icon=":material/monitoring:"),
    st.Page("views/how_it_works.py", title="How This Works", icon=":material/description:"),
]
st.navigation(pages, position="top").run()
