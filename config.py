"""Central configuration. Values are read from the .env file or the environment."""
import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
ENV_FILE = BASE_DIR / ".env"

DEFAULT_MODEL = "gemini-3.5-flash-lite"

JOB_ROLES = ["Python Developer", "Data Analyst", "Web Developer", "Java Developer",
             "Software Engineer", "Data Scientist", "Custom role"]
INTERVIEW_TYPES = ["Technical", "HR", "Behavioral", "Mixed"]
DIFFICULTIES = ["Beginner", "Intermediate", "Advanced"]
EXPERIENCE_LEVELS = ["Fresher", "1–3 years", "3–5 years"]
QUESTION_COUNTS = [5, 10, 15, 20]
MOCK_COUNTS = [3, 5, 10]
PROMPT_STRATEGIES = ["Few-shot", "Zero-shot"]

MAX_ROLE_CHARS = 60
MAX_SKILLS_CHARS = 300
MAX_ANSWER_CHARS = 3000

DISCLAIMER = ("AI-generated content may be incomplete or wrong. Verify answers with "
              "trusted sources. Scores are practice estimates, not hiring assessments.")


@dataclass(frozen=True)
class Settings:
    api_key: str
    model: str
    timeout_seconds: int
    max_retries: int
    db_path: Path


def _int_env(name: str, default: int, low: int, high: int) -> int:
    """Read a whole number from the environment, falling back to a safe default."""
    try:
        value = int(os.getenv(name, default))
    except ValueError:
        return default
    return max(low, min(high, value))


def get_settings() -> Settings:
    """Load settings afresh so edits to .env apply on the next click."""
    load_dotenv(ENV_FILE, override=True, encoding="utf-8-sig")
    db_path = Path(os.getenv("DATABASE_PATH", "data/interviews.db"))
    if not db_path.is_absolute():
        db_path = BASE_DIR / db_path
    key = os.getenv("GEMINI_API_KEY", "").strip()
    if key == "your_api_key_here":
        key = ""
    return Settings(
        api_key=key,
        model=os.getenv("GEMINI_MODEL", "").strip() or DEFAULT_MODEL,
        timeout_seconds=_int_env("GEMINI_TIMEOUT_SECONDS", 90, 10, 600),
        max_retries=_int_env("GEMINI_MAX_RETRIES", 2, 0, 4),
        db_path=db_path,
    )
