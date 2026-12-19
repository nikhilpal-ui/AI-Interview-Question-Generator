import streamlit as st

from modules import ui

ui.header("AI-Based Interview Question Generator",
          "Practise for interviews with questions, model answers and feedback from Google Gemini.")
ui.api_key_notice()

db = ui.get_db()
stats = db.stats()
for column, (label, key) in zip(st.columns(4), [
        ("Saved questions", "questions"), ("Saved sessions", "sessions"),
        ("Mock interviews", "mocks"), ("Answers evaluated", "evaluated")]):
    with column:
        ui.stat_card(label, stats[key])

st.subheader("Quick navigation")
if st.button("✨ Generate Questions", type="primary"):
    st.switch_page("pages/generate_questions.py")
links = [("pages/mock_interview.py", "Start a mock interview", "🎤"),
         ("pages/interview_history.py", "View history", "🗂️"),
         ("pages/pdf_export.py", "Export a PDF", "📄"),
         ("pages/about.py", "About the project", "ℹ️")]
for column, (page, label, icon) in zip(st.columns(4), links):
    with column, st.container(border=True):
        st.page_link(page, label=label, icon=icon)

st.subheader("Recent activity")
recent = db.list_sessions(limit=5)
if not recent:
    st.info("No saved sessions yet. Generate questions and press **Save session**.")
for session in recent:
    with st.container(border=True):
        kind = "Mock interview" if session["session_type"] == "mock" else "Question set"
        st.markdown(f"**#{session['id']} · {kind}** · {session['created_at']}")
        ui.badges(session["job_role"], session["difficulty"], session["interview_type"],
                  f"{session['question_count']} questions")
