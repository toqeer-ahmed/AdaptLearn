"""FastAPI router endpoints for Instructor Analytics (AdaptLearn M5).

Requirements Traceability:
- FR-22: View enrolled students with their mastery level in each topic (GET /courses/{id}/analytics/student-roster).
- FR-23: View number of students at each mastery level per topic (GET /courses/{id}/analytics/mastery-distribution).
- FR-24: View question answering statistics and correct percentage (GET /courses/{id}/analytics/questions).
- FR-03 & TC-03-1: Enforce instructor-only access control.
- TC-22-2: Enforce course-ownership authorization.
"""
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

from app.core.auth import CurrentUser, get_current_user
from app.schemas.analytics import (
    CourseQuestionStatsResponse,
    MasteryDistributionResponse,
    StudentRosterResponse,
)
from app.services.analytics_service import AnalyticsService, get_analytics_service

router = APIRouter()


def _verify_instructor_course_access(
    course_id: int,
    user: CurrentUser,
    service: AnalyticsService,
) -> None:
    """Translate the service's instructor/ownership authorization into HTTP 403 (TC-03-1, TC-22-2)."""
    try:
        service.authorize_instructor_course_access(
            user_role=user.role,
            user_id=user.user_id,
            course_id=course_id,
        )
    except PermissionError as e:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(e)) from e


@router.get(
    "/courses/{id}/analytics/mastery-distribution",
    response_model=MasteryDistributionResponse,
    summary="Get Course Topic Mastery Distribution",
    tags=["Instructor Analytics"],
)
def get_course_mastery_distribution(
    id: int,
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    service: Annotated[AnalyticsService, Depends(get_analytics_service)],
) -> MasteryDistributionResponse:
    """Retrieve aggregated counts of students at each mastery level for all course topics (FR-23)."""
    _verify_instructor_course_access(course_id=id, user=current_user, service=service)
    return service.get_mastery_distribution(course_id=id)


@router.get(
    "/courses/{id}/analytics/student-roster",
    response_model=StudentRosterResponse,
    summary="Get Student Roster Mastery Matrix",
    tags=["Instructor Analytics"],
)
def get_course_student_roster(
    id: int,
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    service: Annotated[AnalyticsService, Depends(get_analytics_service)],
) -> StudentRosterResponse:
    """Retrieve enrolled student roster with per-topic mastery scores (FR-22)."""
    _verify_instructor_course_access(course_id=id, user=current_user, service=service)
    return service.get_student_roster(course_id=id)


@router.get(
    "/courses/{id}/analytics/questions",
    response_model=CourseQuestionStatsResponse,
    summary="Get Course Question Performance Statistics",
    tags=["Instructor Analytics"],
)
def get_course_question_statistics(
    id: int,
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    service: Annotated[AnalyticsService, Depends(get_analytics_service)],
) -> CourseQuestionStatsResponse:
    """Retrieve question answering frequency and correct answer percentage (FR-24)."""
    _verify_instructor_course_access(course_id=id, user=current_user, service=service)
    return service.get_question_stats(course_id=id)
