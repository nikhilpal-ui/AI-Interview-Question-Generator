import streamlit as st

from modules import ui

ui.header("Interview History", "Review or delete the sessions saved on this computer.")

db = ui.get_db()
if message := st.session_state.pop("history_message", None):
    st.success(message)

sessions = db.list_sessions()
if not sessions:
    st.info("No saved sessions yet.")
    st.stop()


def label(s):
    kind = "Mock" if s["session_type"] == "mock" else "Questions"
    return f"#{s['id']} · {s['created_at']} · {kind} · {s['job_role']} · {s['difficulty']}"


by_id = {s["id"]: s for s in sessions}
session_id = st.selectbox("Choose a session", list(by_id), format_func=lambda i: label(by_id[i]))
session = db.get_session(session_id)

ui.badges(f"Session #{session['id']}", session["created_at"], session["job_role"],
          session["difficulty"], session["interview_type"], session["experience"])
if session["skills"]:
    st.caption(f"Skills: {session['skills']}")

for q in session["questions"]:
    ui.question_card(q["position"], q)
    if session["session_type"] != "mock":
        continue
    with st.container(border=True):
        if q["skipped"]:
            st.caption(f"Q{q['position']}: skipped")
        elif q["feedback"]:
            st.markdown(f"**Your answer to Q{q['position']}**")
            st.text(q["answer"])
            ui.feedback_block(q["estimated_score"], q["feedback"], q["strengths"],
                              q["weaknesses"], q["suggestions"])
        else:
            st.caption(f"Q{q['position']}: not attempted")

ui.pdf_button(session["job_role"], session["difficulty"], session["interview_type"],
              session["questions"], session["experience"], session["created_at"],
              key="history_pdf")

st.divider()
st.subheader("Delete history")
confirm = st.checkbox("I understand that deletion cannot be undone", key=f"confirm_{session_id}")
col_one, col_all = st.columns(2)
if col_one.button("🗑️ Delete this session", disabled=not confirm, width="stretch"):
    db.delete_session(session_id)
    st.session_state.history_message = f"Session #{session_id} deleted."
    st.rerun()
if col_all.button("Delete ALL history", disabled=not confirm, width="stretch"):
    db.delete_all()
    st.session_state.history_message = "All history deleted."
    st.rerun()
