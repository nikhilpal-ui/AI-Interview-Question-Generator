# 20 Viva Questions and Answers

**1. What is Generative AI?**
AI that creates new content, such as text, from patterns learned in training.

**2. What is an LLM?**
A model trained on large amounts of text that predicts the next token, which lets it write and follow instructions.

**3. What is a token?**
A small unit of text, such as a word or part of a word, that the model processes.

**4. Why did you use Gemini?**
It has an official Python SDK, can return JSON that follows a schema, and offers a free tier for some models.

**5. Did you train the model?**
No. I use a pre-trained model through an API and control it with prompts.

**6. What is prompt engineering?**
Designing instructions so the model gives useful, consistent results.

**7. Zero-shot versus few-shot?**
Zero-shot gives no examples; few-shot includes examples of the wanted output.

**8. What is role-based prompting?**
Telling the model who to be, here a fair interviewer or a supportive coach.

**9. What is prompt injection and how do you handle it?**
User text that tries to override instructions. I separate system instructions, send input as escaped data, screen short fields and validate the output. The risk is reduced, not removed.

**10. Why Pydantic?**
It checks that input and AI replies have the right fields, types and ranges.

**11. What if Gemini returns bad JSON?**
The app asks once more and then shows an error. It never invents questions.

**12. What is exponential backoff?**
Waiting longer after each retry (1 s, 2 s) for temporary errors.

**13. How is the API key protected?**
It is kept in `.env`, which `.gitignore` excludes; it is never written in code.

**14. What is Streamlit session state?**
Storage that keeps values between script re-runs, such as the current interview question.

**15. Which tables are in your database?**
sessions, questions, responses and feedback, linked by foreign keys.

**16. How do you prevent SQL injection?**
With parameterised queries using `?` placeholders.

**17. How do you avoid duplicate questions?**
I compare normalised wording with a similarity ratio and request replacements. It does not compare meaning.

**18. Why mock the API in tests?**
Tests become fast, free and repeatable, and errors such as timeouts can be simulated.

**19. Is the score accurate?**
It is an AI estimate that can vary between runs. It is for practice, not for hiring.

**20. What are the main limitations and future improvements?**
Possible wrong answers, internet and quota dependence, and Latin-only PDF. Future work: resume-based questions, semantic duplicate detection and more languages.

## Tip
Open `modules/gemini_client.py`, `prompt_engineering.py` and `mock_interview.py` and explain
each function in your own words. Examiners often ask you to point to the code.
