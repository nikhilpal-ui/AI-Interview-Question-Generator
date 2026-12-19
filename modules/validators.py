"""Input validation and the Pydantic schemas for Gemini's JSON replies."""
import re
from typing import Literal

from pydantic import BaseModel, Field, ValidationError, field_validator

import config

# A simple first line of defence. The main protection is in prompt_engineering.py,
# where user text is sent as data, separate from the system instruction.
INJECTION_PATTERNS = [
    r"\b(ignore|disregard|forget|override)\b.{0,30}\b(previous|above|prior|earlier|all|your|system)\b.{0,20}\b(instructions?|prompts?|rules?)\b",
    r"\b(reveal|show|print|repeat)\b.{0,30}\b(system prompt|system instructions?|api key)\b",
    r"\byou are now\b",
    r"\bjailbreak\b",
]

# Phrases that must never appear in a generated interview question.
DISCRIMINATORY_PATTERNS = [
    r"\bhow old are you\b", r"\bwhat is your age\b", r"\bdate of birth\b",
    r"\bare you (married|single|pregnant)\b", r"\bmarital status\b",
    r"\b(your|which) (religion|caste)\b",
    r"\b(plan|planning)\b.{0,20}\b(children|a baby|pregnan\w+|marry|married)\b",
    r"\bdo you have (any )?(children|kids)\b",
    r"\bdo you have (a |any )?disabilit",
    r"\bpolitical (party|views)\b",
]


class InputError(ValueError):
    """Raised when something the user typed is not acceptable."""


def clean_text(text: str) -> str:
    """Remove control characters and surrounding spaces (newlines and tabs stay)."""
    return re.sub(r"[\x00-\x08\x0b-\x1f\x7f]", "", text or "").strip()


def looks_like_injection(text: str) -> bool:
    lowered = " ".join(text.lower().split())
    return any(re.search(p, lowered) for p in INJECTION_PATTERNS)


def is_discriminatory(question: str) -> bool:
    lowered = question.lower()
    return any(re.search(p, lowered) for p in DISCRIMINATORY_PATTERNS)


def validate_role(role: str) -> str:
    role = " ".join(clean_text(role).split())
    if not role:
        raise InputError("Please enter a job role.")
    if not 2 <= len(role) <= config.MAX_ROLE_CHARS:
        raise InputError(f"Job role must be 2 to {config.MAX_ROLE_CHARS} characters.")
    if not re.search(r"[^\W\d_]", role):
        raise InputError("Job role must contain letters.")
    if looks_like_injection(role):
        raise InputError("Job role looks like an instruction to the AI. Enter only a job title.")
    return role


def validate_skills(skills: str) -> str:
    skills = " ".join(clean_text(skills).split())
    if len(skills) > config.MAX_SKILLS_CHARS:
        raise InputError(f"Skills must be at most {config.MAX_SKILLS_CHARS} characters.")
    if looks_like_injection(skills):
        raise InputError("Skills field looks like an instruction to the AI. List only skills.")
    return skills


def validate_answer(answer: str) -> str:
    # Answers are not checked for injection phrases, because a genuine technical
    # answer may discuss them. They are still sent to Gemini strictly as data.
    answer = clean_text(answer)
    if len(answer) < 3:
        raise InputError("Please type an answer before submitting (or use Skip).")
    if len(answer) > config.MAX_ANSWER_CHARS:
        raise InputError(f"Answer must be at most {config.MAX_ANSWER_CHARS} characters.")
    return answer


class GenerationRequest(BaseModel):
    """Everything the user chooses before questions are generated."""
    job_role: str
    interview_type: Literal["Technical", "HR", "Behavioral", "Mixed"]
    difficulty: Literal["Beginner", "Intermediate", "Advanced"]
    experience: Literal["Fresher", "1–3 years", "3–5 years"]
    skills: str = ""
    count: int = Field(ge=1, le=20)
    strategy: Literal["Zero-shot", "Few-shot"] = "Few-shot"

    @field_validator("job_role")
    @classmethod
    def _role(cls, value):
        return validate_role(value)

    @field_validator("skills")
    @classmethod
    def _skills(cls, value):
        return validate_skills(value)


def build_request(**fields) -> GenerationRequest:
    """Create a GenerationRequest, turning Pydantic errors into one friendly message."""
    try:
        return GenerationRequest(**fields)
    except ValidationError as exc:
        message = exc.errors()[0]["msg"].removeprefix("Value error, ")
        raise InputError(message) from exc


def _strip_images(text: str) -> str:
    """Drop markdown images so model output can never load a remote picture."""
    return re.sub(r"!\[[^\]]*\]\([^)]*\)", "", clean_text(text))


class QuestionItem(BaseModel):
    question: str = Field(min_length=8)
    suggested_answer: str = Field(min_length=10)
    difficulty: Literal["Beginner", "Intermediate", "Advanced"]
    topic: str = Field(min_length=1)
    category: Literal["Technical", "HR", "Behavioral"]

    @field_validator("question", "suggested_answer", "topic")
    @classmethod
    def _clean(cls, value):
        value = _strip_images(value)
        if not value:
            raise ValueError("empty text")
        return value


class QuestionSet(BaseModel):
    questions: list[QuestionItem] = Field(min_length=1)


class Feedback(BaseModel):
    feedback: str = Field(min_length=5)
    strengths: list[str]
    weaknesses: list[str]
    suggestions: list[str]
    estimated_score: int = Field(ge=0, le=10)

    @field_validator("feedback")
    @classmethod
    def _clean(cls, value):
        return _strip_images(value)

    @field_validator("strengths", "weaknesses", "suggestions")
    @classmethod
    def _clean_list(cls, values):
        return [v for v in (_strip_images(x) for x in values) if v]
