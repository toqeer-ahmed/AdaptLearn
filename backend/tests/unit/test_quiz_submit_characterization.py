"""Characterization tests for QuizService.submit_quiz_attempt (refactoring R3).

Purpose:
- Pin the CURRENT observable behaviour of submit_quiz_attempt before it is
  refactored (Extract Method, no behaviour change).
- Cover branches that the existing suites do not assert: zero-question quiz,
  exact error details, check ordering, question-stats create/update and the
  topic-name fallback, adaptive response rows, success logging, persistence
  failure detail with exception chaining, and retry after a failed commit.

These tests must pass on the original code and on the refactored code.
"""

import contextlib
import logging
import tempfile
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

import pytest
from fastapi import HTTPException
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db.session import init_db
from app.models.adaptive import StudentTopicResponseModel
from app.models.course import TopicModel
from app.models.progress import AttemptModel, CourseOwnerModel, EnrollmentModel, QuestionStatsModel
from app.models.quiz import AttemptAnswerModel
from app.repositories.adaptive_repository import AdaptiveRepository
from app.repositories.progress_repository import ProgressRepository
from app.repositories.quiz_repository import QuizRecord, QuizRepository
from app.schemas.quiz import (
    AnswerSubmissionItem,
    QuestionCreate,
    QuizAttemptSubmitRequest,
    QuizCreate,
)
from app.services.quiz_service import QuizService

COURSE_ID = 1
INSTRUCTOR_ID = 10
STUDENT_ID = 101
UNENROLLED_STUDENT_ID = 999


@pytest.fixture
def env():
    """Isolated SQLite database with one course, one instructor and one enrolled student."""
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
        db_path = Path(f.name)

    engine = create_engine(f"sqlite:///{db_path}", connect_args={"check_same_thread": False})
    session_factory = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    init_db(target_engine=engine)

    quiz_repo = QuizRepository(session_factory=session_factory)
    service = QuizService(
        quiz_repository=quiz_repo,
        progress_repository=ProgressRepository(session_factory=session_factory),
        adaptive_repository=AdaptiveRepository(session_factory=session_factory),
        session_factory=session_factory,
    )

    with session_factory() as session:
        session.add(CourseOwnerModel(course_id=COURSE_ID, instructor_id=INSTRUCTOR_ID))
        session.add(EnrollmentModel(course_id=COURSE_ID, student_id=STUDENT_ID))
        session.commit()

    yield {"service": service, "quiz_repo": quiz_repo, "session_factory": session_factory}

    engine.dispose()
    if db_path.exists():
        with contextlib.suppress(PermissionError):
            db_path.unlink()


@pytest.fixture
def service_log():
    """Collect records emitted by the quiz service logger, whatever global logging state is.

    caplog is not used because other test modules change global logging state:
    - tests/unit/test_logging.py calls setup_logging(), which sets propagate=False on "app".
    - tests/unit/test_migrations.py runs alembic, whose env.py calls fileConfig(), which
      disables existing loggers. Without re-enabling, this logger emits nothing.
    """
    records: list[logging.LogRecord] = []

    class _Collector(logging.Handler):
        def emit(self, record: logging.LogRecord) -> None:
            records.append(record)

    service_logger = logging.getLogger("app.services.quiz_service")
    previous_level = service_logger.level
    previous_disabled = service_logger.disabled
    handler = _Collector(level=logging.DEBUG)
    service_logger.addHandler(handler)
    service_logger.setLevel(logging.DEBUG)
    service_logger.disabled = False
    try:
        yield records
    finally:
        service_logger.removeHandler(handler)
        service_logger.setLevel(previous_level)
        service_logger.disabled = previous_disabled


def _make_question(service, statement, topic_id, difficulty="easy", correct_option_index=0):
    return service.create_question(
        course_id=COURSE_ID,
        payload=QuestionCreate(
            course_id=COURSE_ID,
            topic_id=topic_id,
            statement=statement,
            options=["A", "B", "C"],
            correct_option_index=correct_option_index,
            difficulty=difficulty,
        ),
        instructor_id=INSTRUCTOR_ID,
        topic_id=topic_id,
    )


def _make_published_quiz(service, title, question_ids):
    quiz = service.create_quiz(
        course_id=COURSE_ID,
        payload=QuizCreate(course_id=COURSE_ID, title=title, question_ids=question_ids),
        instructor_id=INSTRUCTOR_ID,
    )
    service.publish_quiz(quiz.id, is_published=True, instructor_id=INSTRUCTOR_ID)
    return quiz


def _submission(*pairs):
    """Build a payload from (question_id, selected_option_index) pairs."""
    return QuizAttemptSubmitRequest(
        answers=[
            AnswerSubmissionItem(question_id=qid, selected_option_index=idx) for qid, idx in pairs
        ]
    )


# ---------------------------------------------------------------------------
# Error branches: exact status codes and details
# ---------------------------------------------------------------------------


class TestSubmitErrorBranchesExact:
    def test_missing_quiz_returns_404_with_exact_detail(self, env):
        service: QuizService = env["service"]

        with pytest.raises(HTTPException) as exc:
            service.submit_quiz_attempt(9999, STUDENT_ID, _submission((1, 0)))

        assert exc.value.status_code == 404
        assert exc.value.detail == "Quiz with ID 9999 not found"

    def test_unpublished_quiz_returns_400_with_exact_detail(self, env):
        service: QuizService = env["service"]
        q = _make_question(service, "Q1", topic_id=10)
        quiz = service.create_quiz(
            course_id=COURSE_ID,
            payload=QuizCreate(course_id=COURSE_ID, title="Draft", question_ids=[q.id]),
            instructor_id=INSTRUCTOR_ID,
        )

        with pytest.raises(HTTPException) as exc:
            service.submit_quiz_attempt(quiz.id, STUDENT_ID, _submission((q.id, 0)))

        assert exc.value.status_code == 400
        assert exc.value.detail == "Cannot submit attempt for an unpublished quiz."

    def test_unpublished_check_runs_before_enrollment_check(self, env):
        """An unenrolled student on an unpublished quiz gets the 400, not the 403."""
        service: QuizService = env["service"]
        q = _make_question(service, "Q1", topic_id=10)
        quiz = service.create_quiz(
            course_id=COURSE_ID,
            payload=QuizCreate(course_id=COURSE_ID, title="Draft", question_ids=[q.id]),
            instructor_id=INSTRUCTOR_ID,
        )

        with pytest.raises(HTTPException) as exc:
            service.submit_quiz_attempt(quiz.id, UNENROLLED_STUDENT_ID, _submission((q.id, 0)))

        assert exc.value.status_code == 400

    def test_zero_question_published_quiz_returns_400(self, env):
        """Defensive branch: a published quiz with no questions cannot be graded.

        publish_quiz already blocks empty quizzes, so the quiz is stubbed here
        to reach this branch.
        """
        service: QuizService = env["service"]
        quiz_repo: QuizRepository = env["quiz_repo"]
        empty_quiz = QuizRecord(
            id=500,
            course_id=COURSE_ID,
            title="Empty",
            description=None,
            topic_id=None,
            is_published=True,
            is_practice=False,
            questions=[],
        )

        with (
            patch.object(quiz_repo, "get_quiz_by_id", return_value=empty_quiz),
            pytest.raises(HTTPException) as exc,
        ):
            service.submit_quiz_attempt(500, STUDENT_ID, _submission((1, 0)))

        assert exc.value.status_code == 400
        assert exc.value.detail == "Quiz contains zero questions."

    def test_duplicate_submission_returns_400_with_exact_detail(self, env):
        service: QuizService = env["service"]
        q = _make_question(service, "Q1", topic_id=10)
        quiz = _make_published_quiz(service, "Dup", [q.id])

        with pytest.raises(HTTPException) as exc:
            service.submit_quiz_attempt(quiz.id, STUDENT_ID, _submission((q.id, 0), (q.id, 1)))

        assert exc.value.status_code == 400
        assert exc.value.detail == f"Duplicate submission for question ID {q.id}."

    def test_foreign_question_returns_400_with_exact_detail(self, env):
        service: QuizService = env["service"]
        q = _make_question(service, "Q1", topic_id=10)
        quiz = _make_published_quiz(service, "Foreign", [q.id])

        with pytest.raises(HTTPException) as exc:
            service.submit_quiz_attempt(quiz.id, STUDENT_ID, _submission((9999, 0)))

        assert exc.value.status_code == 400
        assert exc.value.detail == f"Question ID 9999 does not belong to quiz {quiz.id}."

    def test_out_of_bounds_option_returns_422_with_exact_detail(self, env):
        service: QuizService = env["service"]
        q = _make_question(service, "Q1", topic_id=10)
        quiz = _make_published_quiz(service, "Bounds", [q.id])

        with pytest.raises(HTTPException) as exc:
            service.submit_quiz_attempt(quiz.id, STUDENT_ID, _submission((q.id, 3)))

        assert exc.value.status_code == 422
        assert exc.value.detail == f"Selected option index 3 out of bounds for question {q.id}."

    def test_repeated_foreign_id_reports_foreign_error_not_duplicate(self, env):
        """Check order: the foreign-question check runs before duplicate detection can fire.

        The first occurrence of the foreign ID already fails the membership check,
        so the second occurrence is never reached.
        """
        service: QuizService = env["service"]
        q = _make_question(service, "Q1", topic_id=10)
        quiz = _make_published_quiz(service, "Order", [q.id])

        with pytest.raises(HTTPException) as exc:
            service.submit_quiz_attempt(quiz.id, STUDENT_ID, _submission((9999, 0), (9999, 0)))

        assert exc.value.status_code == 400
        assert exc.value.detail == f"Question ID 9999 does not belong to quiz {quiz.id}."

    def test_rejected_submission_writes_nothing(self, env):
        """A validation failure part-way through the answers persists no attempt rows."""
        service: QuizService = env["service"]
        session_factory = env["session_factory"]
        q1 = _make_question(service, "Q1", topic_id=10)
        q2 = _make_question(service, "Q2", topic_id=10)
        quiz = _make_published_quiz(service, "Partial", [q1.id, q2.id])

        with pytest.raises(HTTPException):
            service.submit_quiz_attempt(quiz.id, STUDENT_ID, _submission((q1.id, 0), (q2.id, 9)))

        with session_factory() as session:
            assert session.query(AttemptModel).filter_by(quiz_id=quiz.id).count() == 0
            assert session.query(AttemptAnswerModel).count() == 0
            assert session.query(StudentTopicResponseModel).count() == 0


# ---------------------------------------------------------------------------
# Success path: response shape and persisted rows
# ---------------------------------------------------------------------------


class TestSubmitSuccessCharacterization:
    def test_partial_submission_grades_only_submitted_answers(self, env):
        service: QuizService = env["service"]
        session_factory = env["session_factory"]
        q1 = _make_question(service, "Q1", topic_id=10, correct_option_index=0)
        q2 = _make_question(service, "Q2", topic_id=10, correct_option_index=0)
        q3 = _make_question(service, "Q3", topic_id=10, correct_option_index=0)
        quiz = _make_published_quiz(service, "Partial", [q1.id, q2.id, q3.id])

        result = service.submit_quiz_attempt(quiz.id, STUDENT_ID, _submission((q1.id, 0)))

        assert [a.question_id for a in result.answers] == [q1.id]
        assert result.total_questions == 3
        assert result.correct_answers == 1
        assert result.score == 0.3333
        assert result.topic_scores[0].total_questions == 3
        assert result.topic_scores[0].correct_count == 1

        with session_factory() as session:
            rows = session.query(AttemptAnswerModel).filter_by(attempt_id=result.attempt_id).all()
            assert [r.question_id for r in rows] == [q1.id]

    def test_response_and_persisted_attempt_summary_agree(self, env):
        service: QuizService = env["service"]
        session_factory = env["session_factory"]
        q1 = _make_question(service, "Q1", topic_id=10, correct_option_index=0)
        q2 = _make_question(service, "Q2", topic_id=10, correct_option_index=0)
        quiz = _make_published_quiz(service, "Summary", [q1.id, q2.id])

        result = service.submit_quiz_attempt(
            quiz.id, STUDENT_ID, _submission((q1.id, 0), (q2.id, 1))
        )

        assert result.quiz_id == quiz.id
        assert result.quiz_title == "Summary"
        assert result.score == 0.5
        assert result.correct_answers == 1
        assert datetime.fromisoformat(result.submitted_at).tzinfo is not None

        with session_factory() as session:
            row = session.query(AttemptModel).filter_by(attempt_id=result.attempt_id).one()
            assert row.student_id == STUDENT_ID
            assert row.course_id == COURSE_ID
            assert row.quiz_id == quiz.id
            assert row.quiz_title == "Summary"
            assert row.score == 0.5
            assert row.total_questions == 2
            assert row.submitted_at == result.submitted_at

    def test_topic_breakdown_sorted_by_topic_id_with_zero_scores(self, env):
        service: QuizService = env["service"]
        qa = _make_question(service, "Topic 20 Q", topic_id=20, correct_option_index=0)
        qb = _make_question(service, "Topic 10 Q", topic_id=10, correct_option_index=0)
        quiz = _make_published_quiz(service, "Topics", [qa.id, qb.id])

        result = service.submit_quiz_attempt(quiz.id, STUDENT_ID, _submission((qa.id, 0)))

        assert [t.topic_id for t in result.topic_scores] == [10, 20]
        by_topic = {t.topic_id: t for t in result.topic_scores}
        assert by_topic[10].topic_score == 0.0
        assert by_topic[10].correct_count == 0
        assert by_topic[10].total_questions == 1
        assert by_topic[20].topic_score == 1.0
        assert by_topic[20].correct_count == 1

    def test_question_stats_created_with_topic_title_when_topic_row_exists(self, env):
        service: QuizService = env["service"]
        session_factory = env["session_factory"]
        with session_factory() as session:
            session.add(
                TopicModel(id=50, course_id=COURSE_ID, title="Loops", order_index=0, is_active=True)
            )
            session.commit()
        q = _make_question(service, "Loop Q", topic_id=50, difficulty="hard")
        quiz = _make_published_quiz(service, "Loops", [q.id])

        service.submit_quiz_attempt(quiz.id, STUDENT_ID, _submission((q.id, 0)))

        with session_factory() as session:
            stat = session.query(QuestionStatsModel).filter_by(question_id=q.id).one()
            assert stat.course_id == COURSE_ID
            assert stat.question_text == "Loop Q"
            assert stat.topic_id == 50
            assert stat.topic_name == "Loops"
            assert stat.difficulty == "Hard"
            assert stat.times_answered == 1
            assert stat.correct_count == 1

    def test_question_stats_topic_name_falls_back_when_no_topic_row(self, env):
        service: QuizService = env["service"]
        session_factory = env["session_factory"]
        q = _make_question(service, "Orphan Q", topic_id=77, correct_option_index=0)
        quiz = _make_published_quiz(service, "Fallback", [q.id])

        service.submit_quiz_attempt(quiz.id, STUDENT_ID, _submission((q.id, 1)))

        with session_factory() as session:
            stat = session.query(QuestionStatsModel).filter_by(question_id=q.id).one()
            assert stat.topic_name == "Topic 77"
            assert stat.times_answered == 1
            assert stat.correct_count == 0

    def test_repeat_attempt_increments_existing_question_stats(self, env):
        service: QuizService = env["service"]
        session_factory = env["session_factory"]
        q = _make_question(service, "Repeat Q", topic_id=10, correct_option_index=0)
        quiz = _make_published_quiz(service, "Repeat", [q.id])

        service.submit_quiz_attempt(quiz.id, STUDENT_ID, _submission((q.id, 0)))
        service.submit_quiz_attempt(quiz.id, STUDENT_ID, _submission((q.id, 1)))

        with session_factory() as session:
            stats = session.query(QuestionStatsModel).filter_by(question_id=q.id).all()
            assert len(stats) == 1
            assert stats[0].times_answered == 2
            assert stats[0].correct_count == 1

    def test_adaptive_responses_one_per_answer_with_normalised_difficulty(self, env):
        service: QuizService = env["service"]
        session_factory = env["session_factory"]
        q1 = _make_question(service, "Easy Q", topic_id=10, difficulty="easy")
        q2 = _make_question(service, "Hard Q", topic_id=20, difficulty="hard")
        quiz = _make_published_quiz(service, "Adaptive", [q1.id, q2.id])

        service.submit_quiz_attempt(quiz.id, STUDENT_ID, _submission((q1.id, 0), (q2.id, 2)))

        with session_factory() as session:
            rows = (
                session.query(StudentTopicResponseModel)
                .filter_by(student_id=STUDENT_ID)
                .order_by(StudentTopicResponseModel.topic_id)
                .all()
            )
            assert [(r.topic_id, r.difficulty, r.is_correct) for r in rows] == [
                (10, "Easy", True),
                (20, "Hard", False),
            ]

    def test_success_is_logged_at_info_with_percentage_score(self, env, service_log):
        service: QuizService = env["service"]
        q1 = _make_question(service, "Q1", topic_id=10, correct_option_index=0)
        q2 = _make_question(service, "Q2", topic_id=10, correct_option_index=0)
        quiz = _make_published_quiz(service, "Logged", [q1.id, q2.id])

        result = service.submit_quiz_attempt(
            quiz.id, STUDENT_ID, _submission((q1.id, 0), (q2.id, 1))
        )

        messages = [r.getMessage() for r in service_log if r.levelno == logging.INFO]
        assert (
            f"Quiz attempt {result.attempt_id} submitted for student {STUDENT_ID} "
            f"on quiz {quiz.id} (score=50.00%)"
        ) in messages


# ---------------------------------------------------------------------------
# Persistence failure: rollback, exact detail, chaining, retry
# ---------------------------------------------------------------------------


class TestSubmitPersistenceFailureCharacterization:
    def test_commit_failure_returns_500_with_exact_detail_and_chains_cause(self, env):
        service: QuizService = env["service"]
        q = _make_question(service, "Q1", topic_id=10)
        quiz = _make_published_quiz(service, "Fail", [q.id])
        original = RuntimeError("Simulated Disk/Commit Failure")

        with (
            patch("sqlalchemy.orm.Session.commit", side_effect=original),
            pytest.raises(HTTPException) as exc,
        ):
            service.submit_quiz_attempt(quiz.id, STUDENT_ID, _submission((q.id, 0)))

        assert exc.value.status_code == 500
        assert exc.value.detail == (
            "Atomic quiz submission transaction failed: Simulated Disk/Commit Failure"
        )
        assert exc.value.__cause__ is original

    def test_commit_failure_is_logged_at_error_level(self, env, service_log):
        service: QuizService = env["service"]
        q = _make_question(service, "Q1", topic_id=10)
        quiz = _make_published_quiz(service, "FailLog", [q.id])

        with (
            patch(
                "sqlalchemy.orm.Session.commit",
                side_effect=RuntimeError("Simulated Disk/Commit Failure"),
            ),
            pytest.raises(HTTPException),
        ):
            service.submit_quiz_attempt(quiz.id, STUDENT_ID, _submission((q.id, 0)))

        messages = [r.getMessage() for r in service_log if r.levelno == logging.ERROR]
        assert (
            f"Atomic quiz submission failed for student {STUDENT_ID} on quiz {quiz.id}: "
            "Simulated Disk/Commit Failure"
        ) in messages

    def test_retry_after_failed_commit_succeeds_with_single_attempt(self, env):
        """After a rolled-back failure, the same submission can be retried cleanly."""
        service: QuizService = env["service"]
        session_factory = env["session_factory"]
        q = _make_question(service, "Q1", topic_id=10, correct_option_index=0)
        quiz = _make_published_quiz(service, "Retry", [q.id])
        submission = _submission((q.id, 0))

        with (
            patch(
                "sqlalchemy.orm.Session.commit",
                side_effect=RuntimeError("Simulated Disk/Commit Failure"),
            ),
            pytest.raises(HTTPException),
        ):
            service.submit_quiz_attempt(quiz.id, STUDENT_ID, submission)

        result = service.submit_quiz_attempt(quiz.id, STUDENT_ID, submission)

        assert result.correct_answers == 1
        with session_factory() as session:
            assert session.query(AttemptModel).filter_by(quiz_id=quiz.id).count() == 1
            stat = session.query(QuestionStatsModel).filter_by(question_id=q.id).one()
            assert stat.times_answered == 1
            assert stat.correct_count == 1
