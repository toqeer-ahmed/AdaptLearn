"""Application service for adaptive learning coordination (AdaptLearn M3).

Architecture & Layering:
Service -> Repository (for persistence)
Service -> Engine (pure domain calculations)

This module coordinates business rules, orchestrates the engine, and maps
domain results to API schema contracts. It contains ZERO web router or SQL logic.
"""

import logging
from dataclasses import replace

from app.engine.mastery_calculator import (
    MasteryCalculator,
    MasteryParameters,
    ResponseRecord,
)
from app.engine.mastery_policy import InvalidPolicyConfiguration, MasteryPolicy
from app.engine.recommendation_strategy import (
    RecommendationStrategyCreator,
    TopicRecommendationInput,
    get_strategy_creator,
)
from app.repositories.adaptive_repository import (
    AdaptiveRepository,
    get_adaptive_repository,
)
from app.repositories.progress_repository import (
    ProgressRepository,
    get_progress_repository,
)
from app.schemas.adaptive import (
    AdaptiveSettingsResponse,
    AdaptiveSettingsUpdate,
    AttemptMasteryRecalculateRequest,
    AttemptMasteryRecalculateResponse,
    RecommendationListResponse,
    TopicMasteryItem,
    TopicRecommendationResponse,
)

logger = logging.getLogger(__name__)


class AdaptiveService:
    """Service orchestrating adaptive parameter management, mastery updates, and recommendations."""

    def __init__(
        self,
        repository: AdaptiveRepository | None = None,
        strategy_creator: RecommendationStrategyCreator | None = None,
        progress_repo: ProgressRepository | None = None,
    ) -> None:
        self.repository = repository or get_adaptive_repository()
        self.strategy_creator = strategy_creator
        self.progress_repo = progress_repo or get_progress_repository()

    def authorize_instructor_course_access(self, instructor_id: int, course_id: int) -> None:
        """Enforce that an instructor owns the course (NFR-06).

        Raises PermissionError carrying the client-facing message when access is denied.
        """
        if not self.progress_repo.is_course_owner(course_id=course_id, instructor_id=instructor_id):
            raise PermissionError(
                f"Access forbidden: instructor {instructor_id} does not own course {course_id}"
            )

    def authorize_recommendations_view(self, viewer_id: int, viewer_role: str, course_id: int) -> None:
        """Enforce who may read a course's recommendations (FR-18, NFR-05).

        Students must be enrolled; instructors must own the course.
        Raises PermissionError carrying the client-facing message when access is denied.
        """
        if viewer_role == "student":
            if not self.progress_repo.is_student_enrolled(student_id=viewer_id, course_id=course_id):
                raise PermissionError(
                    f"Access forbidden: student {viewer_id} is not enrolled in course {course_id}"
                )
        elif viewer_role == "instructor":
            self.authorize_instructor_course_access(instructor_id=viewer_id, course_id=course_id)
        else:
            raise PermissionError("Forbidden: Unauthorized role")

    def get_recommendations_for_viewer(
        self,
        viewer_id: int,
        viewer_role: str,
        course_id: int,
        limit: int | None = None,
    ) -> RecommendationListResponse:
        """Authorize the viewer, then return recommendations (FR-18, FR-19).

        Students receive their own recommendations; instructors receive the course-level set.
        """
        self.authorize_recommendations_view(
            viewer_id=viewer_id, viewer_role=viewer_role, course_id=course_id
        )
        if viewer_role == "student":
            return self.get_recommendations(course_id=course_id, student_id=viewer_id, limit=limit)
        return self.get_recommendations(course_id=course_id, limit=limit)

    def get_course_settings(self, course_id: int) -> AdaptiveSettingsResponse:
        """Retrieve current adaptive parameters for a course (FR-20)."""
        params = self.repository.get_course_settings(course_id)
        return AdaptiveSettingsResponse(
            course_id=course_id,
            window_size=params.window_size,
            easy_weight=params.easy_weight,
            medium_weight=params.medium_weight,
            hard_weight=params.hard_weight,
            weak_threshold=params.weak_threshold,
            proficient_threshold=params.proficient_threshold,
            min_responses=params.min_responses,
        )

    def update_course_settings(
        self, course_id: int, update: AdaptiveSettingsUpdate
    ) -> AdaptiveSettingsResponse:
        """Update configurable adaptive parameters for a course (FR-20)."""
        current = self.repository.get_course_settings(course_id)

        # Merge updates with current parameters
        new_window = update.window_size if update.window_size is not None else current.window_size
        new_easy = update.easy_weight if update.easy_weight is not None else current.easy_weight
        new_med = update.medium_weight if update.medium_weight is not None else current.medium_weight
        new_hard = update.hard_weight if update.hard_weight is not None else current.hard_weight
        new_weak = update.weak_threshold if update.weak_threshold is not None else current.weak_threshold
        new_prof = (
            update.proficient_threshold
            if update.proficient_threshold is not None
            else current.proficient_threshold
        )
        new_min_resp = (
            update.min_responses if update.min_responses is not None else current.min_responses
        )

        # Validate domain threshold constraints
        if new_weak >= new_prof:
            raise InvalidPolicyConfiguration(
                f"weak_threshold ({new_weak}) must be strictly less than "
                f"proficient_threshold ({new_prof})"
            )

        # Validate by instantiating policy (ensures parameters are mathematically sound)
        MasteryPolicy(
            weak_threshold=new_weak,
            proficient_threshold=new_prof,
            min_responses=new_min_resp,
        )

        new_params = MasteryParameters(
            window_size=new_window,
            easy_weight=new_easy,
            medium_weight=new_med,
            hard_weight=new_hard,
            weak_threshold=new_weak,
            proficient_threshold=new_prof,
            min_responses=new_min_resp,
        )

        saved = self.repository.save_course_settings(course_id, new_params)
        logger.info(
            "Updated adaptive parameters for course %s: window=%s, weak=%.2f, proficient=%.2f",
            course_id,
            saved.window_size,
            saved.weak_threshold,
            saved.proficient_threshold,
        )
        return AdaptiveSettingsResponse(
            course_id=course_id,
            window_size=saved.window_size,
            easy_weight=saved.easy_weight,
            medium_weight=saved.medium_weight,
            hard_weight=saved.hard_weight,
            weak_threshold=saved.weak_threshold,
            proficient_threshold=saved.proficient_threshold,
            min_responses=saved.min_responses,
        )

    def get_recommendations(
        self,
        course_id: int,
        student_id: int | None = None,
        limit: int | None = None,
        strategy_name: str = "rule_based",
    ) -> RecommendationListResponse:
        """Generate ordered topic recommendations for a course (FR-18, FR-19).

        With a student_id, each topic carries that student's own mastery (DEF-FND-006).
        Without one (the instructor view), the course-level topic list is used.
        """
        topics: list[TopicRecommendationInput] = self.repository.get_course_topics(course_id)
        if student_id is not None:
            topics = self._with_student_mastery(course_id, student_id, topics)
        prereqs = self.repository.get_course_prerequisites(course_id)

        creator = self.strategy_creator or get_strategy_creator(strategy_name)
        recommendations = creator.recommend(
            topics=topics,
            prerequisites=prereqs,
            max_recommendations=limit,
        )

        rec_responses = [
            TopicRecommendationResponse(
                topic_id=r.topic_id,
                topic_name=r.name,
                mastery_level=r.mastery_level,
                score=r.score,
                rationale=r.rationale,
            )
            for r in recommendations
        ]

        return RecommendationListResponse(
            course_id=course_id,
            recommendations=rec_responses,
            total_recommended=len(rec_responses),
        )

    def _with_student_mastery(
        self,
        course_id: int,
        student_id: int,
        topics: list[TopicRecommendationInput],
    ) -> list[TopicRecommendationInput]:
        """Return copies of the topics carrying this student's mastery score and level."""
        calculator = MasteryCalculator.from_parameters(self.repository.get_course_settings(course_id))
        personalized = []
        for topic in topics:
            result = calculator.calculate_mastery(
                self.repository.get_student_topic_responses(student_id, topic.topic_id)
            )
            personalized.append(replace(topic, mastery_level=result.level, score=result.score))
        return personalized

    def recalculate_attempt_mastery(
        self, request: AttemptMasteryRecalculateRequest
    ) -> AttemptMasteryRecalculateResponse:
        """Recalculate mastery across all affected topics following a quiz submission (FR-16)."""
        logger.info(
            "Recalculating mastery for student %s in course %s (%d new response(s))",
            request.student_id,
            request.course_id,
            len(request.responses),
        )
        course_params = self.repository.get_course_settings(request.course_id)
        calculator = MasteryCalculator.from_parameters(course_params)

        # Pre-validate and construct all records before persisting (ensures atomic update / defense-in-depth)
        records_to_append: list[tuple[int, ResponseRecord]] = []
        for item in request.responses:
            raw_diff = item.difficulty
            if not isinstance(raw_diff, str) or not raw_diff.strip():
                raise ValueError("Difficulty must be a non-empty string.")
            normalized_diff = raw_diff.strip().capitalize()
            if normalized_diff not in {"Easy", "Medium", "Hard"}:
                raise ValueError(
                    f"Invalid difficulty: '{raw_diff}'. Must be one of ['Easy', 'Medium', 'Hard']."
                )
            record = ResponseRecord(
                is_correct=item.is_correct,
                difficulty=normalized_diff,
                topic_id=item.topic_id,
            )
            records_to_append.append((item.topic_id, record))

        # Append new responses to repository history only after all items are validated
        for topic_id, record in records_to_append:
            self.repository.append_student_response(
                student_id=request.student_id,
                topic_id=topic_id,
                record=record,
            )

        # Unique topic IDs in the attempt
        affected_topic_ids = sorted({item.topic_id for item in request.responses})
        updated_topics: list[TopicMasteryItem] = []

        for topic_id in affected_topic_ids:
            all_responses = self.repository.get_student_topic_responses(
                student_id=request.student_id,
                topic_id=topic_id,
            )
            result = calculator.calculate_mastery(all_responses)
            updated_topics.append(
                TopicMasteryItem(
                    topic_id=topic_id,
                    score=result.score,
                    level=result.level,
                    response_count=result.response_count,
                )
            )

        return AttemptMasteryRecalculateResponse(
            student_id=request.student_id,
            course_id=request.course_id,
            updated_topics=updated_topics,
        )


def get_adaptive_service() -> AdaptiveService:
    """FastAPI dependency provider for AdaptiveService."""
    return AdaptiveService()

