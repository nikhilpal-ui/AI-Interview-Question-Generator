from conftest import FEEDBACK, make_client, question_set, request_for

from modules.database import Database
from modules.mock_interview import MockInterview
from modules.validators import QuestionSet


def questions(count=3):
    return QuestionSet.model_validate(question_set(count)).questions


def test_save_and_read_generated_session(db):
    session_id = db.save_generated(request_for(), questions(), "test-model")
    session = db.get_session(session_id)
    assert session["job_role"] == "Python Developer" and session["created_at"]
    assert [q["position"] for q in session["questions"]] == [1, 2, 3]
    assert db.list_sessions()[0]["question_count"] == 3


def test_save_mock_with_answers_and_feedback(db):
    client, _, _ = make_client(FEEDBACK)
    interview = MockInterview(request_for(), questions())
    interview.submit_answer(client, "My answer")
    interview.next_question()
    interview.skip()
    session = db.get_session(db.save_mock(interview))
    first, second, third = session["questions"]
    assert first["answer"] == "My answer" and first["estimated_score"] == 7
    assert first["strengths"] == ["Clear"]
    assert second["skipped"] == 1 and second["feedback"] is None
    assert third["answer"] is None
    assert db.stats() == {"sessions": 1, "questions": 3, "mocks": 1, "evaluated": 1}


def test_delete_cascades(db):
    client, _, _ = make_client(FEEDBACK)
    interview = MockInterview(request_for(), questions())
    interview.submit_answer(client, "My answer")
    session_id = db.save_mock(interview)
    assert db.delete_session(session_id)
    assert db.get_session(session_id) is None
    assert db.stats() == {"sessions": 0, "questions": 0, "mocks": 0, "evaluated": 0}
    assert not db.delete_session(session_id)


def test_delete_all(db):
    db.save_generated(request_for(), questions())
    db.save_generated(request_for(), questions())
    db.delete_all()
    assert db.list_sessions() == []


def test_quotes_and_sql_text_are_stored_as_plain_data(db):
    role = "Dev'); DROP TABLE sessions;--"
    session_id = db.save_generated(request_for(job_role=role), questions())
    assert db.get_session(session_id)["job_role"] == role


def test_database_is_created_automatically_and_persists(tmp_path):
    path = tmp_path / "new_folder" / "app.db"
    Database(path).save_generated(request_for(), questions())
    assert len(Database(path).list_sessions()) == 1
