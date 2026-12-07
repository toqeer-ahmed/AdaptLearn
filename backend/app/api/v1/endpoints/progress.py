"""FastAPI router endpoints for Student Progress and History (AdaptLearn M5).

Requirements Traceability:
- FR-21: Student dashboard endpoint (GET /courses/{id}/progress).
- FR-15: Student attempt history endpoint (GET /courses/{id}/attempts).
- NFR-05: Server-side role & ownership access control.
- NFR-06: Student privacy protection — students cannot access other students' records.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.core.auth import CurrentUser, get_current_user
from app.schemas.progress import (
    AttemptHistoryResponse,
    StudentProgressResponse,
)
from app.services.progress_service import ProgressService, get_progress_service

router = APIRouter()


@router.get(
    "/courses/{id}/progress",
    response_model=StudentProgressResponse,
    summary="Get Student Course Progress Dashboard",
    tags=["Progress & Analytics"],
)
def get_student_course_progress(
    id: int,
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    service: Annotated[ProgressService, Depends(get_progress_service)],
    student_id: Annotated[int | None, Query(description="Target student ID (defaults to current user)")] = None,
) -> StudentProgressResponse:
    """Retrieve consolidated student progress for an enrolled course (FR-21).

    Authorization (NFR-05, NFR-06) is enforced by ProgressService:
    - Students can only view their own progress for enrolled courses.
    - Instructors can view student progress for courses they own.
    """
    target_student_id = student_id if student_id is not None else current_user.user_id
    try:
        service.authorize_progress_view(
            viewer_id=current_user.user_id,
            viewer_role=current_user.role,
            student_id=target_student_id,
            course_id=id,
        )
    except PermissionError as e:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(e)) from e

    return service.get_student_progress(student_id=target_student_id, course_id=id)


@router.get(
    "/courses/{id}/attempts",
    response_model=AttemptHistoryResponse,
    summary="Get Student Attempt History",
    tags=["Progress & Analytics"],
)
def get_student_attempt_history(
    id: int,
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    service: Annotated[ProgressService, Depends(get_progress_service)],
    page: Annotated[int, Query(ge=1, description="Page number (1-based)")] = 1,
    page_size: Annotated[int, Query(ge=1, le=50, description="Items per page")] = 10,
    student_id: Annotated[int | None, Query(description="Target student ID (defaults to current user)")] = None,
) -> AttemptHistoryResponse:
    """Retrieve paginated quiz attempt history for a student in a course (FR-15)."""
    target_student_id = student_id if student_id is not None else current_user.user_id
    try:
        service.authorize_attempt_history_view(
            viewer_id=current_user.user_id,
            viewer_role=current_user.role,
            student_id=target_student_id,
            course_id=id,
        )
    except PermissionError as e:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(e)) from e

    return service.get_attempt_history(
        student_id=target_student_id,
        course_id=id,
        page=page,
        page_size=page_size,
    )
