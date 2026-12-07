"""Regression and security test suite for Fagan Inspection Batch 1 (Security & Access Control).

Defects covered:
- FND-01: Adaptive endpoints authentication and course ownership authorization.
- FND-02: Dev token non-existent user verification and production security validation.
- FND-03: UserRepository default user seeding guarded by environment.
- FND-04: User registration role policy (FR-01 academic prototype risk verification).
- FND-05: Quiz creation question validation (course ownership, existence, active status).
- FND-13: Instructor course ownership privacy bounds on student records (NFR-06).
"""

import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings, settings
from app.main import app
from app.repositories.progress_repository import get_progress_repository
from app.repositories.quiz_repository import QuestionRecordInput, get_quiz_repository
from app.repositories.user_repository import UserRepository, get_user_repository

client = TestClient(app)


def get_error_message(resp) -> str:
    """Helper to extract error message regardless of handler schema format."""
    data = resp.json()
    if "error" in data and isinstance(data["error"], dict):
        return data["error"].get("message", "")
    return data.get("detail", str(data))


# =============================================================================
# FND-01: Adaptive Endpoints Authentication & Authorization
# =============================================================================

class TestFND01AdaptiveEndpointSecurity:
    """Validate that adaptive endpoints reject unauthenticated and unauthorized requests."""

    @pytest.fixture(autouse=True)
    def setup_course_owner_and_enrollment(self):
        """Ensure Course 1 is owned by Instructor 1 and Student 101 is enrolled."""
        repo = get_progress_repository()
        repo.set_course_owner(1, 1)
        repo.enroll_student(101, 1)

    def test_adaptive_endpoints_reject_unauthenticated(self):
        """Unauthenticated requests to all 4 adaptive endpoints must return HTTP 401."""
        # 1. GET settings
        r1 = client.get("/api/v1/courses/1/adaptive-settings")
        assert r1.status_code == 401, f"Expected 401, got {r1.status_code}: {r1.text}"

        # 2. PUT settings
        r2 = client.put(
            "/api/v1/courses/1/adaptive-settings",
            json={"window_size": 5, "weak_threshold": 0.5},
        )
        assert r2.status_code == 401, f"Expected 401, got {r2.status_code}: {r2.text}"

        # 3. GET recommendations
        r3 = client.get("/api/v1/courses/1/recommendations")
        assert r3.status_code == 401, f"Expected 401, got {r3.status_code}: {r3.text}"

        # 4. POST recalculate-mastery
        r4 = client.post(
            "/api/v1/courses/1/recalculate-mastery",
            json={
                "course_id": 1,
                "student_id": 101,
                "topic_responses": [{"topic_id": 1, "is_correct": True, "difficulty": "medium"}],
            },
        )
        assert r4.status_code == 401, f"Expected 401, got {r4.status_code}: {r4.text}"

    def test_adaptive_settings_update_requires_owning_instructor(self):
        """Updating course adaptive settings requires role 'instructor' and course ownership."""
        # Student cannot update settings (403)
        student_headers = {"Authorization": "Bearer token-101-student"}
        r_student = client.put(
            "/api/v1/courses/1/adaptive-settings",
            json={"window_size": 5},
            headers=student_headers,
        )
        assert r_student.status_code == 403, f"Expected 403 for student, got {r_student.status_code}"

        # Non-owning instructor cannot update settings (403)
        # Course 1 is owned by Instructor 1 (Lovelace). Instructor 2 (Turing) must be rejected.
        turing_headers = {"Authorization": "Bearer token-2-instructor"}
        r_turing = client.put(
            "/api/v1/courses/1/adaptive-settings",
            json={"window_size": 6},
            headers=turing_headers,
        )
        assert r_turing.status_code == 403, f"Expected 403 for non-owning instructor, got {r_turing.status_code}"

        # Owning instructor succeeds (200)
        owner_headers = {"Authorization": "Bearer token-1-instructor"}
        r_owner = client.put(
            "/api/v1/courses/1/adaptive-settings",
            json={"window_size": 5},
            headers=owner_headers,
        )
        assert r_owner.status_code == 200, f"Expected 200 for owner, got {r_owner.status_code}"

    def test_recommendations_enforce_student_enrollment(self):
        """Getting recommendations requires the student to be enrolled in the course."""
        # Enrolled student (101 is enrolled in course 1 by default)
        enrolled_headers = {"Authorization": "Bearer token-101-student"}
        r_enrolled = client.get("/api/v1/courses/1/recommendations", headers=enrolled_headers)
        assert r_enrolled.status_code == 200, f"Expected 200 for enrolled student, got {r_enrolled.status_code}"

        # Create a new student (ID 105) who is NOT enrolled in course 1
        user_repo = get_user_repository()
        if not user_repo.get_by_id(105):
            from app.core.security import hash_password
            from app.models.user import UserModel
            with user_repo.session_factory() as session:
                session.add(UserModel(
                    id=105,
                    name="Unenrolled Bob",
                    email="bob105@student.adaptlearn.edu",
                    password_hash=hash_password("Password123!"),
                    role="student",
                    is_active=True,
                ))
                session.commit()

        unenrolled_headers = {"Authorization": "Bearer token-105-student"}
        r_unenrolled = client.get("/api/v1/courses/1/recommendations", headers=unenrolled_headers)
        assert r_unenrolled.status_code == 403, f"Expected 403 for unenrolled student, got {r_unenrolled.status_code}"


# =============================================================================
# FND-02: Development Token Security & Production Constraints
# =============================================================================

class TestFND02DevTokenSecurity:
    """Validate that dev tokens cannot forge nonexistent users and production guards reject dev settings."""

    def test_dev_token_nonexistent_user_rejected(self):
        """Bearer token-<id>-<role> for an ID that does not exist in DB must return 401."""
        headers = {"Authorization": "Bearer token-999-instructor"}
        response = client.get("/api/v1/courses/1/progress", headers=headers)
        assert response.status_code == 401, f"Expected 401 for nonexistent user dev token, got {response.status_code}"
        msg = get_error_message(response).lower()
        assert "nonexistent" in msg or "invalid" in msg

    def test_dev_token_role_mismatch_rejected(self):
        """Bearer token-101-instructor for student Alice must return 401 because role claim mismatches."""
        headers = {"Authorization": "Bearer token-101-instructor"}
        response = client.get("/api/v1/courses/1/progress", headers=headers)
        assert response.status_code == 401, f"Expected 401 for mismatched role dev token, got {response.status_code}"

    def test_production_settings_reject_dev_tokens(self):
        """Settings must raise ValueError if ALLOW_DEV_TOKENS=True when ENVIRONMENT='production'."""
        with pytest.raises(ValueError, match="ALLOW_DEV_TOKENS must be False in production"):
            Settings(ENVIRONMENT="production", ALLOW_DEV_TOKENS=True, JWT_SECRET_KEY="a-sufficiently-secure-long-custom-secret-key-32b")

    def test_production_settings_reject_default_secret_key(self):
        """Settings must raise ValueError if default JWT secret key is used when ENVIRONMENT='production'."""
        with pytest.raises(ValueError, match="JWT_SECRET_KEY must be configured"):
            Settings(ENVIRONMENT="production", ALLOW_DEV_TOKENS=False, JWT_SECRET_KEY="adaptlearn-dev-jwt-secret-key-must-be-at-least-32-bytes-long-for-hs256")


# =============================================================================
# FND-03: Environment Guard on User Seeding
# =============================================================================

class TestFND03UserSeedingGuard:
    """Validate that default demo accounts are not seeded in production environment."""

    def test_user_repository_does_not_seed_in_production(self, monkeypatch, tmp_path):
        """UserRepository in production environment must NOT seed Lovelace, Turing, Alice."""
        from sqlalchemy import create_engine
        from sqlalchemy.orm import sessionmaker

        from app.db.base import Base
        from app.models.user import UserModel

        db_path = tmp_path / "prod_test.db"
        prod_engine = create_engine(f"sqlite:///{db_path}")
        Base.metadata.create_all(bind=prod_engine)
        prod_session_factory = sessionmaker(bind=prod_engine)

        monkeypatch.setattr(settings, "ENVIRONMENT", "production")

        UserRepository(session_factory=prod_session_factory)
        with prod_session_factory() as session:
            count = session.query(UserModel).count()
            assert count == 0, f"Expected 0 users seeded in production, found {count}"


# =============================================================================
# FND-04: User Registration Role Policy (Academic Prototype Verification)
# =============================================================================

class TestFND04RegistrationRolePolicy:
    """Verify that user registration supports role selection per FR-01 as an accepted academic prototype risk."""

    def test_registration_permits_both_roles(self):
        """FR-01 specifies callers can register with role student or instructor."""
        email_student = "test_fnd04_student@adaptlearn.edu"
        email_instructor = "test_fnd04_instructor@adaptlearn.edu"

        r1 = client.post("/api/v1/auth/register", json={
            "name": "Test Student",
            "email": email_student,
            "password": "Password123!",
            "role": "student"
        })
        assert r1.status_code in (201, 409)

        r2 = client.post("/api/v1/auth/register", json={
            "name": "Test Instructor",
            "email": email_instructor,
            "password": "Password123!",
            "role": "instructor"
        })
        assert r2.status_code in (201, 409)


# =============================================================================
# FND-05: Quiz Creation Question Validation
# =============================================================================

class TestFND05QuizQuestionCourseOwnership:
    """Validate that QuizService.create_quiz validates question existence, course ownership, and active status."""

    @pytest.fixture(autouse=True)
    def setup_course_ownership(self):
        """Ensure Instructor 1 owns Course 1 and Course 2 for question validation tests."""
        progress_repo = get_progress_repository()
        progress_repo.set_course_owner(1, 1)
        progress_repo.set_course_owner(2, 1)

    def test_create_quiz_rejects_foreign_course_question(self):
        """Cannot attach a question belonging to course 2 into a quiz for course 1."""
        quiz_repo = get_quiz_repository()

        # Create a question explicitly belonging to Course 2
        q_course2 = quiz_repo.create_question(QuestionRecordInput(
            course_id=2,
            topic_id=1,
            statement="What is course 2 topic?",
            options=["A", "B", "C", "D"],
            correct_option_index=0,
            difficulty="medium",
            explanation="Test explanation",
            is_active=True,
        ))

        # Attempt to create a quiz in Course 1 linking q_course2
        headers = {"Authorization": "Bearer token-1-instructor"}
        payload = {
            "title": "Cross Course Quiz Leak",
            "description": "Attempting cross-course question attachment",
            "topic_id": 1,
            "question_ids": [q_course2.id],
            "is_published": False,
            "is_practice": False,
        }

        response = client.post("/api/v1/courses/1/quizzes", json=payload, headers=headers)
        assert response.status_code == 400, f"Expected 400 Bad Request, got {response.status_code}: {response.text}"
        msg = get_error_message(response).lower()
        assert "belong" in msg or "course" in msg

    def test_create_quiz_rejects_nonexistent_question(self):
        """Cannot attach a nonexistent question ID into a quiz."""
        headers = {"Authorization": "Bearer token-1-instructor"}
        payload = {
            "title": "Nonexistent Question Quiz",
            "question_ids": [999999],
            "is_published": False,
        }
        response = client.post("/api/v1/courses/1/quizzes", json=payload, headers=headers)
        assert response.status_code == 400, f"Expected 400 Bad Request, got {response.status_code}: {response.text}"

    def test_create_quiz_rejects_inactive_question(self):
        """Cannot attach an inactive/soft-deleted question into a quiz."""
        quiz_repo = get_quiz_repository()
        q_inactive = quiz_repo.create_question(QuestionRecordInput(
            course_id=1,
            topic_id=1,
            statement="Inactive question statement",
            options=["A", "B"],
            correct_option_index=0,
            difficulty="easy",
            explanation=None,
            is_active=False,
        ))

        headers = {"Authorization": "Bearer token-1-instructor"}
        payload = {
            "title": "Inactive Question Quiz",
            "question_ids": [q_inactive.id],
            "is_published": False,
        }
        response = client.post("/api/v1/courses/1/quizzes", json=payload, headers=headers)
        assert response.status_code == 400, f"Expected 400 Bad Request, got {response.status_code}: {response.text}"


# =============================================================================
# FND-13: Instructor Enrollment Privacy Bounds (NFR-06)
# =============================================================================

class TestFND13InstructorCourseOwnershipPrivacy:
    """Validate that instructors cannot access student data for courses they do not own."""

    def test_non_owning_instructor_cannot_access_student_course_progress(self):
        """Instructor 2 (Turing) cannot view Course 1 progress (owned by Instructor 1 Lovelace)."""
        headers = {"Authorization": "Bearer token-2-instructor"}
        response = client.get("/api/v1/courses/1/progress?student_id=101", headers=headers)
        assert response.status_code == 403, f"Expected 403 Forbidden, got {response.status_code}: {response.text}"

    def test_non_owning_instructor_cannot_access_course_analytics(self):
        """Instructor 2 (Turing) cannot view Course 1 roster analytics."""
        headers = {"Authorization": "Bearer token-2-instructor"}
        response = client.get("/api/v1/courses/1/analytics/student-roster", headers=headers)
        assert response.status_code == 403, f"Expected 403 Forbidden, got {response.status_code}: {response.text}"


# =============================================================================
# FND-35: /auth/me must not fabricate a profile for a missing user (NFR-04)
# =============================================================================

class TestFND35AuthMeMissingUser:
    """A token whose user no longer exists must be rejected, never answered with a synthetic profile."""

    def test_auth_me_rejects_user_deleted_after_token_validation(self):
        """Simulate the user record disappearing between authentication and profile lookup."""
        from unittest.mock import patch

        from app.services.auth_service import AuthService

        headers = {"Authorization": "Bearer token-101-student"}
        with patch.object(AuthService, "get_user_by_id", return_value=None):
            response = client.get("/api/v1/auth/me", headers=headers)

        assert response.status_code == 401, f"Expected 401, got {response.status_code}: {response.text}"
        assert "user101@adaptlearn.edu" not in response.text
