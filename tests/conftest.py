"""Shared fakes. No test calls the real Gemini API or needs an API key."""
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from config import Settings  # noqa: E402
from modules.gemini_client import GeminiClient  # noqa: E402
from modules.validators import build_request  # noqa: E402


class FakeModels:
    """Returns (or raises) the queued outcomes one by one and records each call."""

    def __init__(self, outcomes):
        self.outcomes = list(outcomes)
        self.calls = []

    def generate_content(self, **kwargs):
        self.calls.append(kwargs)
        outcome = self.outcomes.pop(0)
        if isinstance(outcome, Exception):
            raise outcome
        text = outcome if isinstance(outcome, str) else json.dumps(outcome)
        return SimpleNamespace(text=text)


def make_client(*outcomes, max_retries=2):
    models = FakeModels(outcomes)
    sleeps = []
    settings = Settings("test-key", "test-model", 30, max_retries, Path("unused.db"))
    client = GeminiClient(settings, client=SimpleNamespace(models=models), sleep=sleeps.append)
    return client, models, sleeps


TOPICS = ["lists", "decorators", "generators", "exceptions", "inheritance", "indexing",
          "closures", "modules", "recursion", "testing", "iterators", "threads"]


def question(topic, difficulty="Beginner", category="Technical"):
    return {"question": f"Can you explain how {topic} work in your projects?",
            "suggested_answer": f"A model answer describing {topic} with one example.",
            "difficulty": difficulty, "topic": topic, "category": category}


def question_set(count=5, difficulty="Beginner", category="Technical", start=0):
    return {"questions": [question(t, difficulty, category)
                          for t in TOPICS[start:start + count]]}


FEEDBACK = {"feedback": "Good start, add an example.", "strengths": ["Clear"],
            "weaknesses": ["No example"], "suggestions": ["Give an example"],
            "estimated_score": 7}


def request_for(**changes):
    fields = dict(job_role="Python Developer", interview_type="Technical",
                  difficulty="Beginner", experience="Fresher", skills="Python", count=5)
    fields.update(changes)
    return build_request(**fields)


@pytest.fixture
def db(tmp_path):
    from modules.database import Database
    return Database(tmp_path / "test.db")
