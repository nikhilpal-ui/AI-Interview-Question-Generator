"""Generate a unique, fair set of interview questions."""
import re
from dataclasses import dataclass
from difflib import SequenceMatcher

from modules import prompt_engineering as prompts
from modules.gemini_client import BadResponseError, GeminiError
from modules.validators import GenerationRequest, QuestionItem, QuestionSet, is_discriminatory

SIMILARITY_LIMIT = 0.9


@dataclass
class GenerationResult:
    questions: list[QuestionItem]
    warning: str = ""


def _normalise(text: str) -> str:
    # Keep + and # so that "C", "C++" and "C#" stay different.
    return " ".join(re.sub(r"[^\w+#]+", " ", text.lower()).split())


def is_duplicate(question: str, others: list[str]) -> bool:
    """True when the question is (almost) the same as one already seen."""
    a = _normalise(question)
    for other in others:
        b = _normalise(other)
        if a == b:
            return True
        # Compare word lists, so one changed key word in a short question still counts.
        if SequenceMatcher(None, a.split(), b.split()).ratio() >= SIMILARITY_LIMIT:
            return True
    return False


def _accept(candidates, request, kept: list, seen: list[str]) -> None:
    """Add the candidates that pass every check to `kept`."""
    for item in candidates:
        if len(kept) >= request.count:
            return
        if is_discriminatory(item.question) or is_duplicate(item.question, seen):
            continue
        if request.interview_type != "Mixed" and item.category != request.interview_type:
            continue
        if item.difficulty != request.difficulty:
            continue
        kept.append(item)
        seen.append(item.question)


def generate_questions(client, request: GenerationRequest,
                       avoid: list[str] | None = None) -> GenerationResult:
    """Ask Gemini for questions; make one top-up request if some were rejected.

    API errors are raised to the caller. Questions are never made up locally.
    """
    seen = list(avoid or [])
    kept: list[QuestionItem] = []

    reply = client.generate_json(
        prompts.QUESTION_SYSTEM,
        prompts.build_question_prompt(request, avoid=seen), QuestionSet)
    _accept(reply.questions, request, kept, seen)

    warning = ""
    missing = request.count - len(kept)
    if missing:
        try:
            reply = client.generate_json(
                prompts.QUESTION_SYSTEM,
                prompts.build_question_prompt(request, count=missing, avoid=seen), QuestionSet)
            _accept(reply.questions, request, kept, seen)
        except GeminiError as exc:
            if not kept:
                raise
            warning = f"Could not fetch the remaining questions: {exc} "

    if not kept:
        raise BadResponseError(
            "Gemini returned no usable new questions. Change the role or skills and try again.")
    if len(kept) < request.count:
        warning += (f"Showing {len(kept)} of {request.count} questions; the others were "
                    "duplicates or did not match your choices.")
    return GenerationResult(kept, warning.strip())
