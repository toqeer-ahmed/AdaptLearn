"""Application service for Quiz & Assessment Engine coordination (AdaptLearn M2).

Architecture & Layering:
Router -> Service -> Repository -> Database / ORM

Requirements Traceability:
- FR-08: MCQ question bank authoring and configuration.
- FR-09: Soft-delete enforcement on answered questions.
- FR-10: Quiz creation, question ordering, and publication.
- FR-11: Student-safe quiz retrieval omitting correct answers.
- FR-12: On-demand topic practice quiz assembly.
- FR-13: Single-transaction automated grading and attempt processing.
- FR-14: Detailed attempt results with score breakdown and feedback.
- NFR-05: Server-side RBAC verifying course ownership and student enrollment.
- NFR-06: Student privacy isolation.
- NFR-08: Transactional atomicity (attempt + answers + stats + adaptive updates).
- NFR-10: Deterministic scoring and calculation.
"""

import logging
from datetime import datetime, timezone
from typing import Any

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.models.adaptive import StudentTopicResponseModel
from app.models.course import TopicModel
from app.models.progress import AttemptModel, QuestionStatsModel
from app.models.quiz import AttemptAnswerModel, QuestionModel
from app.repositories.adaptive_repository import AdaptiveRepository, get_adaptive_repository
from app.repositories.progress_repository import (
    ProgressRepository,
    get_progress_repository,
)
from app.repositories.quiz_repository import (
    QuestionRecord,
    QuestionRecordInput,
    QuizRecord,
    QuizRecordInput,
    QuizRepository,
    get_quiz_repository,
)
from app.schemas.quiz import (
    AttemptResultResponse,
    GradedAnswerResponse,
    PracticeQuizRequest,
    QuestionCreate,
    QuestionResponse,
    QuestionStudentSafe,
    QuestionUpdate,
    QuizAttemptSubmitRequest,
    QuizCreate,
    QuizResponse,
    QuizStudentSafeResponse,
    QuizSummaryResponse,
    TopicScoreBreakdown,
)

logger = logging.getLogger(__name__)


class QuizService:
    """Service orchestrating question bank management, quizzes, and atomic grading."""

    def __init__(
        self,
        quiz_repository: QuizRepository | None = None,
        progress_repository: ProgressRepository | None = None,
        adaptive_repository: AdaptiveRepository | None = None,
        session_factory: Any | None = None,
    ) -> None:
        self.quiz_repo = quiz_repository or get_quiz_repository()
        self.progress_repo = progress_repository or get_progress_repository()
        self.adaptive_repo = adaptive_repository or get_adaptive_repository()
        self.session_factory = session_factory or SessionLocal

    # -------------------------------------------------------------------------
    # Question Bank Management (FR-08, FR-09)
    # -------------------------------------------------------------------------

    def create_question(
        self,
        course_id: int,
        payload: QuestionCreate,
        instructor_id: int,
        topic_id: int | None = None,
    ) -> QuestionResponse:
        """Create a question in a course question bank (FR-08, NFR-05)."""
        self._require_course_owner(course_id, instructor_id)

        target_topic_id = getattr(payload, "topic_id", None) or topic_id or 1
        with self.session_factory() as session:
            canonical_topics = session.query(TopicModel).filter_by(course_id=course_id).all()
            if canonical_topics:
                valid_ids = {t.id for t in canonical_topics if t.is_active}
                if target_topic_id not in valid_ids:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail=(
                            f"Topic ID {target_topic_id} is not a valid active topic for course {course_id}. "
                            f"Valid topic IDs: {sorted(valid_ids)}"
                        ),
                    )

        record_input = QuestionRecordInput(
            course_id=course_id,
            topic_id=target_topic_id,
            statement=payload.statement,
            options=payload.options,
            correct_option_index=payload.correct_option_index,
            difficulty=payload.difficulty,
            explanation=payload.explanation,
        )
        saved = self.quiz_repo.create_question(record_input)
        return self._to_question_response(saved)

    def update_question(
        self,
        question_id: int,
        payload: QuestionUpdate,
        instructor_id: int,
    ) -> QuestionResponse:
        """Update an existing question (FR-08)."""
        existing = self.quiz_repo.get_question_by_id(question_id)
        if existing is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Question with ID {question_id} not found",
            )
        self._require_course_owner(existing.course_id, instructor_id)

        updated = self.quiz_repo.update_question(
            question_id=question_id,
            statement=payload.statement,
            options=payload.options,
            correct_option_index=payload.correct_option_index,
            difficulty=payload.difficulty,
            explanation=payload.explanation,
            is_active=payload.is_active,
        )
        if updated is None:
            raise HTTPException(status_code=404, detail="Question update failed")
        return self._to_question_response(updated)

    def delete_question(self, question_id: int, instructor_id: int) -> dict[str, Any]:
        """Delete or soft-delete a question based on attempt history (FR-09)."""
        existing = self.quiz_repo.get_question_by_id(question_id)
        if existing is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Question with ID {question_id} not found",
            )
        self._require_course_owner(existing.course_id, instructor_id)

        was_soft_deleted = self.quiz_repo.delete_question(question_id)
        if was_soft_deleted:
            return {
                "deleted": False,
                "soft_deleted": True,
                "is_active": False,
                "message": "Question deactivated due to existing student attempt history (FR-09).",
            }
        return {
            "deleted": True,
            "soft_deleted": False,
            "message": "Question permanently deleted.",
        }

    def get_question(self, question_id: int, user_id: int, role: str) -> QuestionResponse:
        """Retrieve full question details (Instructors only)."""
        q = self.quiz_repo.get_question_by_id(question_id)
        if q is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Question with ID {question_id} not found",
            )
        if role.lower() == "instructor":
            self._require_course_owner(q.course_id, user_id)
        else:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Full question details are restricted to course instructors.",
            )
        return self._to_question_response(q)

    def list_course_questions(
        self,
        course_id: int,
        topic_id: int | None = None,
        instructor_id: int = 1,
    ) -> list[QuestionResponse]:
        """List questions for a course question bank."""
        self._require_course_owner(course_id, instructor_id)
        questions = self.quiz_repo.get_course_questions(
            course_id=course_id, topic_id=topic_id, active_only=False
        )
        return [self._to_question_response(q) for q in questions]

    # -------------------------------------------------------------------------
    # Quiz Creation, Publishing & Presentation (FR-10, FR-11, FR-12)
    # -------------------------------------------------------------------------

    def create_quiz(
        self,
        course_id: int,
        payload: QuizCreate,
        instructor_id: int,
    ) -> QuizResponse:
        """Create a quiz with ordered question sequence (FR-10)."""
        self._require_course_owner(course_id, instructor_id)

        # Validate that all question IDs exist, belong to this course, and are active (FND-05)
        for qid in payload.question_ids:
            q = self.quiz_repo.get_question_by_id(qid)
            if q is None:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Question with ID {qid} does not exist",
                )
            if q.course_id != course_id:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Question with ID {qid} does not belong to course {course_id}",
                )
            if not q.is_active:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Question with ID {qid} is inactive or soft-deleted",
                )

        quiz_input = QuizRecordInput(
            course_id=course_id,
            title=payload.title,
            description=payload.description,
            topic_id=payload.topic_id,
            question_ids=payload.question_ids,
            is_published=payload.is_published,
            is_practice=payload.is_practice,
        )
        saved = self.quiz_repo.create_quiz(quiz_input)
        logger.info(
            "Quiz %s created for course %s by instructor %s", saved.id, course_id, instructor_id
        )
        return self._to_quiz_response(saved)

    def publish_quiz(
        self,
        quiz_id: int,
        is_published: bool,
        instructor_id: int,
    ) -> QuizResponse:
        """Toggle quiz publication status (FR-10)."""
        existing = self.quiz_repo.get_quiz_by_id(quiz_id)
        if existing is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Quiz with ID {quiz_id} not found",
            )
        self._require_course_owner(existing.course_id, instructor_id)

        if is_published and not existing.questions:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot publish a quiz with zero questions.",
            )

        updated = self.quiz_repo.set_quiz_published(quiz_id, is_published=is_published)
        if updated is None:
            raise HTTPException(status_code=404, detail="Quiz not found")
        return self._to_quiz_response(updated)

    def get_quiz_for_taking(
        self,
        quiz_id: int,
        student_id: int,
    ) -> QuizStudentSafeResponse:
        """Retrieve student-safe quiz for assessment taking (FR-11)."""
        quiz = self.quiz_repo.get_quiz_by_id(quiz_id)
        if quiz is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Quiz with ID {quiz_id} not found",
            )
        if not quiz.is_published:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Quiz is currently unpublished and unavailable to students.",
            )
        self._require_student_enrollment(quiz.course_id, student_id)

        safe_questions = [
            QuestionStudentSafe(
                id=q.id,
                statement=q.statement,
                options=q.options,
            )
            for q in quiz.questions
            if q.is_active
        ]

        return QuizStudentSafeResponse(
            id=quiz.id,
            course_id=quiz.course_id,
            title=quiz.title,
            description=quiz.description,
            topic_id=quiz.topic_id,
            questions=safe_questions,
        )

    def list_course_quizzes(
        self,
        course_id: int,
        user_id: int,
        role: str,
    ) -> list[QuizSummaryResponse]:
        """List quizzes for a course, filtered by role and publication status."""
        is_instructor = role.lower() == "instructor"
        if is_instructor:
            self._require_course_owner(course_id, user_id)
            quizzes = self.quiz_repo.get_course_quizzes(course_id, published_only=False)
        else:
            self._require_student_enrollment(course_id, user_id)
            quizzes = self.quiz_repo.get_course_quizzes(course_id, published_only=True)

        return [
            QuizSummaryResponse(
                id=q.id,
                course_id=q.course_id,
                title=q.title,
                description=q.description,
                topic_id=q.topic_id,
                is_published=q.is_published,
                is_practice=q.is_practice,
                question_count=len(q.questions),
                created_at=q.created_at,
            )
            for q in quizzes
        ]

    def create_practice_quiz(
        self,
        course_id: int,
        payload: PracticeQuizRequest,
        student_id: int,
    ) -> QuizStudentSafeResponse:
        """Assemble an on-demand dynamic practice quiz from active topic questions (FR-12)."""
        self._require_student_enrollment(course_id, student_id)

        active_questions = self.quiz_repo.get_active_questions_by_topic(
            course_id=course_id, topic_id=payload.topic_id
        )
        if not active_questions:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"No active questions available for topic {payload.topic_id}.",
            )

        selected = active_questions[: payload.question_count]
        quiz_input = QuizRecordInput(
            course_id=course_id,
            title=f"Practice Quiz: Topic {payload.topic_id}",
            description="On-demand topic mastery practice session.",
            topic_id=payload.topic_id,
            question_ids=[q.id for q in selected],
            is_published=True,
            is_practice=True,
        )
        created_quiz = self.quiz_repo.create_quiz(quiz_input)

        safe_questions = [
            QuestionStudentSafe(id=q.id, statement=q.statement, options=q.options)
            for q in created_quiz.questions
        ]
        return QuizStudentSafeResponse(
            id=created_quiz.id,
            course_id=created_quiz.course_id,
            title=created_quiz.title,
            description=created_quiz.description,
            topic_id=created_quiz.topic_id,
            questions=safe_questions,
        )

    # -------------------------------------------------------------------------
    # Quiz Submission, Automated Grading & Atomic Transaction (FR-13, FR-14, NFR-08)
    # -------------------------------------------------------------------------

    def submit_quiz_attempt(
        self,
        quiz_id: int,
        student_id: int,
        payload: QuizAttemptSubmitRequest,
    ) -> AttemptResultResponse:
        """Evaluate answers, calculate scores, and persist all records atomically (FR-13, NFR-08)."""
        quiz = self._load_gradable_quiz(quiz_id, student_id)

        topic_stats = self._init_topic_stats(quiz)
        graded_answers, earned_points = self._grade_answers(quiz, quiz_id, payload, topic_stats)

        total_questions = len(quiz.questions)
        overall_score = round(earned_points / total_questions, 4) if total_questions > 0 else 0.0
        submitted_at_str = datetime.now(timezone.utc).isoformat()
        topic_scores = self._build_topic_scores(topic_stats)

        assigned_attempt_id = self._persist_attempt(
            quiz=quiz,
            quiz_id=quiz_id,
            student_id=student_id,
            overall_score=overall_score,
            total_questions=total_questions,
            submitted_at_str=submitted_at_str,
            graded_answers=graded_answers,
        )

        return AttemptResultResponse(
            attempt_id=assigned_attempt_id,
            quiz_id=quiz.id,
            quiz_title=quiz.title,
            score=overall_score,
            total_questions=total_questions,
            correct_answers=int(earned_points),
            submitted_at=submitted_at_str,
            topic_scores=topic_scores,
            answers=graded_answers,
        )

    def _load_gradable_quiz(self, quiz_id: int, student_id: int) -> QuizRecord:
        """Return the quiz if the student may attempt it (404, 400 or 403 otherwise)."""
        quiz = self.quiz_repo.get_quiz_by_id(quiz_id)
        if quiz is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Quiz with ID {quiz_id} not found",
            )
        if not quiz.is_published:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot submit attempt for an unpublished quiz.",
            )
        self._require_student_enrollment(quiz.course_id, student_id)
        if not quiz.questions:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Quiz contains zero questions.",
            )
        return quiz

    @staticmethod
    def _init_topic_stats(quiz: QuizRecord) -> dict[int, dict[str, int]]:
        """Count total questions per topic so every topic on the quiz gets a breakdown row."""
        topic_stats: dict[int, dict[str, int]] = {}
        for q in quiz.questions:
            if q.topic_id not in topic_stats:
                topic_stats[q.topic_id] = {"correct": 0, "total": 0}
            topic_stats[q.topic_id]["total"] += 1
        return topic_stats

    @staticmethod
    def _grade_answers(
        quiz: QuizRecord,
        quiz_id: int,
        payload: QuizAttemptSubmitRequest,
        topic_stats: dict[int, dict[str, int]],
    ) -> tuple[list[GradedAnswerResponse], float]:
        """Validate and mark each submitted answer. Adds to topic_stats["correct"] in place."""
        quiz_question_map = {q.id: q for q in quiz.questions}
        graded_answers: list[GradedAnswerResponse] = []
        earned_points: float = 0.0

        seen_question_ids: set[int] = set()
        for item in payload.answers:
            if item.question_id in seen_question_ids:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Duplicate submission for question ID {item.question_id}.",
                )
            seen_question_ids.add(item.question_id)

            if item.question_id not in quiz_question_map:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Question ID {item.question_id} does not belong to quiz {quiz_id}.",
                )
            q = quiz_question_map[item.question_id]

            if not (0 <= item.selected_option_index < len(q.options)):
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail=f"Selected option index {item.selected_option_index} out of bounds for question {q.id}.",
                )

            is_correct = item.selected_option_index == q.correct_option_index
            if is_correct:
                earned_points += 1.0
                topic_stats[q.topic_id]["correct"] += 1

            graded_answers.append(
                GradedAnswerResponse(
                    question_id=q.id,
                    statement=q.statement,
                    options=q.options,
                    selected_option_index=item.selected_option_index,
                    correct_option_index=q.correct_option_index,
                    is_correct=is_correct,
                    explanation=q.explanation,
                    topic_id=q.topic_id,
                    difficulty=q.difficulty,
                )
            )

        return graded_answers, earned_points

    @staticmethod
    def _build_topic_scores(
        topic_stats: dict[int, dict[str, int]],
    ) -> list[TopicScoreBreakdown]:
        """Turn per-topic counts into score rows, sorted by topic ID."""
        return [
            TopicScoreBreakdown(
                topic_id=tid,
                topic_score=round(counts["correct"] / counts["total"], 4)
                if counts["total"] > 0
                else 0.0,
                correct_count=counts["correct"],
                total_questions=counts["total"],
            )
            for tid, counts in sorted(topic_stats.items())
        ]

    def _persist_attempt(
        self,
        quiz: QuizRecord,
        quiz_id: int,
        student_id: int,
        overall_score: float,
        total_questions: int,
        submitted_at_str: str,
        graded_answers: list[GradedAnswerResponse],
    ) -> int:
        """Write all attempt records in one transaction and return the new attempt ID."""
        # ---------------------------------------------------------------------
        # EXECUTE SINGLE ATOMIC TRANSACTION (NFR-08)
        # ---------------------------------------------------------------------
        with self.session_factory() as session:
            try:
                assigned_attempt_id = self._add_attempt_summary(
                    session, quiz, student_id, overall_score, total_questions, submitted_at_str
                )
                self._add_attempt_answers(session, assigned_attempt_id, graded_answers)
                self._update_question_stats(session, quiz.course_id, graded_answers)
                self._record_adaptive_responses(session, student_id, graded_answers)

                session.commit()
                logger.info(
                    "Quiz attempt %s submitted for student %s on quiz %s (score=%.2f%%)",
                    assigned_attempt_id,
                    student_id,
                    quiz_id,
                    overall_score * 100,
                )

            except Exception as exc:
                session.rollback()
                logger.error(
                    "Atomic quiz submission failed for student %s on quiz %s: %s",
                    student_id,
                    quiz_id,
                    exc,
                )
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail=f"Atomic quiz submission transaction failed: {exc!s}",
                ) from exc

        return assigned_attempt_id

    @staticmethod
    def _add_attempt_summary(
        session: Session,
        quiz: QuizRecord,
        student_id: int,
        overall_score: float,
        total_questions: int,
        submitted_at_str: str,
    ) -> int:
        """Step 1: persist the attempt summary and return its generated ID."""
        attempt_row = AttemptModel(
            student_id=student_id,
            course_id=quiz.course_id,
            quiz_id=quiz.id,
            quiz_title=quiz.title,
            score=overall_score,
            total_questions=total_questions,
            submitted_at=submitted_at_str,
        )
        session.add(attempt_row)
        session.flush()
        return attempt_row.attempt_id

    @staticmethod
    def _add_attempt_answers(
        session: Session,
        attempt_id: int,
        graded_answers: list[GradedAnswerResponse],
    ) -> None:
        """Step 2: persist one attempt-answer row per graded answer."""
        for ans in graded_answers:
            ans_row = AttemptAnswerModel(
                attempt_id=attempt_id,
                question_id=ans.question_id,
                selected_option_index=ans.selected_option_index,
                is_correct=ans.is_correct,
                topic_id=ans.topic_id,
                difficulty_at_attempt=ans.difficulty,
            )
            session.add(ans_row)

    @staticmethod
    def _update_question_stats(
        session: Session,
        course_id: int,
        graded_answers: list[GradedAnswerResponse],
    ) -> None:
        """Step 3 (FR-24): bump course question stats, creating the row on first answer."""
        for ans in graded_answers:
            stat_row = (
                session.query(QuestionStatsModel)
                .filter_by(course_id=course_id, question_id=ans.question_id)
                .first()
            )
            normalized_diff = ans.difficulty.strip().capitalize()
            if not stat_row:
                topic_row = session.query(TopicModel).filter_by(id=ans.topic_id).first()
                topic_display_name = topic_row.title if topic_row else f"Topic {ans.topic_id}"
                stat_row = QuestionStatsModel(
                    course_id=course_id,
                    question_id=ans.question_id,
                    question_text=ans.statement,
                    topic_id=ans.topic_id,
                    topic_name=topic_display_name,
                    difficulty=normalized_diff,
                    times_answered=1,
                    correct_count=1 if ans.is_correct else 0,
                )
                session.add(stat_row)
            else:
                stat_row.times_answered += 1
                if ans.is_correct:
                    stat_row.correct_count += 1

    @staticmethod
    def _record_adaptive_responses(
        session: Session,
        student_id: int,
        graded_answers: list[GradedAnswerResponse],
    ) -> None:
        """Step 4 (FR-16): record one adaptive engine response per graded answer."""
        for ans in graded_answers:
            resp_row = StudentTopicResponseModel(
                student_id=student_id,
                topic_id=ans.topic_id,
                difficulty=ans.difficulty.strip().capitalize(),
                is_correct=ans.is_correct,
            )
            session.add(resp_row)

    def get_attempt_result(
        self,
        attempt_id: int,
        user_id: int,
        role: str,
    ) -> AttemptResultResponse:
        """Retrieve attempt results with privacy checks (FR-14, NFR-06)."""
        with self.session_factory() as session:
            attempt = session.query(AttemptModel).filter_by(attempt_id=attempt_id).first()
            if attempt is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Attempt with ID {attempt_id} not found",
                )

            # Privacy checks
            is_student_owner = role.lower() == "student" and attempt.student_id == user_id
            is_instructor_owner = (
                role.lower() == "instructor"
                and self.progress_repo.is_course_owner(attempt.course_id, user_id)
            )

            if not (is_student_owner or is_instructor_owner):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Access denied: you cannot view attempt results belonging to other students.",
                )

            # Query detailed answers
            answer_rows = (
                session.query(AttemptAnswerModel)
                .filter_by(attempt_id=attempt_id)
                .order_by(AttemptAnswerModel.id.asc())
                .all()
            )

            graded_answers: list[GradedAnswerResponse] = []
            topic_stats: dict[int, dict[str, int]] = {}

            for ar in answer_rows:
                q = session.query(QuestionModel).filter_by(id=ar.question_id).first()
                stmt = q.statement if q else "Question"
                opts = q.options if q else []
                correct_idx = q.correct_option_index if q else 0
                exp = q.explanation if q else None

                if ar.topic_id not in topic_stats:
                    topic_stats[ar.topic_id] = {"correct": 0, "total": 0}
                topic_stats[ar.topic_id]["total"] += 1
                if ar.is_correct:
                    topic_stats[ar.topic_id]["correct"] += 1

                graded_answers.append(
                    GradedAnswerResponse(
                        question_id=ar.question_id,
                        statement=stmt,
                        options=opts,
                        selected_option_index=ar.selected_option_index,
                        correct_option_index=correct_idx,
                        is_correct=ar.is_correct,
                        explanation=exp,
                        topic_id=ar.topic_id,
                        difficulty=ar.difficulty_at_attempt,
                    )
                )

            topic_scores = [
                TopicScoreBreakdown(
                    topic_id=tid,
                    topic_score=round(counts["correct"] / counts["total"], 4)
                    if counts["total"] > 0
                    else 0.0,
                    correct_count=counts["correct"],
                    total_questions=counts["total"],
                )
                for tid, counts in sorted(topic_stats.items())
            ]

            return AttemptResultResponse(
                attempt_id=attempt.attempt_id,
                quiz_id=attempt.quiz_id,
                quiz_title=attempt.quiz_title,
                score=attempt.score,
                total_questions=attempt.total_questions,
                correct_answers=sum(1 for a in graded_answers if a.is_correct),
                submitted_at=attempt.submitted_at,
                topic_scores=topic_scores,
                answers=graded_answers,
            )

    # -------------------------------------------------------------------------
    # Helper & Authorization Guards
    # -------------------------------------------------------------------------

    def _require_course_owner(self, course_id: int, instructor_id: int) -> None:
        """Assert instructor is owner of course, otherwise raise HTTP 403."""
        if not self.progress_repo.is_course_owner(course_id, instructor_id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Access forbidden: instructor {instructor_id} is not the owner of course {course_id}",
            )

    def _require_student_enrollment(self, course_id: int, student_id: int) -> None:
        """Assert student is enrolled in course, otherwise raise HTTP 403."""
        if not self.progress_repo.is_student_enrolled(student_id, course_id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Access forbidden: student {student_id} is not enrolled in course {course_id}",
            )

    @staticmethod
    def _to_question_response(q: QuestionRecord) -> QuestionResponse:
        return QuestionResponse(
            id=q.id,
            course_id=q.course_id,
            topic_id=q.topic_id,
            statement=q.statement,
            options=q.options,
            correct_option_index=q.correct_option_index,
            difficulty=q.difficulty,
            explanation=q.explanation,
            is_active=q.is_active,
            created_at=q.created_at,
        )

    @staticmethod
    def _to_quiz_response(q: QuizRecord) -> QuizResponse:
        return QuizResponse(
            id=q.id,
            course_id=q.course_id,
            title=q.title,
            description=q.description,
            topic_id=q.topic_id,
            is_published=q.is_published,
            is_practice=q.is_practice,
            questions=[QuizService._to_question_response(item) for item in q.questions],
            created_at=q.created_at,
        )


# Global singleton instance for dependency injection
_global_quiz_service: QuizService | None = None


def get_quiz_service() -> QuizService:
    """FastAPI dependency provider for QuizService."""
    global _global_quiz_service
    if _global_quiz_service is None:
        _global_quiz_service = QuizService()
    return _global_quiz_service
