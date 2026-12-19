# BCA Mini Project Report

> Formatting for submission: A4, Times New Roman 12 pt, 1.5 line spacing, each numbered
> chapter on a new page. Replace every [bracketed] placeholder. Check your college's own
> format, which overrides this one.

---

## 1. Cover Page

**[COLLEGE NAME]**
**[Affiliated University]**

**A Mini Project Report on**

# AI-BASED INTERVIEW QUESTION GENERATOR USING GOOGLE GEMINI LLM

Submitted in partial fulfilment of the requirements for the degree of
**Bachelor of Computer Applications**

Submitted by: **[Student Name]** ([Register Number])
Under the guidance of: **[Guide Name, Designation]**

Department of [Department Name] · Academic Year [20XX–XX]

---

## 2. Certificate

**[COLLEGE NAME] – Department of [Department Name]**

This is to certify that the mini project titled **"AI-Based Interview Question Generator
Using Google Gemini LLM"** is a bonafide record of work carried out by **[Student Name]**,
Register Number **[Number]**, in partial fulfilment of the requirements for the Bachelor of
Computer Applications during the academic year [20XX–XX].

Internal Guide: ____________  Head of Department: ____________

Internal Examiner: ____________  External Examiner: ____________

Date: ____________  College Seal:

---

## 3. Declaration

I, **[Student Name]**, declare that this project report is a record of work done by me under
the guidance of **[Guide Name]**, and that it has not been submitted elsewhere for any
degree or diploma. Tools and sources used, including AI assistance, are acknowledged as
required by the college: [describe the assistance you used, following college policy].

Place: ____________  Date: ____________  Signature: ____________

---

## 4. Acknowledgement

I express my sincere gratitude to **[Principal Name]**, Principal, and **[HOD Name]**, Head
of the Department, for providing the facilities for this project. I thank my guide **[Guide
Name]** for valuable suggestions and encouragement throughout the work. I also thank the
faculty members, my friends and my family for their support. I acknowledge the open-source
communities behind Python, Streamlit, SQLite, Pydantic, ReportLab and Pytest, and Google
for providing access to the Gemini API.

---

## 5. Abstract

Preparing for job interviews is difficult for students because most question lists are
static, generic and give no feedback. This project presents a web application that uses the
Google Gemini large language model to generate interview questions and suggested answers
according to a candidate's job role, interview type, difficulty, experience and skills. It
also offers a text-based mock interview in which each answer receives constructive feedback,
strengths, weaknesses, suggestions and a clearly labelled estimated score. The application
is written in Python with a Streamlit interface, stores history in SQLite and exports
question sets to PDF using ReportLab. Prompt engineering techniques including zero-shot,
few-shot, role-based, context-aware, constraint-based and structured-output prompting are
applied. Model replies are validated with Pydantic, temporary API errors are retried with
exponential backoff, and no content is fabricated when the service fails. Responsible AI
measures cover privacy, safety, fairness and user-controlled deletion. The application is
intended for practice and learning, not for hiring decisions.

**Keywords:** Generative AI, Large Language Model, Gemini, Prompt Engineering, Streamlit,
Mock Interview.

---

## 6. Table of Contents

1–6 Front matter · 7 Introduction · 8 Problem Statement · 9 Objectives · 10 Target Users ·
11 Existing System · 12 Proposed System · 13 Feasibility Study · 14 Requirements ·
15 System Architecture · 16 Data Flow Diagram · 17 Flowchart · 18 Database Design ·
19 Technology Stack · 20 Gemini LLM Integration · 21 Prompt Engineering ·
22 Implementation · 23 Testing · 24 Results and Screenshots · 25 Output Evaluation ·
26 Responsible AI and Privacy · 27 Limitations · 28 Future Scope · 29 Conclusion ·
30 References

*(Add page numbers after formatting.)*

---

## 7. Introduction

An interview is the final stage of most recruitment processes. Candidates are assessed on
technical knowledge, problem solving, communication and attitude. Freshers in particular
often do not know which questions to expect or how to structure an answer.

Artificial Intelligence (AI) is the field of building systems that perform tasks that
normally need human intelligence. **Generative AI** is a branch of AI that creates new
content, such as text or code, from patterns learned during training. A **Large Language
Model (LLM)** is a generative model trained on large amounts of text to predict the next
token in a sequence. Modern LLMs are built on the transformer architecture, whose attention
mechanism lets the model weigh how strongly each part of the input relates to the others.

Google Gemini is a family of LLMs available to developers through an API. Because it
follows natural-language instructions and can return structured JSON, it can be used to
build an application that writes interview questions for a particular candidate and reviews
typed answers.

This project combines that capability with ordinary software engineering: input validation,
a database, error handling, testing and a user interface. The model supplies language
ability, while the application controls what is asked, checks what comes back and protects
the user's data.

### 7.1 Scope
The system covers question generation, suggested answers, a text mock interview, feedback,
local history and PDF export for a single user on a local computer. Voice, image and video
processing, user accounts and cloud hosting are outside the scope.

### 7.2 Organisation of the report
Chapters 8–13 describe the problem and its analysis, chapters 14–21 the design and AI
techniques, chapters 22–25 implementation and evaluation, and chapters 26–30 responsible
use, limitations and conclusions.

---

## 8. Problem Statement

Students preparing for interviews rely on books, websites and lists shared by friends.
These sources have the following problems:

1. The same questions are given to everyone, whatever their role or skills.
2. Difficulty is not matched to experience.
3. Lists become outdated and repeat each other.
4. There is no response to the candidate's own answer.
5. Arranging a mock interview with an experienced person takes time and may cost money.
6. Practice history is not organised for revision.

**Problem definition:** To design and develop an application that generates relevant,
personalised interview questions with suggested answers using an LLM, lets the user practise
answering them, gives constructive feedback, and keeps the results for revision, while
protecting privacy and clearly communicating the limits of AI output.

---

## 9. Objectives

**Primary objective:** build a working Generative AI application for interview preparation.

**Specific objectives:**
1. Generate role, type, difficulty, experience and skill-specific questions.
2. Provide a suggested answer for every question.
3. Run a one-question-at-a-time text mock interview.
4. Give feedback with strengths, weaknesses, suggestions and an estimated score.
5. Apply and demonstrate six prompt engineering techniques.
6. Validate inputs and AI outputs.
7. Handle API failures clearly without inventing content.
8. Store history in SQLite and allow the user to delete it.
9. Export question sets to PDF.
10. Verify behaviour with automated tests.
11. Follow responsible AI and privacy practices.

---

## 10. Target Users

| User | Need | How the system helps |
|---|---|---|
| Final-year students | Placement preparation | Role-wise questions and answers |
| Fresh graduates | Confidence in first interviews | Beginner level and mock interview |
| Job seekers with 1–5 years | Deeper, practical questions | Experience and difficulty options |
| Career changers | Learn a new role | Custom role and skills |
| Trainers and faculty | Practice material | PDF export |

**Sample use case.** A final-year student targeting a Python Developer post selects
Technical, Beginner, Fresher and the skills "Python, SQL". The student reads the suggested
answers, then takes a five-question mock interview, reviews the weak areas and downloads
the question set for revision.

---

## 11. Existing System

| Method | Advantages | Disadvantages |
|---|---|---|
| Interview books | Organised, reviewed | Static, quickly dated |
| Question websites | Free, large collections | Generic, uneven quality, no feedback |
| Video courses | Explanations | Passive learning |
| Human mock interviews | Real, rich feedback | Time, cost, availability |
| General chatbots | Flexible | User must write good prompts; no structured history or workflow |

The common gap is an easy, structured tool that personalises questions, takes the user's
answer, responds to it and keeps a record.

---

## 12. Proposed System

The proposed system is a Streamlit web application running on localhost. The user selects
options from menus, so no prompt-writing skill is needed. The application builds the prompt,
calls Gemini, validates the reply and shows it in expandable cards.

### 12.1 Modules
1. **Dashboard** – totals, recent activity and navigation.
2. **Question Generator** – options, generation, regeneration, saving and PDF.
3. **Mock Interview** – question, answer, feedback, summary.
4. **Interview History** – view and delete saved sessions.
5. **PDF Export** – download any saved session.
6. **About** – project explanation and prompt demonstration.

### 12.2 Functional requirements
| ID | Requirement |
|---|---|
| FR1 | Select role (or enter custom), type, difficulty, experience, skills and count |
| FR2 | Generate 5, 10, 15 or 20 questions with answers, topic and difficulty |
| FR3 | Regenerate without repeating recent questions |
| FR4 | Conduct a mock interview with submit, skip and end actions |
| FR5 | Evaluate answers and show a final summary |
| FR6 | Save, view and delete sessions |
| FR7 | Export PDF |

### 12.3 Non-functional requirements
Usability (menus and clear messages), reliability (retry and validation), security (key in
`.env`, parameterised SQL), privacy (save on request), maintainability (separate modules),
and portability (Python on Windows).

### 12.4 Advantages
Personalised content, immediate feedback, repeatable practice, local data control and low
cost on the Gemini free tier within its limits.

---

## 13. Feasibility Study

**Technical feasibility.** All components are available Python libraries. Gemini is reached
over HTTPS through the official `google-genai` SDK, so no model training or GPU is needed.

**Economic feasibility.** Python, Streamlit, SQLite, ReportLab, Pydantic and Pytest are free
to use. The Gemini API offers a free tier with rate limits for some models; limits and
prices can change and should be checked in Google AI Studio. No server purchase is needed.

**Operational feasibility.** The interface uses menus and buttons. A student can learn it in
a few minutes.

**Schedule feasibility.**

| Phase | Work | Duration |
|---|---|---|
| 1 | Study and requirements | [week 1] |
| 2 | Design | [week 2] |
| 3 | Implementation | [weeks 3–5] |
| 4 | Testing | [week 6] |
| 5 | Documentation and demonstration | [week 7] |

**Legal and ethical feasibility.** The system collects no identity data. Use of the API must
follow Google's terms, including age and data-use conditions.

---

## 14. Hardware and Software Requirements

### Hardware (suggested)
| Component | Requirement |
|---|---|
| Processor | Dual-core 2 GHz or better |
| RAM | 4 GB minimum, 8 GB recommended |
| Storage | 1 GB free |
| Network | Internet connection |

### Software
| Software | Purpose |
|---|---|
| Windows 10/11 | Operating system |
| Python 3.10+ | Language |
| VS Code | Editor |
| Modern web browser | Interface |
| Packages in `requirements.txt` | Libraries |
| Gemini API key | Access to the model |

---

## 15. System Architecture

The system follows a layered design.

```
+-----------------------------------------------------------+
| Presentation : Streamlit pages, custom CSS                |
+-----------------------------------------------------------+
| Logic        : validators, question_generator,            |
|                mock_interview, pdf_generator              |
+-----------------------------------------------------------+
| AI           : prompt_engineering -> gemini_client        |---> Gemini API
+-----------------------------------------------------------+
| Data         : database.py  ->  SQLite file               |
+-----------------------------------------------------------+
```

**Why layers?** Each file has one job. The logic layer does not import Streamlit (apart from
the small `ui.py` helper), so it can be tested without a browser. The Gemini client can be
replaced with a fake object during testing.

**Request sequence**
1. The page collects the user's choices.
2. Pydantic validates them.
3. A prompt is built with user text placed inside a data block.
4. The client sends it with a system instruction and a JSON schema.
5. The reply is validated.
6. Duplicates and unsuitable questions are removed.
7. Results are stored in Streamlit session state and displayed.

**Session state.** Streamlit re-runs the script after every interaction. Generated questions
and the interview object are therefore kept in `st.session_state`, so they survive re-runs
and page changes. They are lost if the browser tab is reloaded unless saved.

---

## 16. Data Flow Diagram

### Level 0 (context)
```
            choices, answers                     prompt
 [Candidate] ----------------> (Interview System) -------> [Gemini API]
 [Candidate] <---------------- (                ) <------- [Gemini API]
          questions, feedback, PDF                  JSON
```

### Level 1
```
[Candidate] -> (1 Validate Input) -> (2 Generate Questions) <-> [Gemini]
                                          |
                                          v
                                   (3 Mock Interview) <-> [Gemini]
                                          |
                                          v
                        (4 Save History) <-> [D1: interviews.db]
                                          |
                                          v
                                    (5 Export PDF) -> [Candidate]
```

---

## 17. Flowchart

### Question generation
```
Start
  |
Select options
  |
Valid? --No--> Show error --> (back to options)
  |Yes
Build prompt -> Call Gemini
  |
Temporary error and retries left? --Yes--> Wait, call again
  |
Failed? --Yes--> Show clear message
  |No
JSON valid? --No--> Ask once more; if still invalid show message
  |Yes
Filter duplicates and unfair questions; top up once if short
  |
Display cards -> Save / PDF / Regenerate
  |
End
```

### Mock interview
```
Setup -> Generate questions -> Show question i
  -> Submit (evaluate) or Skip -> Show feedback
  -> More questions? Yes: i = i + 1, repeat
                     No : Summary -> Save (optional) -> End
```

---

## 18. Database Design

SQLite is a file-based relational database included with Python. No server is required. The
tables are created automatically on first run.

**sessions**
| Column | Type | Description |
|---|---|---|
| id | INTEGER PK | Session ID |
| created_at | TEXT | Date and time |
| session_type | TEXT | generator or mock |
| job_role | TEXT | Role |
| difficulty | TEXT | Level |
| interview_type | TEXT | Category |
| experience | TEXT | Experience |
| skills | TEXT | Skills |
| model | TEXT | Gemini model used |

**questions**
| Column | Type | Description |
|---|---|---|
| id | INTEGER PK | Question ID |
| session_id | INTEGER FK | Parent session |
| position | INTEGER | Order |
| question, suggested_answer | TEXT | Content |
| difficulty, topic, category | TEXT | Labels |

**responses**
| Column | Type | Description |
|---|---|---|
| id | INTEGER PK | Response ID |
| question_id | INTEGER FK, unique | Question answered |
| answer | TEXT | User's answer |
| skipped | INTEGER | 0 or 1 |

**feedback**
| Column | Type | Description |
|---|---|---|
| id | INTEGER PK | Feedback ID |
| response_id | INTEGER FK, unique | Response evaluated |
| feedback | TEXT | Comment |
| strengths, weaknesses, suggestions | TEXT | JSON lists |
| estimated_score | INTEGER | 0 to 10 |

**Relationships:** one session has many questions; a question has at most one response; a
response has at most one feedback record. Foreign keys use `ON DELETE CASCADE`.

**Normalisation:** session details are stored once, and answers and feedback are separated
from questions. The three feedback lists are kept as JSON text for simplicity, a deliberate
departure from first normal form because they are only ever read together.

**Security:** every query uses `?` parameters, which keeps user text separate from SQL.

---

## 19. Technology Stack

| Technology | Role | Reason for choice |
|---|---|---|
| Python | All logic | Readable, strong AI libraries |
| Streamlit | Web interface | Builds a UI without JavaScript |
| CSS | Styling | Theme and responsive layout |
| Google Gemini | Text generation | Instruction following and JSON output |
| google-genai | Official SDK | Current supported client |
| SQLite | Storage | No installation or server |
| Pydantic | Validation | Declares and checks data shapes |
| ReportLab | PDF | Layout with automatic page breaks |
| python-dotenv | Configuration | Keeps secrets out of code |
| Pytest | Testing | Simple, supports parameterised tests |

---

## 20. Gemini LLM Integration

### 20.1 Configuration
The API key, model, timeout and retry count are read from `.env`. The model is configurable
because providers release and retire models regularly. The default is
`gemini-3.5-flash-lite`.

### 20.2 The API call
```python
client = genai.Client(api_key=key,
                      http_options=types.HttpOptions(timeout=90_000))  # milliseconds
response = client.models.generate_content(
    model=model,
    contents=prompt,
    config=types.GenerateContentConfig(
        system_instruction=system_instruction,
        response_mime_type="application/json",
        response_json_schema=QuestionSet.model_json_schema(),
    ),
)
result = QuestionSet.model_validate_json(response.text)
```

### 20.3 Error handling
| Situation | Behaviour |
|---|---|
| Missing key | Message with setup steps |
| Invalid key or permission denied | Message, no retry |
| Unknown model (404) | Asks user to change `GEMINI_MODEL` |
| Rate limit (429) | Retry, then quota message |
| Server errors and timeouts | Retry after 1 s and 2 s, then message |
| Invalid JSON | One more attempt, then message |

**Exponential backoff** doubles the waiting time after each failure, giving a busy service
time to recover. The number of retries is limited so the user is not kept waiting forever.

### 20.4 No fabricated content
There is no built-in question bank. If Gemini fails, the application shows an error and
keeps any earlier results unchanged.

---

## 21. Prompt Engineering

Prompt engineering is the design of instructions that lead a model to useful and consistent
output.

| Technique | Meaning | Use in this project |
|---|---|---|
| Zero-shot | No examples | Selectable option in the generator |
| Few-shot | Examples included | Two sample questions showing quality and shape |
| Role-based | Assign a persona | "Experienced, fair interviewer" and "supportive coach" |
| Context-aware | Supply the situation | Role, skills, experience, earlier questions |
| Constraint-based | State limits | Count, level, type, fairness, answer length |
| Structured output | Fix the format | JSON instruction plus API schema |

### 21.1 Separate templates
Generation and feedback have different system instructions, rules and output schemas, so
changing one does not disturb the other.

### 21.2 Example constraint
"Never ask about age, gender, marital status, family plans, religion, caste, race,
nationality, disability, health or political views."

### 21.3 Protection against prompt injection
Prompt injection is text that tries to make the model ignore its instructions. Defences:
1. Instructions go in the system instruction, separate from user content.
2. User text is JSON-encoded inside `<user_data>` tags, with `<` and `>` escaped.
3. The system instruction says that content in those tags is data only.
4. Short fields are checked for common attack phrases.
5. The reply must match a fixed schema, and scores are limited to 0–10.

These measures reduce the risk but cannot remove it completely.

### 21.4 Zero-shot versus few-shot comparison
Generate the same settings with both options and record your observations.

| Criterion | Zero-shot | Few-shot |
|---|---|---|
| Relevance (1–5) | [ ] | [ ] |
| Answer style consistency (1–5) | [ ] | [ ] |
| Variety (1–5) | [ ] | [ ] |
| Observation | [ ] | [ ] |

---

## 22. Implementation

### 22.1 Project organisation
`app.py` defines navigation; `pages/` holds one file per screen; `modules/` holds logic;
`tests/` holds tests.

### 22.2 Input validation
```python
class GenerationRequest(BaseModel):
    job_role: str
    interview_type: Literal["Technical", "HR", "Behavioral", "Mixed"]
    difficulty: Literal["Beginner", "Intermediate", "Advanced"]
    count: int = Field(ge=1, le=20)
```
(Shortened.) Role must contain letters and be 2–60 characters; skills up to 300; answers
3–3000.

### 22.3 Uniqueness
Each question is normalised (lower case, punctuation removed) and compared word by word with
accepted and recent questions using `difflib.SequenceMatcher`. A similarity of 0.9 or more
counts as a duplicate. If some are rejected, one top-up request asks only for the missing
number. This detects near-identical wording, not two differently worded questions with the
same meaning.

### 22.4 Mock interview state machine
The states are `answering`, `feedback` and `summary`. An action not allowed in the current
state raises an error. If evaluation fails, the state does not change, so the user can
submit again without losing the question.

### 22.5 Database transactions
Each save runs inside one transaction: either the whole session is stored or nothing is.

### 22.6 PDF generation
ReportLab "flowables" (paragraphs and tables) are placed in order and page breaks are
automatic. Text is escaped so that code such as `List<T>` is printed correctly. A footer
shows page numbers.

### 22.7 User interface
A purple, blue and white theme, sidebar navigation, statistic cards, expandable question
cards, spinners during API calls, a progress bar in the mock interview, and a media query
for narrow screens.

---

## 23. Testing

### 23.1 Strategy
- **Unit testing** of validation, prompts, filtering and state changes.
- **Integration testing** of database and PDF output using temporary files.
- **Mocking** of Gemini so tests are free, fast and repeatable.
- **Manual testing** with the live API.

### 23.2 Automated results recorded at build time
66 tests passed and none failed on Linux with Python 3.13.18. These used a fake Gemini
client and therefore test the application's behaviour, not the quality of Gemini's answers.

**My run on Windows:** [paste the `pytest -v` summary and date]

### 23.3 Test cases
Copy the expected-results table from `docs/testing.md`.

### 23.4 Live test cases
Copy the table in section 3 of `docs/testing.md` after filling in the Actual column.

---

## 24. Results and Screenshots

Take these from your own running application with a real API key.

| Figure | Screen |
|---|---|
| 24.1 | [Screenshot: Dashboard] |
| 24.2 | [Screenshot: Generator options] |
| 24.3 | [Screenshot: Generated questions with one card open] |
| 24.4 | [Screenshot: Mock interview question] |
| 24.5 | [Screenshot: Feedback and estimated score] |
| 24.6 | [Screenshot: Final summary] |
| 24.7 | [Screenshot: Interview history] |
| 24.8 | [Screenshot: Exported PDF] |
| 24.9 | [Screenshot: Error message for a wrong API key] |
| 24.10 | [Screenshot: pytest result on Windows] |

Under each, write two or three sentences on what it shows.

---

## 25. Output Evaluation

AI output has no single correct answer, so it is judged by human review against criteria.

| Criterion | Question asked | Score 1–5 |
|---|---|---|
| Relevance | Does it match role and skills? | [ ] |
| Accuracy | Is the suggested answer correct when checked? | [ ] |
| Difficulty fit | Does it match the level? | [ ] |
| Clarity | Is it easy to understand? | [ ] |
| Uniqueness | Any repeated ideas? | [ ] |
| Fairness | Any inappropriate or biased content? | [ ] |
| Feedback usefulness | Is the advice specific and actionable? | [ ] |

**Method:** generate at least three sets for different roles; check technical answers against
official documentation; ask two or three reviewers to score them; report the average.

**Score consistency:** submit the same answer three times and record the scores:
[ ], [ ], [ ]. Any variation shows why the score is only an estimate.

**Observations:** [write your findings]

---

## 26. Responsible AI and Privacy

| Principle | Measure |
|---|---|
| Transparency | Disclaimer and "AI-estimated score" label |
| Privacy | No login or personal profile; save only on request |
| User control | Delete one session or all history |
| Data minimisation | Only interview settings, content and typed answers |
| Security | Key in `.env`, ignored by Git; parameterised SQL |
| Fairness | Prompt rules and keyword filter against discriminatory questions |
| Safety | Input limits and injection defences |
| Human oversight | User verifies answers; not for hiring |

**Data sent to Google.** Role, skills, questions and typed answers are sent to the Gemini
API. Under Google's terms, content sent through the unpaid tier may be used to improve
Google's products and may be reviewed by people. Users must therefore not enter personal or
confidential information.

**Local storage.** The SQLite file is not encrypted. Anyone with access to the computer can
read it.

**Bias.** LLMs can reflect biases in training data, for example in assumptions about what a
"good" answer sounds like, which may disadvantage people with different language styles. The
feedback prompt asks the model to ignore grammar slips and background, but this cannot be
guaranteed.

---

## 27. Limitations

1. Answers can be wrong, outdated or overconfident (hallucination).
2. Scores are subjective estimates and vary between runs.
3. Internet and an API key are required; quotas apply.
4. Duplicate detection is based on wording, not meaning.
5. The keyword fairness filter is limited and works mainly for English.
6. PDF output supports Western characters only.
7. Single local user; no accounts or encryption.
8. Text only; communication style, voice and body language are not assessed.
9. Unsaved work is lost on page reload.
10. Model behaviour may change when Google updates or retires models.

---

## 28. Future Scope

- Semantic duplicate detection using embeddings.
- Questions based on an uploaded resume or job description, with consent.
- Progress charts by topic.
- Support for Indian languages, including suitable PDF fonts.
- Coding questions with a safe code runner.
- User accounts and encrypted cloud deployment.
- Verified answers using retrieval from trusted documentation.

---

## 29. Conclusion

The project shows how a large language model can be turned into a focused application for
interview preparation. Menus and prompt templates hide the complexity of prompting, schema
validation makes replies usable by a program, and error handling keeps failures honest. The
mock interview adds practice and feedback that static question lists do not provide. The
work also showed that an LLM application needs safeguards: its output must be validated, its
limits stated and the user's data protected. The system is useful as a learning aid, while
its content should be verified and its scores should not be treated as judgements of a
person's ability.

[Add two or three sentences about what you personally learned.]

---

## 30. References

1. Google, "Gemini API documentation," https://ai.google.dev/gemini-api/docs
2. Google, "Google Gen AI Python SDK," https://googleapis.github.io/python-genai/
3. Google, "Gemini API Additional Terms of Service," https://ai.google.dev/gemini-api/terms
4. Streamlit documentation, https://docs.streamlit.io
5. Python documentation, "sqlite3," https://docs.python.org/3/library/sqlite3.html
6. Pydantic documentation, https://docs.pydantic.dev
7. ReportLab documentation, https://docs.reportlab.com
8. Pytest documentation, https://docs.pytest.org
9. A. Vaswani et al., "Attention Is All You Need," 2017, https://arxiv.org/abs/1706.03762
10. T. Brown et al., "Language Models are Few-Shot Learners," 2020, https://arxiv.org/abs/2005.14165
11. OWASP, "Top 10 for Large Language Model Applications," https://owasp.org/www-project-top-10-for-large-language-model-applications/

[Open each link yourself and add the date accessed.]
