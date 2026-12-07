"""Concurrency and race-condition integration test suite for AdaptLearn.

Requirements Traceability:
- NFR-08: Transactional integrity, ACID compliance, and concurrency safety.
- NFR-05 & NFR-06: Role-based access control and student isolation under load.
- FR-13: Atomic quiz attempt submission under concurrent writes.
- FR-21 & FR-22: Concurrent student enrollment safety.
- FR-24: Accurate shared question statistics aggregation under concurrent submissions.
"""
import concurrent.futures
import contextlib
import dataclasses
import os
import tempfile
from pathlib import Path

import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from app.db.session import init_db
from app.models.adaptive import StudentTopicResponseModel
from app.models.progress import AttemptModel, EnrollmentModel, QuestionStatsModel
from app.models.quiz import AttemptAnswerModel
from app.repositories.adaptive_repository import AdaptiveRepository
from app.repositories.progress_repository import ProgressRepository
from app.repositories.quiz_repository import QuestionRecordInput, QuizRecordInput, QuizRepository
from app.schemas.quiz import AnswerSubmissionItem, QuizAttemptSubmitRequest
from app.services.quiz_service import QuizService


@pytest.fixture
def concurrency_db():
    """Create an isolated temporary SQLite database configured for concurrent access."""
    fd, path = tempfile.mkstemp(suffix="_concurrency_test.db")
    os.close(fd)
    db_url = f"sqlite:///{Path(path).as_posix()}"

    # Use timeout=30.0 and check_same_thread=False for multithreaded test access
    engine = create_engine(
        db_url,
        connect_args={"check_same_thread": False, "timeout": 30.0},
    )

    # Initialize tables and enable WAL mode for concurrent read/write throughput
    with engine.connect() as conn:
        conn.execute(text("PRAGMA journal_mode=WAL;"))
        conn.commit()

    init_db(target_engine=engine)
    session_factory = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    try:
        yield engine, session_factory
    finally:
        engine.dispose()
        if os.path.exists(path):
            with contextlib.suppress(OSError):
                os.remove(path)


@pytest.fixture
def seeded_concurrency_env(concurrency_db):
    """Seed course, instructor, quiz, and questions for concurrency tests."""
    engine, session_factory = concurrency_db

    quiz_repo = QuizRepository(session_factory=session_factory)
    progress_repo = ProgressRepository(session_factory=session_factory)
    adaptive_repo = AdaptiveRepository(session_factory=session_factory)

    course_id = 10
    instructor_id = 99

    # Setup course owner
    progress_repo.set_course_owner(course_id=course_id, instructor_id=instructor_id)

    # Create 3 questions
    q1 = quiz_repo.create_question(
        QuestionRecordInput(
            course_id=course_id,
            topic_id=1,
            statement="Concurrency Question 1",
            options=["Option A", "Option B", "Option C"],
            correct_option_index=1,
            difficulty="Medium",
        )
    )
    q2 = quiz_repo.create_question(
        QuestionRecordInput(
            course_id=course_id,
            topic_id=1,
            statement="Concurrency Question 2",
            options=["True", "False"],
            correct_option_index=0,
            difficulty="Easy",
        )
    )
    q3 = quiz_repo.create_question(
        QuestionRecordInput(
            course_id=course_id,
            topic_id=2,
            statement="Concurrency Question 3",
            options=["1", "2", "3", "4"],
            correct_option_index=2,
            difficulty="Hard",
        )
    )

    # Create published quiz
    quiz = quiz_repo.create_quiz(
        QuizRecordInput(
            course_id=course_id,
            title="Concurrent Stress Quiz",
            question_ids=[q1.id, q2.id, q3.id],
            is_published=True,
        )
    )

    service = QuizService(
        quiz_repository=quiz_repo,
        progress_repository=progress_repo,
        adaptive_repository=adaptive_repo,
        session_factory=session_factory,
    )

    return {
        "engine": engine,
        "session_factory": session_factory,
        "course_id": course_id,
        "instructor_id": instructor_id,
        "quiz": quiz,
        "questions": [q1, q2, q3],
        "quiz_repo": quiz_repo,
        "progress_repo": progress_repo,
        "adaptive_repo": adaptive_repo,
        "service": service,
    }


class TestConcurrencyScenarios:
    """Comprehensive concurrency stress tests."""

    def test_concurrent_enrollment_attempts_are_idempotent(self, seeded_concurrency_env):
        """Scenario 4: Concurrent enrollment requests for the same student must not raise IntegrityError."""
        progress_repo = seeded_concurrency_env["progress_repo"]
        course_id = seeded_concurrency_env["course_id"]
        student_id = 501
        thread_count = 10

        errors = []

        def worker():
            try:
                progress_repo.enroll_student(student_id=student_id, course_id=course_id)
            except Exception as e:
                errors.append(e)

        with concurrent.futures.ThreadPoolExecutor(max_workers=thread_count) as executor:
            futures = [executor.submit(worker) for _ in range(thread_count)]
            concurrent.futures.wait(futures)

        assert not errors, f"Concurrent enrollments raised errors: {errors}"

        # Verify exactly one enrollment record exists
        session_factory = seeded_concurrency_env["session_factory"]
        with session_factory() as session:
            count = (
                session.query(EnrollmentModel)
                .filter_by(student_id=student_id, course_id=course_id)
                .count()
            )
            assert count == 1, f"Expected exactly 1 enrollment record, found {count}"

    def test_multiple_independent_students_submitting_concurrently(self, seeded_concurrency_env):
        """Scenario 1: Multiple distinct students submitting attempts simultaneously."""
        service = seeded_concurrency_env["service"]
        progress_repo = seeded_concurrency_env["progress_repo"]
        quiz = seeded_concurrency_env["quiz"]
        questions = seeded_concurrency_env["questions"]
        course_id = seeded_concurrency_env["course_id"]
        session_factory = seeded_concurrency_env["session_factory"]

        num_students = 10
        student_ids = [1000 + i for i in range(num_students)]

        # Pre-enroll all students
        for sid in student_ids:
            progress_repo.enroll_student(student_id=sid, course_id=course_id)

        # Build valid submission: Q1 correct, Q2 correct, Q3 incorrect
        payload = QuizAttemptSubmitRequest(
            answers=[
                AnswerSubmissionItem(question_id=questions[0].id, selected_option_index=questions[0].correct_option_index),
                AnswerSubmissionItem(question_id=questions[1].id, selected_option_index=questions[1].correct_option_index),
                AnswerSubmissionItem(question_id=questions[2].id, selected_option_index=0),  # incorrect (correct is 2)
            ]
        )

        results = {}
        errors = {}

        def submit_worker(sid):
            try:
                res = service.submit_quiz_attempt(quiz_id=quiz.id, student_id=sid, payload=payload)
                results[sid] = res
            except Exception as e:
                errors[sid] = e

        with concurrent.futures.ThreadPoolExecutor(max_workers=num_students) as executor:
            futures = [executor.submit(submit_worker, sid) for sid in student_ids]
            concurrent.futures.wait(futures)

        assert not errors, f"Submissions encountered concurrent errors: {errors}"
        assert len(results) == num_students

        # Database Integrity Assertions
        with session_factory() as session:
            # 1. Total Attempts
            attempt_count = session.query(AttemptModel).filter_by(quiz_id=quiz.id).count()
            assert attempt_count == num_students, f"Expected {num_students} attempts, found {attempt_count}"

            # 2. Total Answer Records: num_students * 3
            answer_count = session.query(AttemptAnswerModel).count()
            assert answer_count == num_students * 3

            # 3. Total Adaptive Responses: num_students * 3
            adaptive_count = session.query(StudentTopicResponseModel).count()
            assert adaptive_count == num_students * 3

            # 4. Question Stats Aggregation Accuracy (FR-24)
            q1_stats = session.query(QuestionStatsModel).filter_by(course_id=course_id, question_id=questions[0].id).first()
            assert q1_stats is not None
            assert q1_stats.times_answered == num_students
            assert q1_stats.correct_count == num_students

            q3_stats = session.query(QuestionStatsModel).filter_by(course_id=course_id, question_id=questions[2].id).first()
            assert q3_stats is not None
            assert q3_stats.times_answered == num_students
            assert q3_stats.correct_count == 0  # all students submitted incorrect for Q3

    def test_concurrent_updates_to_uninitialized_question_stats(self, seeded_concurrency_env):
        """Scenario 5: First-time concurrent submissions creating QuestionStatsModel rows."""
        service = seeded_concurrency_env["service"]
        progress_repo = seeded_concurrency_env["progress_repo"]
        quiz = seeded_concurrency_env["quiz"]
        questions = seeded_concurrency_env["questions"]
        course_id = seeded_concurrency_env["course_id"]
        session_factory = seeded_concurrency_env["session_factory"]

        # Ensure question stats table is completely empty
        with session_factory() as session:
            session.query(QuestionStatsModel).delete()
            session.commit()

        num_students = 6
        student_ids = [2000 + i for i in range(num_students)]
        for sid in student_ids:
            progress_repo.enroll_student(student_id=sid, course_id=course_id)

        payload = QuizAttemptSubmitRequest(
            answers=[
                AnswerSubmissionItem(question_id=questions[0].id, selected_option_index=questions[0].correct_option_index),
            ]
        )

        errors = {}
        def submit_worker(sid):
            try:
                service.submit_quiz_attempt(quiz_id=quiz.id, student_id=sid, payload=payload)
            except Exception as e:
                errors[sid] = e

        with concurrent.futures.ThreadPoolExecutor(max_workers=num_students) as executor:
            futures = [executor.submit(submit_worker, sid) for sid in student_ids]
            concurrent.futures.wait(futures)

        assert not errors, f"First-time concurrent question stats creation failed: {errors}"

        with session_factory() as session:
            stats = session.query(QuestionStatsModel).filter_by(course_id=course_id, question_id=questions[0].id).all()
            assert len(stats) == 1, f"Expected exactly 1 QuestionStatsModel row, found {len(stats)}"
            assert stats[0].times_answered == num_students

    def test_rapid_simultaneous_submissions_by_same_student(self, seeded_concurrency_env):
        """Scenario 2 & 3: Simultaneous double-click submissions by the same student."""
        service = seeded_concurrency_env["service"]
        progress_repo = seeded_concurrency_env["progress_repo"]
        quiz = seeded_concurrency_env["quiz"]
        questions = seeded_concurrency_env["questions"]
        course_id = seeded_concurrency_env["course_id"]
        session_factory = seeded_concurrency_env["session_factory"]

        student_id = 777
        progress_repo.enroll_student(student_id=student_id, course_id=course_id)

        payload = QuizAttemptSubmitRequest(
            answers=[
                AnswerSubmissionItem(question_id=questions[0].id, selected_option_index=questions[0].correct_option_index),
                AnswerSubmissionItem(question_id=questions[1].id, selected_option_index=questions[1].correct_option_index),
            ]
        )

        num_concurrent = 4
        errors = []
        results = []

        def worker():
            try:
                res = service.submit_quiz_attempt(quiz_id=quiz.id, student_id=student_id, payload=payload)
                results.append(res)
            except Exception as e:
                errors.append(e)

        with concurrent.futures.ThreadPoolExecutor(max_workers=num_concurrent) as executor:
            futures = [executor.submit(worker) for _ in range(num_concurrent)]
            concurrent.futures.wait(futures)

        assert not errors, f"Rapid same-student submissions raised errors: {errors}"
        assert len(results) == num_concurrent

        # Each attempt has unique attempt_id
        attempt_ids = [r.attempt_id for r in results]
        assert len(set(attempt_ids)) == num_concurrent

        with session_factory() as session:
            attempts = session.query(AttemptModel).filter_by(student_id=student_id, quiz_id=quiz.id).all()
            assert len(attempts) == num_concurrent

    def test_mixed_concurrent_workload_database_integrity(self, seeded_concurrency_env):
        """Scenario 6: Simultaneous mixed writes (submissions, enrollments, settings updates)."""
        service = seeded_concurrency_env["service"]
        progress_repo = seeded_concurrency_env["progress_repo"]
        adaptive_repo = seeded_concurrency_env["adaptive_repo"]
        quiz = seeded_concurrency_env["quiz"]
        questions = seeded_concurrency_env["questions"]
        course_id = seeded_concurrency_env["course_id"]
        engine = seeded_concurrency_env["engine"]

        # Pre-enroll 5 students
        for sid in range(3001, 3006):
            progress_repo.enroll_student(student_id=sid, course_id=course_id)

        errors = []

        def submission_task(sid):
            try:
                payload = QuizAttemptSubmitRequest(
                    answers=[
                        AnswerSubmissionItem(question_id=questions[0].id, selected_option_index=questions[0].correct_option_index),
                    ]
                )
                service.submit_quiz_attempt(quiz_id=quiz.id, student_id=sid, payload=payload)
            except Exception as e:
                errors.append(("submission", sid, e))

        def enrollment_task(sid):
            try:
                progress_repo.enroll_student(student_id=sid, course_id=course_id)
            except Exception as e:
                errors.append(("enrollment", sid, e))

        def settings_task(w_size):
            try:
                current_params = adaptive_repo.get_course_settings(course_id)
                new_params = dataclasses.replace(current_params, window_size=w_size)
                adaptive_repo.save_course_settings(course_id, new_params)
            except Exception as e:
                errors.append(("settings", w_size, e))

        with concurrent.futures.ThreadPoolExecutor(max_workers=12) as executor:
            tasks = []
            for sid in range(3001, 3006):
                tasks.append(executor.submit(submission_task, sid))
            for sid in range(3006, 3011):
                tasks.append(executor.submit(enrollment_task, sid))
            for w in [5, 6, 7, 8]:
                tasks.append(executor.submit(settings_task, w))

            concurrent.futures.wait(tasks)

        assert not errors, f"Mixed workload had errors: {errors}"

        # SQLite integrity check
        with engine.connect() as conn:
            result = conn.execute(text("PRAGMA integrity_check;")).fetchall()
            assert result == [("ok",)], f"Database corruption detected: {result}"
