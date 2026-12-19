# AI-Based Interview Question Generator (Google Gemini)

BCA Generative AI mini project: a Streamlit app that generates interview questions and
suggested answers, runs a text mock interview with AI feedback, saves history in SQLite
and exports PDFs.

## Requirements
- Windows 10/11, Python 3.10 or newer, VS Code
- Internet connection and a Gemini API key from https://aistudio.google.com/apikey
  (Google's API terms require you to be 18 or older)

## Setup (Windows CMD)

1. Unzip the project, then open CMD **inside the project folder**:
   ```cmd
   cd C:\path\to\AI-Interview-Question-Generator
   ```
2. Check Python (if it fails, install from python.org and tick "Add Python to PATH"):
   ```cmd
   python --version
   ```
3. Create and activate a virtual environment:
   ```cmd
   python -m venv .venv
   .venv\Scripts\activate
   ```
4. Install packages:
   ```cmd
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```
5. Create your `.env` file and paste your key after `GEMINI_API_KEY=`:
   ```cmd
   copy .env.example .env
   notepad .env
   ```
6. Run the app:
   ```cmd
   streamlit run app.py
   ```
   It opens at http://localhost:8501. Stop it with `Ctrl+C`.

Next time, only steps 1, `.venv\Scripts\activate` and 6 are needed.

In VS Code: **File > Open Folder**, then **Ctrl+Shift+P > Python: Select Interpreter** and
choose `.venv`.

## Run the tests
```cmd
pytest -v
```
Tests use a fake Gemini client, so they need no key and use no quota.

## Settings (`.env`)
| Variable | Default | Meaning |
|---|---|---|
| GEMINI_API_KEY | (none) | Your secret key |
| GEMINI_MODEL | gemini-3.5-flash-lite | Model ID; try gemini-3.8-flash |
| GEMINI_TIMEOUT_SECONDS | 90 | Wait time per request |
| GEMINI_MAX_RETRIES | 2 | Retries for temporary errors |
| DATABASE_PATH | data/interviews.db | SQLite file |

Model names and free limits change. Check Google AI Studio if a model is unavailable.

## Troubleshooting
| Problem | Fix |
|---|---|
| `'streamlit' is not recognized` | Activate `.venv`, or run `python -m streamlit run app.py` |
| "No Gemini API key found" | Make sure the file is `.env`, not `.env.txt` (`dir /a`) |
| Key rejected | Copy the key again, without quotes or spaces |
| Quota or rate limit | Wait a minute; generate fewer questions |
| Model not available | Change `GEMINI_MODEL` |
| Port in use | `streamlit run app.py --server.port 8502` |

## File manifest
```
app.py                    entry point and navigation
config.py                 settings and option lists
requirements.txt  .env.example  .gitignore  .streamlit/config.toml
modules/
  gemini_client.py        SDK calls, timeout, retry, error messages
  prompt_engineering.py   prompt templates
  question_generator.py   generation, duplicate and fairness checks
  mock_interview.py       interview state machine
  database.py             SQLite
  pdf_generator.py        ReportLab PDF
  validators.py           input checks and Pydantic schemas
  ui.py                   shared Streamlit components
pages/   dashboard, generate_questions, mock_interview, interview_history, pdf_export, about
assets/style.css
tests/   conftest, test_prompts, test_validation, test_database, test_pdf
docs/    architecture, testing, report_content, presentation_content, viva_questions
```

## Privacy
Nothing is saved unless you press Save. Text you submit is sent to Google's Gemini API, so
do not enter personal or confidential information. Never share your `.env` file.
