"""Regression tests for DEF-FND-006: recommendations must use the requesting student's mastery.

Requirements Traceability:
- FR-18: Recommend topics to a student based on their own mastery.
- FR-19: Each recommendation carries a rationale.
- DEF-FND-006 / CAPA-FND-006: get_recommendations ignored student_id and returned
  the same course-level list (every topic "Not Assessed") for every student.
"""
import pytest

from app.engine.mastery_calculator import ResponseRecord
from app.engine.recommendation_strategy import TopicRecommendationInput
from app.repositories.adaptive_repository import AdaptiveRepository
from app.repositories.progress_repository import ProgressRepository
from app.services.adaptive_service import AdaptiveService

COURSE_ID = 9601
ARRAYS, LISTS = 1, 2


@pytest.fixture
def service():
    a_repo = AdaptiveRepository()
    a_repo.clear()
    a_repo.set_course_topics(
        COURSE_ID,
        [
            TopicRecommendationInput(topic_id=ARRAYS, name="Arrays", mastery_level="Not Assessed"),
            TopicRecommendationInput(
                topic_id=LISTS, name="Linked Lists", mastery_level="Not Assessed", prerequisites=(ARRAYS,)
            ),
        ],
        prerequisites={LISTS: {ARRAYS}},
    )
    # Student 101 answers three Arrays questions correctly -> Proficient on Arrays.
    for _ in range(3):
        a_repo.append_student_response(101, ARRAYS, ResponseRecord(is_correct=True, difficulty="Easy"))
    yield AdaptiveService(repository=a_repo, progress_repo=ProgressRepository())
    a_repo.clear()


def _by_topic(response):
    return {r.topic_id: r for r in response.recommendations}


class TestRecommendationsArePersonalized:
    def test_proficient_topic_is_not_recommended_to_that_student(self, service):
        """A topic the student has mastered is no longer recommended to them."""
        recs = _by_topic(service.get_recommendations(course_id=COURSE_ID, student_id=101))
        assert ARRAYS not in recs
        assert LISTS in recs

    def test_other_students_still_get_their_own_view(self, service):
        """Student 102 has no responses, so Arrays (the entry topic) is still recommended to them."""
        recs = _by_topic(service.get_recommendations(course_id=COURSE_ID, student_id=102))
        assert ARRAYS in recs
        assert recs[ARRAYS].mastery_level == "Not Assessed"

    def test_student_view_through_viewer_entry_point(self, service, monkeypatch):
        """The student path used by the API passes the viewer's own ID."""
        monkeypatch.setattr(service, "authorize_recommendations_view", lambda **_: None)
        recs = _by_topic(
            service.get_recommendations_for_viewer(viewer_id=101, viewer_role="student", course_id=COURSE_ID)
        )
        assert ARRAYS not in recs
        assert LISTS in recs

    def test_instructor_view_stays_course_level(self, service, monkeypatch):
        """Instructors get the course-level list, which is not tied to any student's mastery."""
        monkeypatch.setattr(service, "authorize_recommendations_view", lambda **_: None)
        recs = _by_topic(
            service.get_recommendations_for_viewer(viewer_id=1, viewer_role="instructor", course_id=COURSE_ID)
        )
        assert ARRAYS in recs
        assert recs[ARRAYS].mastery_level == "Not Assessed"
