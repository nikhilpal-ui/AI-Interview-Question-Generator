import streamlit as st

from modules import ui

ui.header("PDF Export", "Download any saved session as a formatted PDF.")

db = ui.get_db()
sessions = db.list_sessions()
if not sessions:
    st.info("Save a session first, then it can be exported here.")
    st.page_link("pages/generate_questions.py", label="Go to the generator", icon="✨")
    st.stop()

by_id = {s["id"]: s for s in sessions}
session_id = st.selectbox(
    "Saved session", list(by_id),
    format_func=lambda i: f"#{i} · {by_id[i]['created_at']} · {by_id[i]['job_role']} "
                          f"({by_id[i]['question_count']} questions)")
session = db.get_session(session_id)

with st.container(border=True):
    ui.badges(session["job_role"], session["difficulty"], session["interview_type"],
              f"{len(session['questions'])} questions")
    st.write("The PDF contains the project heading, your settings, the generation date, "
             "every question and its suggested answer.")
    ui.pdf_button(session["job_role"], session["difficulty"], session["interview_type"],
                  session["questions"], session["experience"], session["created_at"],
                  key="export_pdf")
