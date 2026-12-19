import streamlit as st

import config
from modules import mock_interview as mock
from modules import ui
from modules.gemini_client import GeminiError
from modules.question_generator import generate_questions
from modules.validators import InputError, build_request

ui.header("AI Mock Interview",
          "Answer one question at a time and get constructive practice feedback.")
ui.api_key_notice()
st.caption("Do not type personal details (name, phone, address). Your answers are sent to "
           "the Gemini API for evaluation.")


def setup_screen():
    with st.container(border=True):
        left, right = st.columns(2)
        with left:
            role = ui.role_inputs("mock")
            difficulty = st.selectbox("Difficulty", config.DIFFICULTIES, key="mock_diff")
            count = st.selectbox("Number of questions", config.MOCK_COUNTS, index=1)
        with right:
            interview_type = st.selectbox("Interview type", config.INTERVIEW_TYPES, index=3)
            experience = st.selectbox("Experience level", config.EXPERIENCE_LEVELS,
                                      key="mock_exp")
            skills = st.text_input("Skills (optional)", key="mock_skills",
                                   max_chars=config.MAX_SKILLS_CHARS)
        start = st.button("🎤 Start interview", type="primary", width="stretch")

    if not start:
        return
    try:
        request = build_request(job_role=role, interview_type=interview_type,
                                difficulty=difficulty, experience=experience,
                                skills=skills, count=count)
        with st.spinner("Preparing your interview..."):
            client = ui.get_client()
            result = generate_questions(client, request)
    except (InputError, GeminiError) as exc:
        st.error(str(exc))
        return
    # A new run number gives every interview fresh answer boxes.
    st.session_state.mock_run = st.session_state.get("mock_run", 0) + 1
    st.session_state.mock = mock.MockInterview(request, result.questions)
    st.session_state.mock_saved = None
    st.session_state.mock_model = client.model
    st.rerun()


def question_screen(interview):
    total = len(interview.questions)
    st.progress((interview.index + (interview.state == mock.FEEDBACK)) / total,
                text=f"Question {interview.index + 1} of {total}")
    q = interview.current_question
    with st.container(border=True):
        ui.badges(q.category, q.difficulty, q.topic)
        st.markdown(f"#### {q.question}")

    if interview.state == mock.ANSWERING:
        answer = st.text_area("Your answer", height=180, max_chars=config.MAX_ANSWER_CHARS,
                              key=f"answer_{st.session_state.mock_run}_{interview.index}")
        col_submit, col_skip, col_end = st.columns(3)
        if col_submit.button("Submit answer", type="primary", width="stretch"):
            try:
                with st.spinner("Gemini is reviewing your answer..."):
                    interview.submit_answer(ui.get_client(), answer)
                st.rerun()
            except (InputError, GeminiError) as exc:
                st.error(str(exc))
        if col_skip.button("Skip question", width="stretch"):
            interview.skip()
            st.rerun()
        if col_end.button("End interview", width="stretch"):
            interview.finish()
            st.rerun()
        return

    turn = interview.current_turn
    if turn.skipped:
        st.info("You skipped this question.")
    else:
        st.markdown("**Your answer**")
        st.text(turn.answer)
        f = turn.feedback
        ui.feedback_block(f.estimated_score, f.feedback, f.strengths, f.weaknesses,
                          f.suggestions)
    with st.expander("Show a suggested answer"):
        st.markdown(q.suggested_answer)
    label = "See final summary" if interview.is_last else "Next question ➡️"
    if st.button(label, type="primary"):
        interview.next_question()
        st.rerun()


def summary_screen(interview):
    summary = interview.summary()
    st.subheader("Interview summary")
    average = summary["average_score"]
    cards = [("Questions", summary["total"]), ("Answered", summary["answered"]),
             ("Skipped", summary["skipped"]),
             ("Average estimated score", "—" if average is None else f"{average}/10")]
    for column, (label, value) in zip(st.columns(4), cards):
        with column:
            ui.stat_card(label, value)
    st.info("Scores are AI estimates for practice only. They are not an objective measure "
            "of your ability and must not be used for hiring decisions.")

    for title, key in [("✅ Strengths shown", "strengths"),
                       ("💡 What to work on", "suggestions")]:
        if summary[key]:
            st.markdown(f"**{title}**")
            st.markdown("\n".join(f"- {x}" for x in summary[key]))

    st.markdown("**Question by question**")
    for number, (q, turn) in enumerate(zip(interview.questions, interview.turns), 1):
        score = f"{turn.feedback.estimated_score}/10" if turn.feedback else \
            ("skipped" if turn.skipped else "not attempted")
        with st.expander(f"Q{number}. {q.question} — {score}"):
            if turn.feedback:
                st.markdown("**Your answer**")
                st.text(turn.answer)
                st.markdown(turn.feedback.feedback)
            st.markdown("**Suggested answer**")
            st.markdown(q.suggested_answer)

    col_save, col_new = st.columns(2)
    if col_save.button("💾 Save to history", width="stretch",
                       disabled=bool(st.session_state.mock_saved)):
        st.session_state.mock_saved = ui.get_db().save_mock(
            interview, st.session_state.mock_model)
        st.rerun()
    if col_new.button("Start a new interview", type="primary", width="stretch"):
        del st.session_state.mock
        st.rerun()
    if st.session_state.mock_saved:
        st.success(f"Saved as session #{st.session_state.mock_saved}.")


interview = st.session_state.get("mock")
if interview is None:
    setup_screen()
elif interview.state == mock.SUMMARY:
    summary_screen(interview)
else:
    question_screen(interview)
