"""Characterization tests for LearningPathService.get_learning_path (refactoring R4).

These tests pin the CURRENT observable behaviour of get_learning_path before it is
refactored. They cover branches that the existing unit and integration suites do not
assert: role normalisation, check ordering, prerequisite title fallback, prerequisite
message selection, candidate selection for the M3 engine, ordering, and rounding.

Requirements Traceability:
- FR-18: Prerequisite-aware unlocking and sequencing.
- FR-19: Recommendation tagging and rationale propagation.
- FR-20: Cold-start path (no responses) classified as 'Not Assessed'.
- NFR-06: Student privacy check precedes enrollment check.
"""

from unittest.mock import MagicMock

import pytest
from fastapi import HTTPException

from app.engine.mastery_calculator import MasteryParameters, ResponseRecord
from app.engine.recommendation_strategy import TopicRecommendation
from app.models.course import CourseModel, TopicModel
from app.services.learning_path_service import LearningPathService

COURSE = CourseModel(id=1, instructor_id=1, title="Course", course_code="C1")


def _correct(n: int) -> list[ResponseRecord]:
    return [ResponseRecord(is_correct=True, difficulty="Medium") for _ in range(n)]


def _wrong(n: int) -> list[ResponseRecord]:
    return [ResponseRecord(is_correct=False, difficulty="Medium") for _ in range(n)]


def _topic(topic_id: int, order_index: int, title: str | None = None) -> TopicModel:
    return TopicModel(
        id=topic_id,
        course_id=1,
        title=title or f"Topic {topic_id}",
        order_index=order_index,
        is_active=True,
    )


@pytest.fixture
def course_repo():
    repo = MagicMock()
    repo.get_course_by_id.return_value = COURSE
    repo.is_student_enrolled.return_value = True
    repo.get_prerequisites_for_topic.return_value = []
    return repo


@pytest.fixture
def adaptive_repo():
    repo = MagicMock()
    repo.get_course_settings.return_value = MasteryParameters(
        window_size=5,
        easy_weight=1.0,
        medium_weight=2.0,
        hard_weight=3.0,
        weak_threshold=0.50,
        proficient_threshold=0.80,
        min_responses=3,
    )
    repo.get_student_topic_responses.return_value = []
    return repo


@pytest.fixture
def strategy():
    creator = MagicMock()
    creator.recommend.return_value = []
    return creator


@pytest.fixture
def service(course_repo, adaptive_repo, strategy):
    return LearningPathService(
        course_repo=course_repo,
        adaptive_repo=adaptive_repo,
        strategy_creator=strategy,
    )


def _set_mastery(adaptive_repo, by_topic: dict[int, list[ResponseRecord]]) -> None:
    adaptive_repo.get_student_topic_responses.side_effect = (
        lambda _student_id, topic_id: by_topic.get(topic_id, [])
    )


def _run(service, role="student", student_id=101, user_id=101, course_id=1):
    return service.get_learning_path(
        course_id=course_id,
        student_id=student_id,
        current_user_id=user_id,
        current_user_role=role,
    )


class TestRoleAndAuthorizationOrdering:
    """Pins role normalisation and the order in which checks run."""

    def test_role_is_case_and_whitespace_insensitive(self, service, course_repo):
        course_repo.list_course_topics.return_value = []
        resp = _run(service, role="  STUDENT ")
        assert resp.student_id == 101

    def test_missing_course_is_checked_before_unknown_role(self, service, course_repo):
        course_repo.get_course_by_id.return_value = None
        with pytest.raises(HTTPException) as exc_info:
            _run(service, role="auditor")
        assert exc_info.value.status_code == 404
        assert exc_info.value.detail == "Course 1 not found"

    def test_missing_course_returns_404_before_any_mastery_lookup(
        self, service, course_repo, adaptive_repo
    ):
        course_repo.get_course_by_id.return_value = None
        with pytest.raises(HTTPException):
            _run(service)
        course_repo.list_course_topics.assert_not_called()
        adaptive_repo.get_course_settings.assert_not_called()

    def test_student_privacy_check_precedes_enrollment_check(self, service, course_repo):
        course_repo.is_student_enrolled.return_value = False
        with pytest.raises(HTTPException) as exc_info:
            _run(service, student_id=102, user_id=101)
        assert exc_info.value.status_code == 403
        assert exc_info.value.detail == (
            "Forbidden: Students may only view their own learning path"
        )
        course_repo.is_student_enrolled.assert_not_called()

    def test_non_enrolled_student_gets_exact_forbidden_message(
        self, service, course_repo
    ):
        course_repo.is_student_enrolled.return_value = False
        with pytest.raises(HTTPException) as exc_info:
            _run(service)
        assert exc_info.value.status_code == 403
        assert exc_info.value.detail == "Forbidden: You are not enrolled in this course"
        course_repo.is_student_enrolled.assert_called_once_with(101, 1)

    def test_instructor_not_owner_gets_exact_forbidden_message(self, service, course_repo):
        course_repo.get_course_by_id.return_value = CourseModel(
            id=1, instructor_id=2, title="C", course_code="C1"
        )
        with pytest.raises(HTTPException) as exc_info:
            _run(service, role="instructor", user_id=1)
        assert exc_info.value.status_code == 403
        assert exc_info.value.detail == (
            "Forbidden: You are not the instructor of this course"
        )

    def test_unknown_role_gets_exact_forbidden_message(self, service):
        with pytest.raises(HTTPException) as exc_info:
            _run(service, role="auditor")
        assert exc_info.value.status_code == 403
        assert exc_info.value.detail == "Forbidden: Unrecognized user role"

    def test_instructor_owner_may_view_any_student_path(
        self, service, course_repo, adaptive_repo
    ):
        course_repo.list_course_topics.return_value = [_topic(1, 0)]
        resp = _run(service, role="instructor", student_id=101, user_id=1)
        assert resp.student_id == 101
        adaptive_repo.get_student_topic_responses.assert_called_with(101, 1)

    def test_instructor_owner_does_not_require_enrollment_check(self, service, course_repo):
        course_repo.list_course_topics.return_value = []
        _run(service, role="instructor", user_id=1)
        course_repo.is_student_enrolled.assert_not_called()

    def test_instructor_missing_course_gets_404(self, service, course_repo):
        course_repo.get_course_by_id.return_value = None
        with pytest.raises(HTTPException) as exc_info:
            _run(service, role="instructor", user_id=1)
        assert exc_info.value.status_code == 404


class TestPathAssembly:
    """Pins the data flow from repositories to TopicPathItem fields."""

    def test_empty_course_skips_mastery_and_engine(self, service, course_repo, adaptive_repo, strategy):
        course_repo.list_course_topics.return_value = []
        resp = _run(service)
        assert resp.model_dump() == {
            "course_id": 1,
            "student_id": 101,
            "total_topics": 0,
            "unlocked_count": 0,
            "completed_count": 0,
            "completion_percentage": 0.0,
            "path": [],
        }
        adaptive_repo.get_course_settings.assert_not_called()
        strategy.recommend.assert_not_called()

    def test_topics_requested_with_active_only_true(self, service, course_repo):
        course_repo.list_course_topics.return_value = []
        _run(service, course_id=1)
        course_repo.list_course_topics.assert_called_once_with(1, active_only=True)

    def test_path_follows_repository_order_not_order_index(self, service, course_repo):
        course_repo.list_course_topics.return_value = [_topic(7, 5), _topic(3, 0)]
        resp = _run(service)
        assert [item.topic_id for item in resp.path] == [7, 3]

    def test_item_fields_pass_through_from_topic(self, service, course_repo):
        topic = TopicModel(
            id=4,
            course_id=1,
            title="Loops",
            description=None,
            order_index=2,
            is_active=True,
        )
        course_repo.list_course_topics.return_value = [topic]
        course_repo.get_prerequisites_for_topic.return_value = []
        item = _run(service).path[0]
        assert item.title == "Loops"
        assert item.description is None
        assert item.order_index == 2
        assert item.prerequisite_topic_ids == []
        assert item.status == "Not Assessed"
        assert item.score == 0.0
        assert item.is_unlocked is True
        assert item.is_recommended is False
        assert item.locked_reason is None
        assert item.rationale is None

    def test_topic_without_responses_is_not_assessed_with_zero_score(
        self, service, course_repo, adaptive_repo
    ):
        course_repo.list_course_topics.return_value = [_topic(1, 0)]
        adaptive_repo.get_student_topic_responses.return_value = []
        item = _run(service).path[0]
        assert item.status == "Not Assessed"
        assert item.score == 0.0

    def test_proficient_prerequisite_unlocks_dependent_and_counts_completed(
        self, service, course_repo, adaptive_repo, strategy
    ):
        course_repo.list_course_topics.return_value = [_topic(1, 0), _topic(2, 1)]
        course_repo.get_prerequisites_for_topic.side_effect = lambda tid: [1] if tid == 2 else []
        _set_mastery(adaptive_repo, {1: _correct(3)})

        resp = _run(service)

        assert resp.path[0].status == "Proficient"
        assert resp.path[1].is_unlocked is True
        assert resp.path[1].locked_reason is None
        assert resp.unlocked_count == 2
        assert resp.completed_count == 1
        assert resp.completion_percentage == 50.0

    def test_proficient_topic_with_locked_prerequisite_is_completed_but_not_unlocked(
        self, service, course_repo, adaptive_repo
    ):
        course_repo.list_course_topics.return_value = [_topic(1, 0), _topic(2, 1)]
        course_repo.get_prerequisites_for_topic.side_effect = lambda tid: [1] if tid == 2 else []
        _set_mastery(adaptive_repo, {2: _correct(3)})

        resp = _run(service)

        assert resp.path[1].status == "Proficient"
        assert resp.path[1].is_unlocked is False
        assert resp.completed_count == 1
        assert resp.unlocked_count == 1

    def test_completion_percentage_rounded_to_two_decimals(
        self, service, course_repo, adaptive_repo
    ):
        course_repo.list_course_topics.return_value = [_topic(1, 0), _topic(2, 1), _topic(3, 2)]
        _set_mastery(adaptive_repo, {1: _correct(3)})
        resp = _run(service)
        assert resp.completed_count == 1
        assert resp.total_topics == 3
        assert resp.completion_percentage == 33.33

    def test_mastery_uses_course_settings_for_requested_course(
        self, service, course_repo, adaptive_repo
    ):
        course_repo.list_course_topics.return_value = [_topic(1, 0)]
        _run(service, course_id=1)
        adaptive_repo.get_course_settings.assert_called_once_with(1)


class TestPrerequisiteUnlocking:
    """Pins prerequisite message text and the choice of blocking prerequisite."""

    def test_locked_reason_uses_prerequisite_title_and_level(
        self, service, course_repo, adaptive_repo
    ):
        course_repo.list_course_topics.return_value = [
            _topic(1, 0, "Variables"),
            _topic(2, 1, "Conditionals"),
        ]
        course_repo.get_prerequisites_for_topic.side_effect = lambda tid: [1] if tid == 2 else []
        _set_mastery(adaptive_repo, {1: _wrong(3)})

        item = _run(service).path[1]

        assert item.is_unlocked is False
        assert item.locked_reason == (
            "Prerequisite 'Variables' not yet Proficient (current level: Weak)"
        )

    def test_prerequisite_missing_from_active_topics_falls_back_to_id(
        self, service, course_repo
    ):
        course_repo.list_course_topics.return_value = [_topic(2, 0)]
        course_repo.get_prerequisites_for_topic.return_value = [99]

        item = _run(service).path[0]

        assert item.is_unlocked is False
        assert item.locked_reason == (
            "Prerequisite '99' not yet Proficient (current level: Not Assessed)"
        )

    def test_first_non_proficient_prerequisite_in_list_is_reported(
        self, service, course_repo, adaptive_repo
    ):
        course_repo.list_course_topics.return_value = [
            _topic(1, 0, "Alpha"),
            _topic(2, 1, "Beta"),
            _topic(3, 2, "Gamma"),
        ]
        course_repo.get_prerequisites_for_topic.side_effect = lambda tid: [2, 1] if tid == 3 else []
        _set_mastery(adaptive_repo, {1: _correct(3), 2: _wrong(3)})

        item = _run(service).path[2]

        assert item.locked_reason == (
            "Prerequisite 'Beta' not yet Proficient (current level: Weak)"
        )

    def test_topic_with_multiple_proficient_prerequisites_is_unlocked(
        self, service, course_repo, adaptive_repo
    ):
        course_repo.list_course_topics.return_value = [
            _topic(1, 0),
            _topic(2, 1),
            _topic(3, 2),
        ]
        course_repo.get_prerequisites_for_topic.side_effect = lambda tid: [1, 2] if tid == 3 else []
        _set_mastery(adaptive_repo, {1: _correct(3), 2: _correct(3)})

        item = _run(service).path[2]

        assert item.is_unlocked is True
        assert item.locked_reason is None
        assert item.prerequisite_topic_ids == [1, 2]

    def test_prerequisite_ids_reported_even_when_locked(self, service, course_repo, adaptive_repo):
        course_repo.list_course_topics.return_value = [_topic(1, 0), _topic(2, 1)]
        course_repo.get_prerequisites_for_topic.side_effect = lambda tid: [1] if tid == 2 else []
        item = _run(service).path[1]
        assert item.prerequisite_topic_ids == [1]
        assert item.is_unlocked is False


class TestRecommendationEngineContract:
    """Pins what is sent to the M3 engine and how its output is tagged."""

    def test_engine_receives_only_unlocked_non_proficient_candidates(
        self, service, course_repo, adaptive_repo, strategy
    ):
        # 1 Proficient, 2 unlocked Not Assessed, 3 locked by 2
        course_repo.list_course_topics.return_value = [_topic(1, 0), _topic(2, 1), _topic(3, 2)]
        course_repo.get_prerequisites_for_topic.side_effect = (
            lambda tid: {2: [1], 3: [2]}.get(tid, [])
        )
        _set_mastery(adaptive_repo, {1: _correct(3)})

        _run(service)

        call = strategy.recommend.call_args
        candidate_ids = [t.topic_id for t in call.kwargs["topics"]]
        assert candidate_ids == [2]
        assert call.kwargs["max_recommendations"] is None
        assert call.kwargs["prerequisites"] == {1: set(), 2: {1}, 3: {2}}

    def test_candidate_input_carries_level_score_and_prereqs(
        self, service, course_repo, adaptive_repo, strategy
    ):
        course_repo.list_course_topics.return_value = [_topic(1, 0, "Basics")]
        course_repo.get_prerequisites_for_topic.return_value = []
        _set_mastery(adaptive_repo, {1: _wrong(3)})

        _run(service)

        candidate = strategy.recommend.call_args.kwargs["topics"][0]
        assert candidate.topic_id == 1
        assert candidate.name == "Basics"
        assert candidate.mastery_level == "Weak"
        assert candidate.score == 0.0
        assert tuple(candidate.prerequisites) == ()

    def test_engine_rationale_is_copied_verbatim_onto_item(
        self, service, course_repo, adaptive_repo, strategy
    ):
        course_repo.list_course_topics.return_value = [_topic(1, 0)]
        strategy.recommend.return_value = [
            TopicRecommendation(
                topic_id=1,
                name="Topic 1",
                score=0.0,
                mastery_level="Not Assessed",
                rationale="Exact text from engine.",
            )
        ]
        item = _run(service).path[0]
        assert item.is_recommended is True
        assert item.rationale == "Exact text from engine."

    def test_recommended_flag_follows_engine_output_for_topic_id(
        self, service, course_repo, adaptive_repo, strategy
    ):
        course_repo.list_course_topics.return_value = [_topic(1, 0), _topic(2, 1)]
        strategy.recommend.return_value = [
            TopicRecommendation(
                topic_id=2,
                name="Topic 2",
                score=0.0,
                mastery_level="Not Assessed",
                rationale="Second topic chosen.",
            )
        ]
        resp = _run(service)
        assert resp.path[0].is_recommended is False
        assert resp.path[0].rationale is None
        assert resp.path[1].is_recommended is True
        assert resp.path[1].rationale == "Second topic chosen."

    def test_engine_tag_is_applied_by_topic_id_even_for_locked_topic(
        self, service, course_repo, adaptive_repo, strategy
    ):
        # Current behaviour: the tag is keyed only on topic id. If the engine
        # returns a locked topic, it is still tagged. Pinned as observed.
        course_repo.list_course_topics.return_value = [_topic(1, 0), _topic(2, 1)]
        course_repo.get_prerequisites_for_topic.side_effect = lambda tid: [1] if tid == 2 else []
        strategy.recommend.return_value = [
            TopicRecommendation(
                topic_id=2,
                name="Topic 2",
                score=0.0,
                mastery_level="Not Assessed",
                rationale="Engine returned locked topic.",
            )
        ]
        item = _run(service).path[1]
        assert item.is_unlocked is False
        assert item.is_recommended is True
