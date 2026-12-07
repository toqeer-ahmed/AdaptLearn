"""Deliberate failure-injection integration tests for the AdaptLearn quiz attempt path.

Requirements Traceability:
- NFR-08 (atomicity): Scenarios 1, 2 and 3. A quiz attempt writes to several tables
  (quiz_attempts, attempt_answers, question_stats, student_topic_responses). When a
  database or engine step fails part-way, the whole attempt must roll back so that no
  partial rows remain. Scenario 3 also checks that concurrent attempts are not lost or
  duplicated when one of them fails.
- NFR-14 (no stack traces): Scenarios 1 and 2 assert that the JSON error envelope
  ``{"success": false, "error": {...}}`` is returned and that no traceback text leaks to the client.
- NFR-04 (token rejection): Scenario 4 asserts that malformed or forged bearer tokens are
  rejected with HTTP 401 and the same error envelope, with no stack trace.

Scenarios:
1. Database lock: ``Session.flush`` raises ``OperationalError("database is locked")`` during
   POST /api/v1/quizzes/{id}/attempts. Expect a clean 500 envelope and zero persisted rows.
2. Engine failure mid-transaction: the adaptive engine response write (the last engine
   step inside the submission transaction) raises. Expect a clean 500 and a full rollback,
   including the attempt rows already flushed earlier in the same transaction.
   Note: ``QuizService.submit_quiz_attempt`` does not call ``MasteryCalculator`` directly;
   the adaptive response recording (FR-16) is the engine-side write in this path, so that is
   the step injected here.
3. Concurrency plus failure: several students submit at once and one flush is forced to
   fail. Expect exactly one failure, the other submissions succeed, and persisted attempts
   equal the number of successful responses.
4. Invalid tokens: a malformed JWT and a JWT signed with a wrong key return 401 envelopes.
"""

import concurrent.futures
import contextlib
import os
import tempfile
import threading
from pathlib import Path
from unittest.mock import patch

import jwt
import pytest
from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session, sessionmaker

from app.api.v1.endpoints.quizzes import router as quizzes_router
from app.core.errors import setup_exception_handlers
from app.db.session import init_db
from app.models.adaptive import StudentTopicResponseModel
from app.models.progress import AttemptModel, QuestionStatsModel
from app.models.quiz import AttemptAnswerModel
from app.repositories.adaptive_repository import AdaptiveRepository
from app.repositories.progress_repository import ProgressRepository
from app.repositories.quiz_repository import QuizRepository
from app.repositories.user_repository import UserRepository
from app.schemas.quiz import (
    AnswerSubmissionItem,
    QuestionCreate,
    QuizAttemptSubmitRequest,
    QuizCreate,
)
from app.services.quiz_service import QuizService, get_quiz_service

COURSE_ID = 1
INSTRUCTOR_ID = 1
STUDENT_ID = 101
TRACEBACK_MARKERS = ("Traceback (most recent call last)", 'File "', "site-packages")


def _lock_error() -> OperationalError:
    return OperationalError("INSERT", {}, Exception("database is locked"))


def _assert_clean_error_envelope(response, expected_status: int) -> None:
    """Assert a graceful JSON error envelope with no stack trace in the body."""
    assert response.status_code == expected_status, response.text
    body = response.json()
    assert body["success"] is False
    assert "error" in body and isinstance(body["error"], dict)
    assert body["error"]["code"] == expected_status
    assert isinstance(body["error"]["message"], str) and body["error"]["message"]
    for marker in TRACEBACK_MARKERS:
        assert marker not in response.text, f"stack trace marker leaked: {marker!r}"


@pytest.fixture
def failure_env():
    """Isolated WAL-mode SQLite database, seeded quiz, service and FastAPI TestClient."""
    fd, path = tempfile.mkstemp(suffix="_failure_injection.db")
    os.close(fd)
    engine = create_engine(
        f"sqlite:///{Path(path).as_posix()}",
        connect_args={"check_same_thread": False, "timeout": 30.0},
    )
    with engine.connect() as conn:
        conn.execute(text("PRAGMA journal_mode=WAL;"))
        conn.commit()
    init_db(target_engine=engine)
    session_factory = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    quiz_repo = QuizRepository(session_factory=session_factory)
    prog_repo = ProgressRepository(session_factory=session_factory)
    adapt_repo = AdaptiveRepository(session_factory=session_factory)
    service = QuizService(
        quiz_repository=quiz_repo,
        progress_repository=prog_repo,
        adaptive_repository=adapt_repo,
        session_factory=session_factory,
    )

    prog_repo.set_course_owner(course_id=COURSE_ID, instructor_id=INSTRUCTOR_ID)
    prog_repo.enroll_student(student_id=STUDENT_ID, course_id=COURSE_ID)

    q1 = service.create_question(
        course_id=COURSE_ID,
        payload=QuestionCreate(
            course_id=COURSE_ID,
            topic_id=10,
            statement="Failure injection Q1",
            options=["A", "B"],
            correct_option_index=0,
            difficulty="easy",
        ),
        instructor_id=INSTRUCTOR_ID,
        topic_id=10,
    )
    q2 = service.create_question(
        course_id=COURSE_ID,
        payload=QuestionCreate(
            course_id=COURSE_ID,
            topic_id=10,
            statement="Failure injection Q2",
            options=["X", "Y", "Z"],
            correct_option_index=2,
            difficulty="medium",
        ),
        instructor_id=INSTRUCTOR_ID,
        topic_id=10,
    )
    quiz = service.create_quiz(
        course_id=COURSE_ID,
        payload=QuizCreate(
            course_id=COURSE_ID,
            title="Failure Injection Quiz",
            question_ids=[q1.id, q2.id],
        ),
        instructor_id=INSTRUCTOR_ID,
    )
    service.publish_quiz(quiz.id, is_published=True, instructor_id=INSTRUCTOR_ID)

    app = FastAPI(title="Failure Injection Test App")
    setup_exception_handlers(app)  # same JSON error envelope as app/main.py
    app.include_router(quizzes_router, prefix="/api/v1")
    app.dependency_overrides[get_quiz_service] = lambda: service
    client = TestClient(app)

    yield {
        "client": client,
        "service": service,
        "session_factory": session_factory,
        "quiz": quiz,
        "questions": [q1, q2],
    }

    engine.dispose()
    for suffix in ("", "-wal", "-shm"):
        candidate = Path(f"{path}{suffix}")
        if candidate.exists():
            with contextlib.suppress(OSError):
                candidate.unlink()


def _submission_payload(questions) -> dict:
    return {
        "answers": [
            {"question_id": questions[0].id, "selected_option_index": 0},
            {"question_id": questions[1].id, "selected_option_index": 2},
        ]
    }


def _count_persisted(session_factory, quiz_id: int, student_id: int, question_ids: list[int]):
    with session_factory() as session:
        attempts = session.query(AttemptModel).filter_by(quiz_id=quiz_id).count()
        answers = session.query(AttemptAnswerModel).filter(
            AttemptAnswerModel.question_id.in_(question_ids)
        ).count()
        responses = session.query(StudentTopicResponseModel).filter_by(student_id=student_id).count()
        stats = session.query(QuestionStatsModel).filter(
            QuestionStatsModel.question_id.in_(question_ids)
        ).count()
    return attempts, answers, responses, stats


class TestFailureInjection:
    """Deliberately injected failures on the quiz submission path."""

    def test_database_lock_during_attempt_returns_clean_error_and_rolls_back(self, failure_env):
        """Scenario 1 (NFR-08, NFR-14): database lock on flush -> clean 500, no persisted rows."""
        client = failure_env["client"]
        quiz = failure_env["quiz"]
        question_ids = [q.id for q in failure_env["questions"]]

        original_flush = Session.flush

        def locked_attempt_flush(self, objects=None):
            # Scope the failure to the submission transaction (the attempt summary insert),
            # so it does not fire during authentication user seeding on a fresh database.
            if any(isinstance(obj, AttemptModel) for obj in self.new):
                raise _lock_error()
            return original_flush(self, objects)

        with patch.object(Session, "flush", new=locked_attempt_flush):
            response = client.post(
                f"/api/v1/quizzes/{quiz.id}/attempts",
                json=_submission_payload(failure_env["questions"]),
                headers={"Authorization": f"Bearer token-{STUDENT_ID}-student"},
            )

        _assert_clean_error_envelope(response, 500)

        attempts, answers, responses, stats = _count_persisted(
            failure_env["session_factory"], quiz.id, STUDENT_ID, question_ids
        )
        assert attempts == 0, "quiz_attempts row persisted despite lock failure"
        assert answers == 0, "attempt_answers rows persisted despite lock failure"
        assert responses == 0, "student_topic_responses rows persisted despite lock failure"
        assert stats == 0, "question_stats rows persisted despite lock failure"

    def test_engine_failure_mid_transaction_rolls_back_flushed_attempt(self, failure_env):
        """Scenario 2 (NFR-08): adaptive engine write fails after attempt rows were flushed."""
        client = failure_env["client"]
        quiz = failure_env["quiz"]
        question_ids = [q.id for q in failure_env["questions"]]
        original_add = Session.add

        def failing_add(self, instance, _warn=True):
            # Fail only at the adaptive engine response write, which runs after the
            # attempt summary and answers have already been flushed in the same transaction.
            if isinstance(instance, StudentTopicResponseModel):
                raise RuntimeError("Injected adaptive engine failure")
            return original_add(self, instance, _warn)

        with patch.object(Session, "add", new=failing_add):
            response = client.post(
                f"/api/v1/quizzes/{quiz.id}/attempts",
                json=_submission_payload(failure_env["questions"]),
                headers={"Authorization": f"Bearer token-{STUDENT_ID}-student"},
            )

        _assert_clean_error_envelope(response, 500)

        attempts, answers, responses, stats = _count_persisted(
            failure_env["session_factory"], quiz.id, STUDENT_ID, question_ids
        )
        assert attempts == 0, "quiz_attempts row survived a mid-transaction failure"
        assert answers == 0, "attempt_answers rows survived a mid-transaction failure"
        assert responses == 0, "student_topic_responses rows survived a mid-transaction failure"
        assert stats == 0, "question_stats rows survived a mid-transaction failure"

    def test_concurrent_submissions_with_one_forced_failure_lose_no_records(self, failure_env):
        """Scenario 3 (NFR-08): one of several concurrent attempts fails; the rest persist exactly once."""
        service = failure_env["service"]
        session_factory = failure_env["session_factory"]
        quiz = failure_env["quiz"]
        questions = failure_env["questions"]
        question_ids = [q.id for q in questions]

        student_ids = [4001, 4002, 4003, 4004, 4005, 4006]
        prog_repo = ProgressRepository(session_factory=session_factory)
        for sid in student_ids:
            prog_repo.enroll_student(student_id=sid, course_id=COURSE_ID)

        fail_on_attempt_flush = 3
        lock = threading.Lock()
        flush_counter = {"attempt_flushes": 0}
        original_flush = Session.flush

        def flaky_flush(self, objects=None):
            if any(isinstance(obj, AttemptModel) for obj in self.new):
                with lock:
                    flush_counter["attempt_flushes"] += 1
                    current = flush_counter["attempt_flushes"]
                if current == fail_on_attempt_flush:
                    raise _lock_error()
            return original_flush(self, objects)

        payload = QuizAttemptSubmitRequest(
            answers=[
                AnswerSubmissionItem(question_id=questions[0].id, selected_option_index=0),
                AnswerSubmissionItem(question_id=questions[1].id, selected_option_index=2),
            ]
        )

        successes: list[int] = []
        failures: list[HTTPException] = []
        unexpected: list[BaseException] = []
        results_lock = threading.Lock()

        def worker(sid):
            try:
                res = service.submit_quiz_attempt(quiz_id=quiz.id, student_id=sid, payload=payload)
                with results_lock:
                    successes.append(res.attempt_id)
            except HTTPException as exc:
                with results_lock:
                    failures.append(exc)
            except BaseException as exc:
                with results_lock:
                    unexpected.append(exc)

        with (
            patch.object(Session, "flush", new=flaky_flush),
            concurrent.futures.ThreadPoolExecutor(max_workers=len(student_ids)) as executor,
        ):
            futures = [executor.submit(worker, sid) for sid in student_ids]
            concurrent.futures.wait(futures)

        assert not unexpected, f"Non-HTTP exceptions escaped the service: {unexpected}"
        assert len(failures) == 1, f"Expected exactly one injected failure, got {len(failures)}"
        assert failures[0].status_code == 500
        assert len(successes) == len(student_ids) - 1
        assert len(set(successes)) == len(successes), "duplicate attempt_ids were returned"

        with session_factory() as session:
            persisted_attempts = session.query(AttemptModel).filter_by(quiz_id=quiz.id).count()
            persisted_answers = session.query(AttemptAnswerModel).filter(
                AttemptAnswerModel.question_id.in_(question_ids)
            ).count()
            persisted_responses = session.query(StudentTopicResponseModel).filter(
                StudentTopicResponseModel.student_id.in_(student_ids)
            ).count()

        assert persisted_attempts == len(successes), (
            f"Persisted attempts ({persisted_attempts}) != successful responses ({len(successes)})"
        )
        assert persisted_answers == len(successes) * len(questions)
        assert persisted_responses == len(successes) * len(questions)

    @pytest.mark.xfail(
        strict=True,
        reason=(
            "DEFECT: app/core/errors.py registers no catch-all Exception handler, and "
            "app/core/auth.py:140 (get_current_user) does not catch sqlalchemy errors. A database "
            "lock during token validation escapes as a plain-text 500 'Internal Server Error' "
            "instead of the JSON error envelope."
        ),
    )
    def test_database_lock_during_authentication_returns_json_envelope(self, failure_env):
        """Scenario 1 extension (NFR-14): database lock while validating the bearer token."""
        client = failure_env["client"]
        quiz = failure_env["quiz"]

        with patch.object(
            UserRepository,
            "get_by_id",
            side_effect=_lock_error(),
        ):
            response = client.post(
                f"/api/v1/quizzes/{quiz.id}/attempts",
                json=_submission_payload(failure_env["questions"]),
                headers={"Authorization": f"Bearer token-{STUDENT_ID}-student"},
            )

        _assert_clean_error_envelope(response, 500)

    @pytest.mark.parametrize(
        "authorization",
        [
            "Bearer not-a-valid.jwt.token",
            "Bearer eyJhbGciOiJIUzI1NiJ9.e30.",
        ],
        ids=["malformed_jwt", "truncated_jwt"],
    )
    def test_malformed_token_returns_401_envelope_without_stack_trace(self, failure_env, authorization):
        """Scenario 4 (NFR-04): malformed bearer token is rejected with a clean 401."""
        client = failure_env["client"]
        quiz = failure_env["quiz"]

        response = client.post(
            f"/api/v1/quizzes/{quiz.id}/attempts",
            json=_submission_payload(failure_env["questions"]),
            headers={"Authorization": authorization},
        )

        _assert_clean_error_envelope(response, 401)

    def test_forged_signature_token_returns_401_envelope(self, failure_env):
        """Scenario 4 (NFR-04): a well-formed JWT signed with the wrong key is rejected."""
        client = failure_env["client"]
        quiz = failure_env["quiz"]
        forged = jwt.encode(
            {"sub": str(STUDENT_ID), "role": "student", "exp": 4102444800},
            "not-the-server-secret-key",
            algorithm="HS256",
        )

        response = client.post(
            f"/api/v1/quizzes/{quiz.id}/attempts",
            json=_submission_payload(failure_env["questions"]),
            headers={"Authorization": f"Bearer {forged}"},
        )

        _assert_clean_error_envelope(response, 401)
