import streamlit as st

from modules import prompt_engineering as prompts
from modules import ui
from modules.validators import build_request

ui.header("About the Project", "BCA Generative AI mini project")

overview, how, responsible = st.tabs(["Overview", "Gemini and prompts", "Responsible AI"])

with overview:
    st.markdown("""
### Project overview
A web application that uses Google's Gemini large language model to create interview
questions with suggested answers, run a text-based mock interview and give feedback.

### Problem statement
Students preparing for placements often use fixed question lists that do not match their
role, skills or level, and they rarely get feedback on their own answers.

### Objectives
- Generate role-specific questions and suggested answers on demand.
- Provide a mock interview with constructive feedback.
- Keep a local history and export it to PDF.
- Apply prompt engineering and responsible AI practices.

### Target users
BCA/MCA/B.Tech students, fresh graduates, job seekers, and placement trainers.

### Technology stack
Python · Streamlit · Google Gemini (`google-genai` SDK) · SQLite · Pydantic · ReportLab ·
python-dotenv · Pytest
""")

with how:
    st.markdown("""
### How Gemini LLM works
Gemini is a large language model. It splits text into *tokens* and predicts, step by step,
which tokens should come next, using patterns learned in training. A *transformer* network
with *attention* lets it relate each word to the others in the prompt. It does not look
facts up in a database, so it can produce confident but wrong statements.

**Flow in this app:** your choices → validation → prompt template → Gemini API →
JSON reply → Pydantic validation → screen.

### Prompt engineering techniques
| Technique | Where it is used |
|---|---|
| Zero-shot | Generator option that sends no examples |
| Few-shot | Generator option that adds two example questions |
| Role-based | System instruction: interviewer / interview coach |
| Context-aware | Role, skills, experience and earlier questions |
| Constraint-based | Count, difficulty, fairness and length rules |
| Structured output | JSON schema built from Pydantic models |
""")
    with st.expander("See a real prompt built by this application"):
        sample = build_request(job_role="Python Developer", interview_type="Technical",
                               difficulty="Beginner", experience="Fresher",
                               skills="Python, SQL", count=5)
        st.markdown("**System instruction**")
        st.code(prompts.QUESTION_SYSTEM, language="text")
        st.markdown("**User prompt (few-shot)**")
        st.code(prompts.build_question_prompt(sample), language="text")

with responsible:
    st.markdown("""
### Responsible AI
- **Disclaimer:** all content is AI-generated and should be verified.
- **Privacy:** no login, name or contact details are collected. Data is stored on this
  computer only when you press Save, and you can delete it. Text you submit is sent to
  Google's Gemini API, whose terms apply (free-tier data may be used to improve Google's
  products), so never enter confidential information.
- **Security:** the API key stays in `.env`; input is validated and sent as data.
- **Fairness:** prompts forbid questions on protected personal characteristics, and a
  keyword filter rejects obvious ones. Neither is perfect.

### Limitations
- Answers may be inaccurate, outdated or generic.
- Scores are estimates and can differ between runs.
- Needs internet and is subject to API quotas.
- Questions may repeat across separate app sessions.
- PDF output supports Western (Latin) characters only.
- Designed for one local user; not for hiring decisions.
""")
