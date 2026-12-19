import streamlit as st

import config
from modules import ui
from modules.gemini_client import GeminiError
from modules.question_generator import generate_questions
from modules.validators import InputError, build_request

ui.header("AI Interview Question Generator",
          "Choose your profile and let Gemini create questions with suggested answers.")
ui.api_key_notice()


def run_generation(request, avoid):
    """Call Gemini and keep the result in session state (old results stay on failure)."""
    try:
        with st.spinner("Gemini is writing your questions..."):
            client = ui.get_client()
            result = generate_questions(client, request, avoid)
    except GeminiError as exc:
        st.error(str(exc))
        return
    history = st.session_state.get("gen_history", [])
    st.session_state.gen_history = (history + [q.question for q in result.questions])[-60:]
    st.session_state.gen = {"request": request, "questions": result.questions,
                            "warning": result.warning, "model": client.model,
                            "saved_id": None}


with st.container(border=True):
    left, right = st.columns(2)
    with left:
        role = ui.role_inputs("gen")
        interview_type = st.selectbox("Interview type", config.INTERVIEW_TYPES)
        difficulty = st.selectbox("Difficulty", config.DIFFICULTIES)
    with right:
        experience = st.selectbox("Experience level", config.EXPERIENCE_LEVELS)
        count = st.selectbox("Number of questions", config.QUESTION_COUNTS)
        strategy = st.radio("Prompting technique", config.PROMPT_STRATEGIES, horizontal=True,
                            help="Few-shot sends example questions; zero-shot sends none.")
    skills = st.text_input("Skills (optional)", max_chars=config.MAX_SKILLS_CHARS,
                           placeholder="e.g. Python, Django, REST APIs, SQL")
    clicked = st.button("✨ Generate Questions", type="primary", width="stretch")

if clicked:
    try:
        request = build_request(job_role=role, interview_type=interview_type,
                                difficulty=difficulty, experience=experience,
                                skills=skills, count=count, strategy=strategy)
    except InputError as exc:
        st.error(str(exc))
    else:
        run_generation(request, st.session_state.get("gen_history", []))

data = st.session_state.get("gen")
if data:
    request, questions = data["request"], data["questions"]
    st.subheader(f"{len(questions)} questions for {request.job_role}")
    if data["warning"]:
        st.warning(data["warning"])
    else:
        st.success("Questions ready. Open a card to see the suggested answer.")

    col_regen, col_save, col_pdf = st.columns(3)
    with col_regen:
        regenerate = st.button("🔄 Regenerate", width="stretch",
                               help="New questions with the same settings")
    with col_save:
        if st.button("💾 Save session", width="stretch", disabled=bool(data["saved_id"])):
            data["saved_id"] = ui.get_db().save_generated(request, questions, data["model"])
            st.rerun()
    with col_pdf:
        ui.pdf_button(request.job_role, request.difficulty, request.interview_type,
                      questions, request.experience, key="gen_pdf")
    if data["saved_id"]:
        st.success(f"Saved to history as session #{data['saved_id']}.")

    if regenerate:
        before = st.session_state.gen
        run_generation(request, st.session_state.gen_history)
        if st.session_state.gen is not before:
            st.rerun()

    for number, q in enumerate(questions, 1):
        ui.question_card(number, q.model_dump())
