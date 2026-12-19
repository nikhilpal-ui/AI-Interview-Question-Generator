"""Entry point. Run with:  streamlit run app.py"""
from pathlib import Path

import streamlit as st

import config

st.set_page_config(page_title="AI Interview Question Generator", page_icon="🎯",
                   layout="wide")

css = (Path(__file__).parent / "assets" / "style.css").read_text(encoding="utf-8")
st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)

pages = [
    st.Page("pages/dashboard.py", title="Dashboard", icon="🏠", default=True),
    st.Page("pages/generate_questions.py", title="Question Generator", icon="✨"),
    st.Page("pages/mock_interview.py", title="Mock Interview", icon="🎤"),
    st.Page("pages/interview_history.py", title="Interview History", icon="🗂️"),
    st.Page("pages/pdf_export.py", title="PDF Export", icon="📄"),
    st.Page("pages/about.py", title="About Project", icon="ℹ️"),
]
navigation = st.navigation(pages)

with st.sidebar:
    st.caption(f"Model: `{config.get_settings().model}`")
    st.caption(config.DISCLAIMER)

navigation.run()
