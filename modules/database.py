"""SQLite storage. All queries are parameterised. Data is saved only when the user asks."""
import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

from modules.validators import GenerationRequest, QuestionItem

SCHEMA = """
CREATE TABLE IF NOT EXISTS sessions (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at     TEXT NOT NULL,
    session_type   TEXT NOT NULL CHECK (session_type IN ('generator', 'mock')),
    job_role       TEXT NOT NULL,
    difficulty     TEXT NOT NULL,
    interview_type TEXT NOT NULL,
    experience     TEXT NOT NULL,
    skills         TEXT NOT NULL DEFAULT '',
    model          TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS questions (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id       INTEGER NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,
    position         INTEGER NOT NULL,
    question         TEXT NOT NULL,
    suggested_answer TEXT NOT NULL,
    difficulty       TEXT NOT NULL,
    topic            TEXT NOT NULL,
    category         TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS responses (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    question_id INTEGER NOT NULL UNIQUE REFERENCES questions(id) ON DELETE CASCADE,
    answer      TEXT NOT NULL DEFAULT '',
    skipped     INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS feedback (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    response_id     INTEGER NOT NULL UNIQUE REFERENCES responses(id) ON DELETE CASCADE,
    feedback        TEXT NOT NULL,
    strengths       TEXT NOT NULL,
    weaknesses      TEXT NOT NULL,
    suggestions     TEXT NOT NULL,
    estimated_score INTEGER NOT NULL CHECK (estimated_score BETWEEN 0 AND 10)
);
"""


class Database:
    def __init__(self, path: Path | str):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as conn:
            conn.executescript(SCHEMA)

    @contextmanager
    def _connect(self):
        """Open a connection, commit or roll back, and always close it."""
        conn = sqlite3.connect(self.path, timeout=10)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        conn.execute("PRAGMA secure_delete = ON")  # overwrite deleted data
        try:
            with conn:
                yield conn
        finally:
            conn.close()

    def _insert_session(self, conn, session_type: str, request: GenerationRequest,
                        model: str) -> int:
        cursor = conn.execute(
            "INSERT INTO sessions (created_at, session_type, job_role, difficulty, "
            "interview_type, experience, skills, model) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (datetime.now().isoformat(sep=" ", timespec="seconds"), session_type,
             request.job_role, request.difficulty, request.interview_type,
             request.experience, request.skills, model))
        return cursor.lastrowid

    @staticmethod
    def _insert_question(conn, session_id: int, position: int, q: QuestionItem) -> int:
        cursor = conn.execute(
            "INSERT INTO questions (session_id, position, question, suggested_answer, "
            "difficulty, topic, category) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (session_id, position, q.question, q.suggested_answer, q.difficulty,
             q.topic, q.category))
        return cursor.lastrowid

    def save_generated(self, request, questions: list[QuestionItem], model: str = "") -> int:
        with self._connect() as conn:
            session_id = self._insert_session(conn, "generator", request, model)
            for position, q in enumerate(questions, 1):
                self._insert_question(conn, session_id, position, q)
        return session_id

    def save_mock(self, interview, model: str = "") -> int:
        with self._connect() as conn:
            session_id = self._insert_session(conn, "mock", interview.request, model)
            for position, (q, turn) in enumerate(zip(interview.questions, interview.turns), 1):
                question_id = self._insert_question(conn, session_id, position, q)
                if not (turn.feedback or turn.skipped):
                    continue  # never reached
                response_id = conn.execute(
                    "INSERT INTO responses (question_id, answer, skipped) VALUES (?, ?, ?)",
                    (question_id, turn.answer, int(turn.skipped))).lastrowid
                if turn.feedback:
                    f = turn.feedback
                    conn.execute(
                        "INSERT INTO feedback (response_id, feedback, strengths, weaknesses, "
                        "suggestions, estimated_score) VALUES (?, ?, ?, ?, ?, ?)",
                        (response_id, f.feedback, json.dumps(f.strengths),
                         json.dumps(f.weaknesses), json.dumps(f.suggestions), f.estimated_score))
        return session_id

    def list_sessions(self, limit: int | None = None) -> list[dict]:
        sql = ("SELECT s.*, COUNT(q.id) AS question_count FROM sessions s "
               "LEFT JOIN questions q ON q.session_id = s.id "
               "GROUP BY s.id ORDER BY s.id DESC LIMIT ?")
        with self._connect() as conn:
            rows = conn.execute(sql, (-1 if limit is None else limit,)).fetchall()
        return [dict(r) for r in rows]

    def get_session(self, session_id: int) -> dict | None:
        with self._connect() as conn:
            session = conn.execute("SELECT * FROM sessions WHERE id = ?",
                                   (session_id,)).fetchone()
            if session is None:
                return None
            rows = conn.execute(
                "SELECT q.*, r.answer, r.skipped, f.feedback, f.strengths, f.weaknesses, "
                "f.suggestions, f.estimated_score FROM questions q "
                "LEFT JOIN responses r ON r.question_id = q.id "
                "LEFT JOIN feedback f ON f.response_id = r.id "
                "WHERE q.session_id = ? ORDER BY q.position", (session_id,)).fetchall()
        questions = []
        for row in rows:
            item = dict(row)
            for key in ("strengths", "weaknesses", "suggestions"):
                item[key] = json.loads(item[key]) if item[key] else []
            questions.append(item)
        return {**dict(session), "questions": questions}

    def delete_session(self, session_id: int) -> bool:
        with self._connect() as conn:
            return conn.execute("DELETE FROM sessions WHERE id = ?",
                                (session_id,)).rowcount > 0

    def delete_all(self) -> None:
        with self._connect() as conn:
            conn.execute("DELETE FROM sessions")

    def stats(self) -> dict:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT (SELECT COUNT(*) FROM sessions) AS sessions, "
                "(SELECT COUNT(*) FROM questions) AS questions, "
                "(SELECT COUNT(*) FROM sessions WHERE session_type = 'mock') AS mocks, "
                "(SELECT COUNT(*) FROM feedback) AS evaluated").fetchone()
        return dict(row)
