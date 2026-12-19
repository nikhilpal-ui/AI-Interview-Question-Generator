"""Shared Streamlit helpers used by the pages."""
import html

import streamlit as st

import config
from modules.database import Database
from modules.gemini_client import GeminiClient
from modules.pdf_generator import generate_pdf


def get_db() -> Database:
    return Database(config.get_settings().db_path)


def get_client() -> GeminiClient:
    return GeminiClient(config.get_settings())


def header(title: str, subtitle: str) -> None:
    st.markdown(f'<div class="hero"><h1>{html.escape(title)}</h1>'
                f"<p>{html.escape(subtitle)}</p></div>", unsafe_allow_html=True)


def stat_card(label: str, value) -> None:
    st.markdown(f'<div class="stat"><div class="stat-value">{html.escape(str(value))}</div>'
                f'<div class="stat-label">{html.escape(label)}</div></div>',
                unsafe_allow_html=True)


def badges(*labels: str) -> None:
    spans = "".join(f'<span class="badge">{html.escape(x)}</span>' for x in labels if x)
    st.markdown(spans, unsafe_allow_html=True)


def api_key_notice() -> None:
    if not config.get_settings().api_key:
        st.warning("Gemini API key is not set. Add it to the `.env` file (see README) "
                   "to generate questions. Saved history and PDF export still work.")


def question_card(number: int, q: dict, expanded: bool = False) -> None:
    """One question in an expandable card. `q` is a dict."""
    with st.expander(f"**Q{number}.** {q['question']}", expanded=expanded):
        badges(q["category"], q["difficulty"], q["topic"])
        st.markdown("**Suggested answer**")
        st.markdown(q["suggested_answer"])


def feedback_block(score: int, text: str, strengths: list, weaknesses: list,
                   suggestions: list) -> None:
    st.markdown(f'<div class="score">AI-estimated practice score: <b>{int(score)}/10</b></div>',
                unsafe_allow_html=True)
    st.markdown(text)
    columns = st.columns(3)
    for column, title, items in zip(columns,
                                    ["✅ Strengths", "⚠️ Weaknesses", "💡 Suggestions"],
                                    [strengths, weaknesses, suggestions]):
        with column, st.container(border=True):
            st.markdown(f"**{title}**")
            st.markdown("\n".join(f"- {x}" for x in items) or "_None noted._")


def pdf_button(job_role, difficulty, interview_type, questions, experience="",
               created_at=None, key="pdf") -> None:
    try:
        data = generate_pdf(job_role, difficulty, interview_type, questions,
                            experience, created_at)
    except Exception as exc:  # show a message instead of a traceback
        st.error(f"Could not create the PDF: {exc}")
        return
    safe = "".join(c if c.isalnum() else "_" for c in job_role) or "interview"
    st.download_button("⬇️ Download PDF", data, file_name=f"{safe}_questions.pdf",
                       mime="application/pdf", key=key, width="stretch")


def role_inputs(prefix: str) -> str:
    """Job-role dropdown with a text box for a custom role."""
    role = st.selectbox("Job role", config.JOB_ROLES, key=f"{prefix}_role")
    if role == "Custom role":
        role = st.text_input("Custom job role", max_chars=config.MAX_ROLE_CHARS,
                             placeholder="e.g. DevOps Engineer", key=f"{prefix}_custom")
    return role
