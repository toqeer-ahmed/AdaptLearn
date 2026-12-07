"""Service layer for Module 4: Personalized Learning Paths (AdaptLearn M4).

Requirements Traceability:
- FR-18: Prerequisite-aware unlocking of topics in an ordered learning path.
- FR-19: Pedagogical recommendation tagging via M3 recommendation engine.
- FR-20: Cold-start starting points for students with no attempts.
- FR-25: Defensive validation and architectural contracts.
- Decision 4: 'Proficient' mastery level (>= 0.80) is the prerequisite-unlock threshold.
- Decision 5: Instructor can view ?student_id= for a specific student's path.
- NFR-06: Privacy -- a student can only view their own learning path.

Architecture: M4 is stateless. No new DB tables are created.
Data is sourced from:
  - CourseRepository (M1): topics, prerequisites, enrollment checks.
  - AdaptiveRepository (M3): response history, course settings.
  - MasteryCalculator (M3 engine): mastery scoring and classification.
  - RecommendationStrategyCreator (M3 engine): pedagogical recommendations.
"""

from typing import Any

from fastapi import HTTPException, status

from app.engine.mastery_calculator import MasteryCalculator
from app.engine.recommendation_strategy import (
    RecommendationStrategyCreator,
    TopicRecommendationInput,
    get_strategy_creator,
)
from app.repositories.adaptive_repository import (
    AdaptiveRepository,
    get_adaptive_repository,
)
from app.repositories.course_repository import (
    CourseRepository,
    get_course_repository,
)
from app.schemas.learning_path import LearningPathResponse, TopicPathItem

# Proficient level string -- must match MasteryCalculator output exactly
_PROFICIENT = "Proficient"


class LearningPathService:
    """Stateless service that computes a personalized, prerequisite-aware learning path.

    Two-phase algorithm:
      Phase 1 -- Syllabus traversal & prerequisite unlocking:
        For each topic (ordered by order_index ASC), a topic is unlocked only
        when ALL its prerequisite topics have mastery level == 'Proficient'.
      Phase 2 -- Pedagogical recommendation tagging (via M3 engine):
        Unlocked, non-Proficient topics are passed to RuleBasedRecommendationStrategy.
        The strategy assigns is_recommended=True and a rationale to selected topics.

    Authorization rules:
      - Student: must be enrolled in the course; can only view their own path.
      - Instructor: must own the course (instructor_id == current_user_id).
      - Instructor with ?student_id: allowed by Decision 5.
    """

    def __init__(
        self,
        course_repo: CourseRepository | None = None,
        adaptive_repo: AdaptiveRepository | None = None,
        strategy_creator: RecommendationStrategyCreator | None = None,
    ) -> None:
        self.course_repo = course_repo or get_course_repository()
        self.adaptive_repo = adaptive_repo or get_adaptive_repository()
        self.strategy_creator = strategy_creator or get_strategy_creator("rule_based")

    # =========================================================================
    # Main Public Method
    # =========================================================================

    def get_learning_path(
        self,
        course_id: int,
        student_id: int,
        current_user_id: int,
        current_user_role: str,
    ) -> LearningPathResponse:
        """Compute the personalized learning path for a student in a course.

        Args:
            course_id: ID of the course to generate the path for.
            student_id: The student whose mastery data is used.
            current_user_id: User ID of the authenticated requester.
            current_user_role: Role of the authenticated requester ('student' or 'instructor').

        Returns:
            LearningPathResponse with ordered TopicPathItem objects.

        Raises:
            HTTPException(404): Course not found.
            HTTPException(403): Authorization failure.
        """
        role = current_user_role.lower().strip()

        course = self._load_course_or_404(course_id)
        self._authorize_viewer(course, role, student_id, current_user_id, course_id)

        topics = self.course_repo.list_course_topics(course_id, active_only=True)
        if len(topics) == 0:
            return self._empty_path_response(course_id, student_id)

        mastery_map = self._compute_mastery(course_id, student_id, topics)
        prereq_map = self._collect_prerequisites(topics)
        unlock_map = self._evaluate_unlocks(topics, mastery_map, prereq_map)
        recommended_map = self._recommend(topics, mastery_map, prereq_map, unlock_map)

        return self._assemble_response(
            course_id, student_id, topics, mastery_map, prereq_map, unlock_map, recommended_map
        )

    # =========================================================================
    # Private Helpers
    # =========================================================================

    def _load_course_or_404(self, course_id: int) -> Any:
        """Return the course, or raise HTTP 404 when it does not exist."""
        course = self.course_repo.get_course_by_id(course_id)
        if course is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Course {course_id} not found",
            )
        return course

    def _authorize_viewer(
        self,
        course: Any,
        role: str,
        student_id: int,
        current_user_id: int,
        course_id: int,
    ) -> None:
        """Raise HTTP 403 unless the requester may view this student's path."""
        if role == "student":
            # Students can only view their own path (NFR-06)
            if student_id != current_user_id:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Forbidden: Students may only view their own learning path",
                )
            if not self.course_repo.is_student_enrolled(student_id, course_id):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Forbidden: You are not enrolled in this course",
                )
        elif role == "instructor":
            # Instructors must own the course
            if course.instructor_id != current_user_id:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Forbidden: You are not the instructor of this course",
                )
        else:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Forbidden: Unrecognized user role",
            )

    @staticmethod
    def _empty_path_response(course_id: int, student_id: int) -> LearningPathResponse:
        """Response for a course that has no active topics."""
        return LearningPathResponse(
            course_id=course_id,
            student_id=student_id,
            total_topics=0,
            unlocked_count=0,
            completed_count=0,
            completion_percentage=0.0,
            path=[],
        )

    def _compute_mastery(
        self, course_id: int, student_id: int, topics: list
    ) -> dict[int, tuple[float, str]]:
        """Map each topic_id to its (score, level) for this student."""
        params = self.adaptive_repo.get_course_settings(course_id)
        calculator = MasteryCalculator.from_parameters(params)
        mastery_map: dict[int, tuple[float, str]] = {}
        for topic in topics:
            responses = self.adaptive_repo.get_student_topic_responses(student_id, topic.id)
            result = calculator.calculate_mastery(responses)
            mastery_map[topic.id] = (result.score, result.level)
        return mastery_map

    def _collect_prerequisites(self, topics: list) -> dict[int, list[int]]:
        """Map each topic_id to its list of prerequisite topic IDs."""
        prereq_map: dict[int, list[int]] = {}
        for topic in topics:
            prereq_map[topic.id] = self.course_repo.get_prerequisites_for_topic(topic.id)
        return prereq_map

    def _evaluate_unlocks(
        self,
        topics: list,
        mastery_map: dict[int, tuple[float, str]],
        prereq_map: dict[int, list[int]],
    ) -> dict[int, tuple[bool, str | None]]:
        """Map each topic_id to (is_unlocked, locked_reason)."""
        unlock_map: dict[int, tuple[bool, str | None]] = {}
        for topic in topics:
            locked_reason = self._locked_reason(topics, mastery_map, prereq_map[topic.id])
            unlock_map[topic.id] = (locked_reason is None, locked_reason)
        return unlock_map

    def _locked_reason(
        self,
        topics: list,
        mastery_map: dict[int, tuple[float, str]],
        prereq_ids: list[int],
    ) -> str | None:
        """Return a message for the first prerequisite not yet Proficient, else None."""
        for prereq_id in prereq_ids:
            prereq_level = mastery_map.get(prereq_id, (0.0, "Not Assessed"))[1]
            if prereq_level != _PROFICIENT:
                prereq_title = self._get_topic_title(topics, prereq_id)
                return (
                    f"Prerequisite '{prereq_title}' not yet Proficient "
                    f"(current level: {prereq_level})"
                )
        return None

    def _recommend(
        self,
        topics: list,
        mastery_map: dict[int, tuple[float, str]],
        prereq_map: dict[int, list[int]],
        unlock_map: dict[int, tuple[bool, str | None]],
    ) -> dict[int, str]:
        """Ask the M3 engine for recommendations; return topic_id -> rationale."""
        engine_prereqs: dict[int, set[int]] = {
            tid: set(pids) for tid, pids in prereq_map.items()
        }
        candidate_inputs = self._build_candidates(topics, mastery_map, prereq_map, unlock_map)
        # max_recommendations=None -> all candidates ranked
        recommendations = self.strategy_creator.recommend(
            topics=candidate_inputs,
            prerequisites=engine_prereqs,
            max_recommendations=None,
        )
        return {r.topic_id: r.rationale for r in recommendations}

    def _build_candidates(
        self,
        topics: list,
        mastery_map: dict[int, tuple[float, str]],
        prereq_map: dict[int, list[int]],
        unlock_map: dict[int, tuple[bool, str | None]],
    ) -> list[TopicRecommendationInput]:
        """Collect unlocked, non-Proficient topics as recommender input."""
        candidate_inputs: list[TopicRecommendationInput] = []
        for topic in topics:
            is_unlocked, _ = unlock_map[topic.id]
            score, level = mastery_map[topic.id]
            if is_unlocked and level != _PROFICIENT:
                candidate_inputs.append(
                    TopicRecommendationInput(
                        topic_id=topic.id,
                        name=topic.title,
                        mastery_level=level,
                        score=score,
                        prerequisites=tuple(prereq_map[topic.id]),
                    )
                )
        return candidate_inputs

    def _assemble_response(
        self,
        course_id: int,
        student_id: int,
        topics: list,
        mastery_map: dict[int, tuple[float, str]],
        prereq_map: dict[int, list[int]],
        unlock_map: dict[int, tuple[bool, str | None]],
        recommended_map: dict[int, str],
    ) -> LearningPathResponse:
        """Build the TopicPathItem list and the summary counts."""
        path_items = [
            self._build_path_item(topic, mastery_map, prereq_map, unlock_map, recommended_map)
            for topic in topics
        ]
        total_topics = len(topics)
        completed_count = sum(1 for item in path_items if item.status == _PROFICIENT)
        unlocked_count = sum(1 for item in path_items if item.is_unlocked)
        completion_percentage = (
            (completed_count / total_topics * 100.0) if total_topics > 0 else 0.0
        )

        return LearningPathResponse(
            course_id=course_id,
            student_id=student_id,
            total_topics=total_topics,
            unlocked_count=unlocked_count,
            completed_count=completed_count,
            completion_percentage=round(completion_percentage, 2),
            path=path_items,
        )

    @staticmethod
    def _build_path_item(
        topic: Any,
        mastery_map: dict[int, tuple[float, str]],
        prereq_map: dict[int, list[int]],
        unlock_map: dict[int, tuple[bool, str | None]],
        recommended_map: dict[int, str],
    ) -> TopicPathItem:
        """Build one TopicPathItem from the per-topic maps."""
        score, level = mastery_map[topic.id]
        is_unlocked, locked_reason = unlock_map[topic.id]
        return TopicPathItem(
            topic_id=topic.id,
            title=topic.title,
            description=topic.description,
            order_index=topic.order_index,
            status=level,
            score=score,
            is_unlocked=is_unlocked,
            is_recommended=topic.id in recommended_map,
            locked_reason=locked_reason,
            prerequisite_topic_ids=prereq_map[topic.id],
            rationale=recommended_map.get(topic.id),
        )

    @staticmethod
    def _get_topic_title(topics: list, topic_id: int) -> str:
        """Return the title of a topic by its ID, or fall back to the ID string."""
        for t in topics:
            if t.id == topic_id:
                return t.title
        return str(topic_id)


# ---------------------------------------------------------------------------
# Dependency Injection Factory
# ---------------------------------------------------------------------------

_global_learning_path_service: LearningPathService | None = None


def get_learning_path_service() -> LearningPathService:
    """FastAPI dependency provider for LearningPathService singleton."""
    global _global_learning_path_service
    if _global_learning_path_service is None:
        _global_learning_path_service = LearningPathService()
    return _global_learning_path_service
