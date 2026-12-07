"""FastAPI router endpoints for the Adaptive Learning Engine (AdaptLearn M3).

Requirements Traceability:
- FR-16: Recalculate mastery across attempt topics (POST /courses/{id}/recalculate-mastery).
- FR-18 & FR-19: Get ordered topic recommendations (GET /courses/{id}/recommendations).
- FR-20: View and update adaptive parameters per course (GET/PUT /courses/{id}/adaptive-settings).
- NFR-05 & NFR-15: Strict architectural layering (Router calls Service only).
"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.core.auth import CurrentUser, get_current_user, require_role
from app.schemas.adaptive import (
    AdaptiveSettingsResponse,
    AdaptiveSettingsUpdate,
    AttemptMasteryRecalculateRequest,
    AttemptMasteryRecalculateResponse,
    RecommendationListResponse,
)
from app.services.adaptive_service import AdaptiveService, get_adaptive_service

router = APIRouter()


@router.get(
    "/courses/{id}/adaptive-settings",
    response_model=AdaptiveSettingsResponse,
    summary="Get Course Adaptive Parameters",
    tags=["Adaptive Engine"],
)
def get_course_adaptive_settings(
    id: int,
    current_user: Annotated[CurrentUser, Depends(require_role(["instructor"]))],
    service: Annotated[AdaptiveService, Depends(get_adaptive_service)],
) -> AdaptiveSettingsResponse:
    """Retrieve the adaptive learning parameters (N, weights, thresholds) for a course (FR-20)."""
    try:
        service.authorize_instructor_course_access(instructor_id=current_user.user_id, course_id=id)
    except PermissionError as e:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(e)) from e
    return service.get_course_settings(course_id=id)


@router.put(
    "/courses/{id}/adaptive-settings",
    response_model=AdaptiveSettingsResponse,
    summary="Update Course Adaptive Parameters",
    tags=["Adaptive Engine"],
)
def update_course_adaptive_settings(
    id: int,
    update: AdaptiveSettingsUpdate,
    current_user: Annotated[CurrentUser, Depends(require_role(["instructor"]))],
    service: Annotated[AdaptiveService, Depends(get_adaptive_service)],
) -> AdaptiveSettingsResponse:
    """Update adaptive parameters for a course; applies to future calculations (FR-20)."""
    try:
        service.authorize_instructor_course_access(instructor_id=current_user.user_id, course_id=id)
    except PermissionError as e:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(e)) from e
    try:
        return service.update_course_settings(course_id=id, update=update)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        ) from e


@router.get(
    "/courses/{id}/recommendations",
    response_model=RecommendationListResponse,
    summary="Get Topic Recommendations",
    tags=["Adaptive Engine"],
)
def get_topic_recommendations(
    id: int,
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    service: Annotated[AdaptiveService, Depends(get_adaptive_service)],
    limit: Annotated[int | None, Query(ge=1, description="Maximum recommendations to return")] = None,
) -> RecommendationListResponse:
    """Get ordered list of recommended topics with pedagogical rationale (FR-18, FR-19)."""
    try:
        return service.get_recommendations_for_viewer(
            viewer_id=current_user.user_id,
            viewer_role=current_user.role,
            course_id=id,
            limit=limit,
        )
    except PermissionError as e:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(e)) from e


@router.post(
    "/courses/{id}/recalculate-mastery",
    response_model=AttemptMasteryRecalculateResponse,
    summary="Recalculate Attempt Mastery",
    tags=["Adaptive Engine"],
)
def recalculate_attempt_mastery(
    id: int,
    request: AttemptMasteryRecalculateRequest,
    current_user: Annotated[CurrentUser, Depends(require_role(["instructor"]))],
    service: Annotated[AdaptiveService, Depends(get_adaptive_service)],
) -> AttemptMasteryRecalculateResponse:
    """Recalculate student mastery across all attempt topics (FR-16, NFR-08)."""
    try:
        service.authorize_instructor_course_access(instructor_id=current_user.user_id, course_id=id)
    except PermissionError as e:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(e)) from e
    if request.course_id != id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Path course_id ({id}) does not match body course_id ({request.course_id})",
        )
    try:
        return service.recalculate_attempt_mastery(request)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        ) from e
