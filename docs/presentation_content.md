# Presentation Outline (12 slides)

**1. Title** – AI-Based Interview Question Generator using Google Gemini · [Name, Register No., Guide, College]

**2. Introduction** – Interview preparation matters · Generative AI creates new text · Our app: questions, mock interview, feedback

**3. Problem statement** – Static, generic question lists · No feedback on your answer · Human mock interviews need time and money

**4. Objectives and target users** – Personalised questions · Practice with feedback · History and PDF · Students, freshers, job seekers, trainers

**5. Technology stack** – Python, Streamlit, Gemini (google-genai), SQLite, Pydantic, ReportLab, Pytest

**6. System architecture** – Diagram: UI → validation → prompt → Gemini → validation → screen/database/PDF

**7. Prompt engineering** – Zero-shot, few-shot, role, context, constraint, structured output · Show one real prompt

**8. Gemini integration** – Key in .env · JSON schema · Timeout, retry with backoff · Clear errors, no fake content

**9. Database and features** – Four tables · Cascade delete · Dashboard, history, PDF

**10. Testing and evaluation** – 66 automated tests passed at build time (fake Gemini) · [Your Windows and live results] · [Your review scores]

**11. Responsible AI and limitations** – Disclaimer, privacy, fairness, injection defence · Can be wrong; scores are estimates

**12. Conclusion, future scope and demo** – Resume-based questions, more languages · Live demo · Thank you

## Demonstration script (about 5 minutes)
1. Dashboard (30 s).
2. Generate 5 Python Developer questions; open one card (90 s).
3. Save and download the PDF (30 s).
4. Mock interview: answer one question well, one badly; compare feedback (120 s).
5. History and delete (30 s).

Before the viva: test your internet and key, and keep a saved session and PDF as a backup
in case the API is busy or the quota is used up. Say clearly that it is a saved result.
