"""Mock interview logic as a small state machine (independent of Streamlit).

States:  ANSWERING --submit/skip--> FEEDBACK --next--> ANSWERING ... --> SUMMARY
         ANSWERING or FEEDBACK --finish--> SUMMARY
"""
from dataclasses import dataclass, field

from modules import prompt_engineering as prompts
from modules.validators import Feedback, GenerationRequest, QuestionItem, validate_answer

ANSWERING = "answering"
FEEDBACK = "feedback"
SUMMARY = "summary"


class StateError(RuntimeError):
    """Raised when an action is not allowed in the current state."""


@dataclass
class Turn:
    """One question together with the candidate's answer and the AI feedback."""
    answer: str = ""
    feedback: Feedback | None = None
    skipped: bool = False


@dataclass
class MockInterview:
    request: GenerationRequest
    questions: list[QuestionItem]
    index: int = 0
    state: str = ANSWERING
    turns: list[Turn] = field(default_factory=list)

    def __post_init__(self):
        if not self.questions:
            raise ValueError("A mock interview needs at least one question.")
        if not self.turns:
            self.turns = [Turn() for _ in self.questions]

    @property
    def current_question(self) -> QuestionItem:
        return self.questions[self.index]

    @property
    def current_turn(self) -> Turn:
        return self.turns[self.index]

    @property
    def is_last(self) -> bool:
        return self.index == len(self.questions) - 1

    def _require(self, *allowed: str) -> None:
        if self.state not in allowed:
            raise StateError(f"This action is not allowed while the interview is '{self.state}'.")

    def submit_answer(self, client, answer: str) -> Feedback:
        """Evaluate the answer. If Gemini fails, the state does not change."""
        self._require(ANSWERING)
        answer = validate_answer(answer)
        question = self.current_question
        feedback = client.generate_json(
            prompts.FEEDBACK_SYSTEM,
            prompts.build_feedback_prompt(
                self.request.job_role, self.request.difficulty, question.question,
                question.suggested_answer, answer),
            Feedback)
        self.current_turn.answer = answer
        self.current_turn.feedback = feedback
        self.state = FEEDBACK
        return feedback

    def skip(self) -> None:
        self._require(ANSWERING)
        self.current_turn.skipped = True
        self.state = FEEDBACK

    def next_question(self) -> None:
        self._require(FEEDBACK)
        if self.is_last:
            self.state = SUMMARY
        else:
            self.index += 1
            self.state = ANSWERING

    def finish(self) -> None:
        self._require(ANSWERING, FEEDBACK)
        self.state = SUMMARY

    def summary(self) -> dict:
        """Totals are calculated locally, so no extra API call is needed."""
        done = [t.feedback for t in self.turns if t.feedback]
        scores = [f.estimated_score for f in done]
        return {
            "total": len(self.questions),
            "answered": len(done),
            "skipped": sum(t.skipped for t in self.turns),
            "average_score": round(sum(scores) / len(scores), 1) if scores else None,
            "strengths": list(dict.fromkeys(s for f in done for s in f.strengths))[:5],
            "suggestions": list(dict.fromkeys(s for f in done for s in f.suggestions))[:5],
        }
