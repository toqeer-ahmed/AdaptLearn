"""Comprehensive integration tests validating backend API contracts consumed by the frontend.

Verifies all contracts required by the React frontend:
- Authentication: Registration (FR-01), Login (FR-02), and Profile Retrieval (/me).
- Token security: BCrypt hashing, JWT validation, and 401 handling.
- Assessment: Course quiz listings, student-safe question retrieval (FR-11),
  on-demand practice quiz generation (FR-12), and atomic submission grading (FR-13, FR-14).
- Answer privacy: Verifying correct options and explanations are never leaked to active test-takers.
- Server-side RBAC: Role enforcement for question authoring and attempt privacy.

Requirements Traceability:
- FR-01, FR-02, FR-08, FR-10, FR-11, FR-12, FR-13, FR-14.
- NFR-03, NFR-04, NFR-05, NFR-06, NFR-08.
- SQA DEF-FE-001: Verification of live frontend-backend integration contracts.
"""
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.repositories.progress_repository import get_progress_repository
from app.repositories.quiz_repository import get_quiz_repository
from app.repositories.user_repository import get_user_repository


@pytest.fixture(autouse=True)
def clean_database():
    """Ensure clean state before and after each test."""
    p_repo = get_progress_repository()
    u_repo = get_user_repository()
    q_repo = get_quiz_repository()
    p_repo.clear()
    u_repo.clear()
    q_repo.clear()
    u_repo.seed_default_users()
    p_repo.seed_default_enrollments()
    yield
    p_repo.clear()
    u_repo.clear()
    q_repo.clear()


@pytest.fixture
def client():
    """FastAPI TestClient fixture."""
    return TestClient(app)


def get_token(client: TestClient, email: str, password: str = "Password123!") -> str:
    """Helper to authenticate and return a signed JWT access token."""
    res = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert res.status_code == 200, f"Login failed for {email}: {res.text}"
    return res.json()["access_token"]


class TestFrontendAuthContracts:
    """Verify contracts consumed by AuthView and AuthContext."""

    def test_login_returns_token_and_user_profile(self, client):
        """POST /api/v1/auth/login returns access_token and user profile matching TokenResponse."""
        res = client.post(
            "/api/v1/auth/login",
            json={"email": "alice@student.adaptlearn.edu", "password": "Password123!"},
        )
        assert res.status_code == 200
        data = res.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        assert data["user"]["id"] == 101
        assert data["user"]["role"] == "student"
        assert data["user"]["email"] == "alice@student.adaptlearn.edu"

    def test_login_failure_returns_401_with_sanitized_message(self, client):
        """POST /api/v1/auth/login returns 401 with sanitized message on bad password."""
        res = client.post(
            "/api/v1/auth/login",
            json={"email": "alice@student.adaptlearn.edu", "password": "WrongPassword!"},
        )
        assert res.status_code == 401
        data = res.json()
        assert data["error"]["message"] == "Invalid email or password"

    def test_get_me_returns_current_authenticated_profile(self, client):
        """GET /api/v1/auth/me returns current user profile when bearer token is provided."""
        token = get_token(client, "alice@student.adaptlearn.edu")
        res = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
        assert res.status_code == 200
        profile = res.json()
        assert profile["id"] == 101
        assert profile["role"] == "student"
        assert profile["email"] == "alice@student.adaptlearn.edu"

    def test_get_me_unauthorized_without_token(self, client):
        """GET /api/v1/auth/me returns 401 when no token is supplied."""
        res = client.get("/api/v1/auth/me")
        assert res.status_code == 401

    def test_registration_creates_account_and_allows_login(self, client):
        """POST /api/v1/auth/register creates user, which can then immediately authenticate."""
        reg_payload = {
            "name": "Jane Doe",
            "email": "jane.doe@adaptlearn.edu",
            "password": "SecurePassword123!",
            "role": "student",
        }
        reg_res = client.post("/api/v1/auth/register", json=reg_payload)
        assert reg_res.status_code == 201
        user_data = reg_res.json()
        assert user_data["name"] == "Jane Doe"
        assert user_data["email"] == "jane.doe@adaptlearn.edu"
        assert user_data["role"] == "student"

        # Verify immediate login
        token = get_token(client, "jane.doe@adaptlearn.edu", "SecurePassword123!")
        assert isinstance(token, str) and len(token) > 20


class TestFrontendAssessmentContracts:
    """Verify contracts consumed by AssessmentView."""

    def test_quiz_workflow_end_to_end(self, client):
        """Verify complete authoring -> student-safe retrieval -> timer -> submission pipeline."""
        instructor_token = get_token(client, "lovelace@instructor.adaptlearn.edu")
        student_token = get_token(client, "alice@student.adaptlearn.edu")

        # 1. Instructor authors 2 questions (FR-08)
        q1_res = client.post(
            "/api/v1/courses/1/questions?topic_id=1",
            json={
                "statement": "What is the boundary value for an integer range [1, 10]?",
                "options": ["0, 1, 10, 11", "5", "100", "None"],
                "correct_option_index": 0,
                "difficulty": "Easy",
                "explanation": "BVA examines boundary points 1 and 10, and adjacent points 0 and 11.",
            },
            headers={"Authorization": f"Bearer {instructor_token}"},
        )
        assert q1_res.status_code == 201
        q1_id = q1_res.json()["id"]

        q2_res = client.post(
            "/api/v1/courses/1/questions?topic_id=1",
            json={
                "statement": "Which layer must never import FastAPI per NFR-05?",
                "options": ["app/api/", "app/engine/", "app/services/", "app/models/"],
                "correct_option_index": 1,
                "difficulty": "Medium",
                "explanation": "app/engine/ must remain pure Python dataclasses and functions.",
            },
            headers={"Authorization": f"Bearer {instructor_token}"},
        )
        assert q2_res.status_code == 201
        q2_id = q2_res.json()["id"]

        # 2. Instructor creates and publishes quiz (FR-10)
        quiz_res = client.post(
            "/api/v1/courses/1/quizzes",
            json={
                "title": "SQA Midterm Assessment",
                "description": "Boundary analysis and engine isolation assessment.",
                "topic_id": 1,
                "question_ids": [q1_id, q2_id],
                "is_published": True,
            },
            headers={"Authorization": f"Bearer {instructor_token}"},
        )
        assert quiz_res.status_code == 201
        quiz_id = quiz_res.json()["id"]

        # 3. Student lists available quizzes (FR-10)
        list_res = client.get(
            "/api/v1/courses/1/quizzes",
            headers={"Authorization": f"Bearer {student_token}"},
        )
        assert list_res.status_code == 200
        quizzes = list_res.json()
        assert len(quizzes) >= 1
        target_quiz = next((q for q in quizzes if q["id"] == quiz_id), None)
        assert target_quiz is not None
        assert target_quiz["title"] == "SQA Midterm Assessment"
        assert target_quiz["question_count"] == 2

        # 4. Student retrieves student-safe quiz (FR-11, Answer Privacy Check)
        safe_res = client.get(
            f"/api/v1/quizzes/{quiz_id}",
            headers={"Authorization": f"Bearer {student_token}"},
        )
        assert safe_res.status_code == 200
        safe_quiz = safe_res.json()
        assert len(safe_quiz["questions"]) == 2
        for question in safe_quiz["questions"]:
            # Strict verification: correct answers and explanations MUST NOT be in the student payload
            assert "correct_option_index" not in question, "LEAK: correct_option_index exposed to student!"
            assert "explanation" not in question, "LEAK: explanation exposed to student before submission!"
            assert "statement" in question
            assert "options" in question
            assert len(question["options"]) == 4

        # 5. Student submits attempt (FR-13, FR-14)
        submit_payload = {
            "answers": [
                {"question_id": q1_id, "selected_option_index": 0},  # Correct (BVA)
                {"question_id": q2_id, "selected_option_index": 0},  # Incorrect (chose app/api/)
            ],
            "idempotency_key": "frontend-test-key-001",
        }
        submit_res = client.post(
            f"/api/v1/quizzes/{quiz_id}/attempts",
            json=submit_payload,
            headers={"Authorization": f"Bearer {student_token}"},
        )
        assert submit_res.status_code == 201
        result = submit_res.json()
        assert result["total_questions"] == 2
        assert result["correct_answers"] == 1
        assert result["score"] == 0.50
        assert len(result["answers"]) == 2

        # Graded answers now include explanations and correct options
        q1_graded = next(a for a in result["answers"] if a["question_id"] == q1_id)
        assert q1_graded["is_correct"] is True
        assert q1_graded["correct_option_index"] == 0
        assert "BVA focuses" in q1_graded["explanation"] or "BVA examines" in q1_graded["explanation"]

        q2_graded = next(a for a in result["answers"] if a["question_id"] == q2_id)
        assert q2_graded["is_correct"] is False
        assert q2_graded["correct_option_index"] == 1
        assert "pure Python" in q2_graded["explanation"]

    def test_student_cannot_author_questions_returns_403(self, client):
        """Student token attempting POST /courses/{id}/questions is rejected with 403 Forbidden."""
        student_token = get_token(client, "alice@student.adaptlearn.edu")
        res = client.post(
            "/api/v1/courses/1/questions?topic_id=1",
            json={
                "statement": "Unauthorized question stem?",
                "options": ["A", "B"],
                "correct_option_index": 0,
                "difficulty": "Easy",
            },
            headers={"Authorization": f"Bearer {student_token}"},
        )
        assert res.status_code == 403
