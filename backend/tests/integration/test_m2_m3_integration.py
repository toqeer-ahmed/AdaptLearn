"""End-to-End Integration Tests for Module 2 (Quiz Engine) with Module 3 (Adaptive Engine) and Module 5 (Analytics).

Requirements Traceability:
- FR-08: Question bank authoring and bounds validation.
- FR-09: Soft-delete for answered questions.
- FR-10: Quiz creation, question ordering, and publication.
- FR-11: Student-safe quiz retrieval omitting correct answers.
- FR-12: Dynamic topic practice quiz generation.
- FR-13: Single atomic transaction submission & automated scoring.
- FR-14: Attempt result viewing with student privacy.
- FR-16: M2 attempt responses feeding M3 difficulty-weighted mastery recalculation.
- FR-18..FR-19: M3/M4 pedagogical recommendations updating after M2 attempt.
- FR-21..FR-24: M5 student progress dashboard and instructor analytics updating from M2 attempt.
- NFR-05 & NFR-06: Strict server-side RBAC and student data privacy.
- NFR-08: Transactional persistence across tables.
"""
import pytest
from fastapi.testclient import TestClient

from app.engine.recommendation_strategy import TopicRecommendationInput
from app.main import app
from app.repositories.adaptive_repository import get_adaptive_repository
from app.repositories.progress_repository import get_progress_repository
from app.repositories.quiz_repository import get_quiz_repository


@pytest.fixture(autouse=True)
def reset_repositories():
    """Reset repository databases before and after each test for strict isolation."""
    p_repo = get_progress_repository()
    a_repo = get_adaptive_repository()
    q_repo = get_quiz_repository()
    p_repo.clear()
    a_repo.clear()
    q_repo.clear()
    yield
    p_repo.clear()
    a_repo.clear()
    q_repo.clear()


@pytest.fixture
def client():
    """FastAPI TestClient bound to the full application."""
    return TestClient(app)


class TestM2ToM3AndM5IntegrationPipeline:
    """Test full cross-module flow from M2 Quiz taking through M3 Mastery into M5 Analytics."""

    def test_full_m2_to_m3_mastery_and_m5_progress_pipeline(self, client):
        """End-to-end integration test:
        1. Instructor authors questions in M2 Question Bank (FR-08).
        2. Instructor creates and publishes Quiz in M2 (FR-10).
        3. Student retrieves student-safe Quiz view in M2 (FR-11).
        4. Student submits quiz answers; M2 scores and commits atomically (FR-13, NFR-08).
        5. Student views detailed attempt results and explanations in M2 (FR-14).
        6. Student checks progress in M5; verifies M3 recalculated mastery from M2 attempt (FR-16, FR-21).
        7. Student receives prerequisite-aware recommendations in M4/M3 based on new mastery (FR-18).
        8. Instructor checks analytics in M5; verifies mastery distribution and question stats (FR-23, FR-24).
        """
        p_repo = get_progress_repository()
        a_repo = get_adaptive_repository()

        course_id = 500
        instructor_id = 1
        student_id = 101

        # Setup course ownership and student enrollment (M1 baseline)
        p_repo.set_course_owner(course_id=course_id, instructor_id=instructor_id)
        p_repo.enroll_student(student_id=student_id, course_id=course_id)

        # Setup 2 Topics: Topic 1 (prereq for Topic 2)
        a_repo.set_course_topics(
            course_id,
            [
                TopicRecommendationInput(topic_id=1, name="Code Quality", mastery_level="Not Assessed", score=0.0),
                TopicRecommendationInput(
                    topic_id=2, name="Security Verification", mastery_level="Not Assessed", score=0.0, prerequisites={1}
                ),
            ],
        )

        inst_headers = {"Authorization": f"Bearer token-{instructor_id}-instructor"}
        stud_headers = {"Authorization": f"Bearer token-{student_id}-student"}

        # Step 1: Instructor creates 3 questions for Topic 1 (FR-08)
        q1_res = client.post(
            f"/api/v1/courses/{course_id}/questions?topic_id=1",
            json={
                "statement": "What is unit testing?",
                "options": ["Testing individual units", "System testing", "UI testing"],
                "correct_option_index": 0,
                "difficulty": "Easy",
                "explanation": "Unit testing verifies isolated code modules.",
            },
            headers=inst_headers,
        )
        assert q1_res.status_code == 201
        q1_id = q1_res.json()["id"]

        q2_res = client.post(
            f"/api/v1/courses/{course_id}/questions?topic_id=1",
            json={
                "statement": "What does cyclomatic complexity measure?",
                "options": ["Code length", "Line count", "Independent basis paths", "Execution time"],
                "correct_option_index": 2,
                "difficulty": "Medium",
                "explanation": "Cyclomatic complexity measures linear independent paths in control flow.",
            },
            headers=inst_headers,
        )
        assert q2_res.status_code == 201
        q2_id = q2_res.json()["id"]

        q3_res = client.post(
            f"/api/v1/courses/{course_id}/questions?topic_id=1",
            json={
                "statement": "Which IEEE standard governs software reviews and formal inspections?",
                "options": ["IEEE 829", "IEEE 1028", "IEEE 1044", "IEEE 1012"],
                "correct_option_index": 1,
                "difficulty": "Hard",
                "explanation": "IEEE 1028 defines standard processes for software reviews and inspections.",
            },
            headers=inst_headers,
        )
        assert q3_res.status_code == 201
        q3_id = q3_res.json()["id"]

        # Step 2: Instructor creates and publishes Quiz (FR-10)
        quiz_create_res = client.post(
            f"/api/v1/courses/{course_id}/quizzes",
            json={
                "title": "SQA Milestone Quiz",
                "description": "Comprehensive quiz on code quality standards.",
                "topic_id": 1,
                "question_ids": [q1_id, q2_id, q3_id],
                "is_published": False,
            },
            headers=inst_headers,
        )
        assert quiz_create_res.status_code == 201
        quiz_id = quiz_create_res.json()["id"]

        # Unpublished quiz cannot be viewed by student
        unpub_view = client.get(f"/api/v1/quizzes/{quiz_id}", headers=stud_headers)
        assert unpub_view.status_code == 400

        # Publish quiz
        pub_res = client.post(f"/api/v1/quizzes/{quiz_id}/publish?is_published=true", headers=inst_headers)
        assert pub_res.status_code == 200
        assert pub_res.json()["is_published"] is True

        # Step 3: Student retrieves student-safe Quiz view (FR-11)
        safe_res = client.get(f"/api/v1/quizzes/{quiz_id}", headers=stud_headers)
        assert safe_res.status_code == 200
        safe_data = safe_res.json()
        assert len(safe_data["questions"]) == 3
        for q in safe_data["questions"]:
            assert "correct_option_index" not in q
            assert "explanation" not in q

        # Step 4: Student submits answers - all correct (FR-13, NFR-08)
        submit_payload = {
            "answers": [
                {"question_id": q1_id, "selected_option_index": 0},
                {"question_id": q2_id, "selected_option_index": 2},
                {"question_id": q3_id, "selected_option_index": 1},
            ]
        }
        attempt_res = client.post(f"/api/v1/quizzes/{quiz_id}/attempts", json=submit_payload, headers=stud_headers)
        assert attempt_res.status_code == 201
        result_data = attempt_res.json()
        assert result_data["score"] == 1.0
        assert result_data["correct_answers"] == 3
        assert result_data["total_questions"] == 3
        attempt_id = result_data["attempt_id"]

        # Step 5: Student views attempt results with explanations (FR-14)
        view_res = client.get(f"/api/v1/attempts/{attempt_id}", headers=stud_headers)
        assert view_res.status_code == 200
        view_data = view_res.json()
        assert view_data["score"] == 1.0
        for ans in view_data["answers"]:
            assert ans["is_correct"] is True
            assert ans["explanation"] is not None

        # Step 6: Verify M3 Mastery & M5 Dashboard updated directly from M2 attempt (FR-16, FR-21)
        prog_res = client.get(f"/api/v1/courses/{course_id}/progress", headers=stud_headers)
        assert prog_res.status_code == 200
        prog_data = prog_res.json()

        # Topic 1 should now be Proficient (score 1.0)
        t1_prog = next(t for t in prog_data["topic_breakdown"] if t["topic_id"] == 1)
        t2_prog = next(t for t in prog_data["topic_breakdown"] if t["topic_id"] == 2)
        assert t1_prog["mastery_level"] == "Proficient"
        assert t1_prog["score"] == 1.0
        assert t2_prog["mastery_level"] == "Not Assessed"

        # 1 of 2 topics proficient -> 50% completion
        assert prog_data["completion_percentage"] == 50.0

        # Recent attempts reflects the M2 attempt
        assert len(prog_data["recent_attempts"]) == 1
        assert prog_data["recent_attempts"][0]["quiz_title"] == "SQA Milestone Quiz"

        # Step 7: Recommendations - Topic 2 is now unblocked because Topic 1 is Proficient (FR-18)
        recs = prog_data["recommended_topics"]
        assert len(recs) > 0
        assert recs[0]["topic_id"] == 2

        # Step 8: Verify Instructor Analytics updated from M2 attempt (FR-23, FR-24)
        # Mastery Distribution (FR-23)
        dist_res = client.get(f"/api/v1/courses/{course_id}/analytics/mastery-distribution", headers=inst_headers)
        assert dist_res.status_code == 200
        dist_data = dist_res.json()
        t1_dist = next(t for t in dist_data["topics"] if t["topic_id"] == 1)
        assert t1_dist["proficient_count"] == 1
        assert t1_dist["weak_count"] == 0

        # Question Answering Statistics (FR-24)
        qstats_res = client.get(f"/api/v1/courses/{course_id}/analytics/questions", headers=inst_headers)
        assert qstats_res.status_code == 200
        qstats_data = qstats_res.json()
        assert len(qstats_data["questions"]) == 3
        for stat in qstats_data["questions"]:
            assert stat["times_answered"] == 1
            assert stat["correct_percentage"] == 100.0


class TestM2DynamicPracticeQuizAndRemediation:
    """Test on-demand practice quiz generation and adaptive remediation."""

    def test_dynamic_practice_quiz_and_remediation_pipeline(self, client):
        """Practice quiz lifecycle:
        1. Create questions for Topic 2.
        2. Student requests on-demand practice quiz (FR-12).
        3. Student answers questions incorrectly.
        4. Verifies topic mastery becomes 'Weak' in M3 (FR-16).
        5. Verifies recommendation flags topic for remediation in M3/M4 (FR-18).
        """
        p_repo = get_progress_repository()
        a_repo = get_adaptive_repository()

        course_id = 600
        instructor_id = 1
        student_id = 101

        p_repo.set_course_owner(course_id=course_id, instructor_id=instructor_id)
        p_repo.enroll_student(student_id=student_id, course_id=course_id)
        a_repo.set_course_topics(
            course_id,
            [TopicRecommendationInput(topic_id=2, name="Security Verification", mastery_level="Not Assessed", score=0.0)],
        )

        inst_headers = {"Authorization": f"Bearer token-{instructor_id}-instructor"}
        stud_headers = {"Authorization": f"Bearer token-{student_id}-student"}

        # Author 3 questions for Topic 2 (needs >= min_responses=3 for evaluation)
        for i in range(3):
            client.post(
                f"/api/v1/courses/{course_id}/questions?topic_id=2",
                json={
                    "statement": f"Security question {i + 1}",
                    "options": ["A", "B"],
                    "correct_option_index": 0,
                    "difficulty": "Easy",
                },
                headers=inst_headers,
            )

        # Student requests dynamic practice quiz (FR-12)
        pq_res = client.post(
            f"/api/v1/courses/{course_id}/topics/2/practice-quiz?question_count=3",
            headers=stud_headers,
        )
        assert pq_res.status_code == 201
        pq_data = pq_res.json()
        assert pq_data["topic_id"] == 2
        assert len(pq_data["questions"]) == 3
        practice_quiz_id = pq_data["id"]

        # Student submits wrong answers for all questions
        answers = [{"question_id": q["id"], "selected_option_index": 1} for q in pq_data["questions"]]
        sub_res = client.post(
            f"/api/v1/quizzes/{practice_quiz_id}/attempts",
            json={"answers": answers},
            headers=stud_headers,
        )
        assert sub_res.status_code == 201
        assert sub_res.json()["score"] == 0.0

        # Verify M3 calculated mastery as Weak (FR-16)
        prog_res = client.get(f"/api/v1/courses/{course_id}/progress", headers=stud_headers)
        assert prog_res.status_code == 200
        prog_data = prog_res.json()
        t2_prog = next(t for t in prog_data["topic_breakdown"] if t["topic_id"] == 2)
        assert t2_prog["mastery_level"] == "Weak"
        assert t2_prog["score"] == 0.0

        # Verify remediation rationale in recommendations (FR-18)
        recs = prog_data["recommended_topics"]
        assert len(recs) > 0
        assert recs[0]["topic_id"] == 2
        assert "remediation" in recs[0]["rationale"].lower() or "practice" in recs[0]["rationale"].lower()


class TestM2AuthorizationAndSecurityBoundaries:
    """Verify security, authentication, and privacy contracts for Module 2 endpoints."""

    def test_unauthenticated_requests_rejected(self, client):
        """Unauthenticated requests to all protected M2 endpoints return HTTP 401."""
        endpoints = [
            ("POST", "/api/v1/courses/1/questions", {"statement": "Q", "options": ["A", "B"], "correct_option_index": 0, "difficulty": "Easy"}),
            ("PATCH", "/api/v1/questions/1", {"statement": "Updated"}),
            ("DELETE", "/api/v1/questions/1", None),
            ("GET", "/api/v1/questions/1", None),
            ("GET", "/api/v1/courses/1/questions", None),
            ("POST", "/api/v1/courses/1/quizzes", {"title": "Quiz", "question_ids": [1]}),
            ("POST", "/api/v1/quizzes/1/publish", None),
            ("GET", "/api/v1/courses/1/quizzes", None),
            ("GET", "/api/v1/quizzes/1", None),
            ("POST", "/api/v1/courses/1/topics/1/practice-quiz", None),
            ("POST", "/api/v1/quizzes/1/attempts", {"answers": [{"question_id": 1, "selected_option_index": 0}]}),
            ("GET", "/api/v1/attempts/1", None),
        ]
        for method, path, payload in endpoints:
            if method == "POST":
                res = client.post(path, json=payload)
            elif method == "PATCH":
                res = client.patch(path, json=payload)
            elif method == "DELETE":
                res = client.delete(path)
            else:
                res = client.get(path)
            assert res.status_code == 401, f"Expected 401 for unauthenticated {method} {path}, got {res.status_code}"

    def test_student_forbidden_from_instructor_actions(self, client):
        """Student persona receives 403 Forbidden on authoring endpoints (NFR-05)."""
        stud_headers = {"Authorization": "Bearer token-101-student"}
        res = client.post(
            "/api/v1/courses/1/questions",
            json={"statement": "Q", "options": ["A", "B"], "correct_option_index": 0, "difficulty": "Easy"},
            headers=stud_headers,
        )
        assert res.status_code == 403

    def test_course_ownership_enforcement(self, client):
        """Instructor cannot author questions for courses they do not own (TC-22-2)."""
        p_repo = get_progress_repository()
        p_repo.set_course_owner(course_id=700, instructor_id=1)  # Owned by Instructor 1

        unauthorized_inst = {"Authorization": "Bearer token-2-instructor"}  # Instructor 2
        res = client.post(
            "/api/v1/courses/700/questions",
            json={"statement": "Q", "options": ["A", "B"], "correct_option_index": 0, "difficulty": "Easy"},
            headers=unauthorized_inst,
        )
        assert res.status_code == 403

    def test_student_privacy_isolation_on_attempts(self, client):
        """Student cannot view another student's attempt results (NFR-06)."""
        p_repo = get_progress_repository()

        course_id = 800
        p_repo.set_course_owner(course_id=course_id, instructor_id=1)
        p_repo.enroll_student(student_id=101, course_id=course_id)
        p_repo.enroll_student(student_id=102, course_id=course_id)

        inst_headers = {"Authorization": "Bearer token-1-instructor"}
        stud_101 = {"Authorization": "Bearer token-101-student"}
        stud_102 = {"Authorization": "Bearer token-102-student"}

        # Instructor creates question & quiz
        q_res = client.post(
            f"/api/v1/courses/{course_id}/questions?topic_id=1",
            json={"statement": "Privacy Q", "options": ["A", "B"], "correct_option_index": 0, "difficulty": "Easy"},
            headers=inst_headers,
        )
        quiz_res = client.post(
            f"/api/v1/courses/{course_id}/quizzes",
            json={"title": "Privacy Quiz", "question_ids": [q_res.json()["id"]], "is_published": True},
            headers=inst_headers,
        )
        quiz_id = quiz_res.json()["id"]

        # Student 101 takes quiz
        sub_res = client.post(
            f"/api/v1/quizzes/{quiz_id}/attempts",
            json={"answers": [{"question_id": q_res.json()["id"], "selected_option_index": 0}]},
            headers=stud_101,
        )
        attempt_id = sub_res.json()["attempt_id"]

        # Student 102 tries to view Student 101's attempt -> 403 Forbidden
        view_res = client.get(f"/api/v1/attempts/{attempt_id}", headers=stud_102)
        assert view_res.status_code == 403


class TestM2ValidationAndDefensiveScoring:
    """Verify input validation, boundary constraints, and defensive error handling (FR-25)."""

    def test_question_creation_validation_bounds(self, client):
        """BVA validation: statement bounds, option count 2-5, index within range."""
        inst_headers = {"Authorization": "Bearer token-1-instructor"}
        p_repo = get_progress_repository()
        p_repo.set_course_owner(course_id=1, instructor_id=1)

        # 1 option -> 422
        res1 = client.post(
            "/api/v1/courses/1/questions",
            json={"statement": "Q", "options": ["Single"], "correct_option_index": 0, "difficulty": "Easy"},
            headers=inst_headers,
        )
        assert res1.status_code == 422

        # 6 options -> 422
        res2 = client.post(
            "/api/v1/courses/1/questions",
            json={"statement": "Q", "options": ["1", "2", "3", "4", "5", "6"], "correct_option_index": 0, "difficulty": "Easy"},
            headers=inst_headers,
        )
        assert res2.status_code == 422

        # Out-of-bounds index -> 422
        res3 = client.post(
            "/api/v1/courses/1/questions",
            json={"statement": "Q", "options": ["A", "B"], "correct_option_index": 5, "difficulty": "Easy"},
            headers=inst_headers,
        )
        assert res3.status_code == 422

    def test_quiz_submission_defensive_checks(self, client):
        """Defensive checks on submission: duplicate questions, foreign questions, out of bounds."""
        p_repo = get_progress_repository()
        p_repo.set_course_owner(course_id=1, instructor_id=1)
        p_repo.enroll_student(student_id=101, course_id=1)

        inst_headers = {"Authorization": "Bearer token-1-instructor"}
        stud_headers = {"Authorization": "Bearer token-101-student"}

        q_res = client.post(
            "/api/v1/courses/1/questions",
            json={"statement": "Q", "options": ["A", "B"], "correct_option_index": 0, "difficulty": "Easy"},
            headers=inst_headers,
        )
        qid = q_res.json()["id"]

        quiz_res = client.post(
            "/api/v1/courses/1/quizzes",
            json={"title": "Defensive Quiz", "question_ids": [qid], "is_published": True},
            headers=inst_headers,
        )
        quiz_id = quiz_res.json()["id"]

        # Duplicate question IDs in submission -> 400
        dup_res = client.post(
            f"/api/v1/quizzes/{quiz_id}/attempts",
            json={"answers": [
                {"question_id": qid, "selected_option_index": 0},
                {"question_id": qid, "selected_option_index": 0},
            ]},
            headers=stud_headers,
        )
        assert dup_res.status_code == 400
        assert "duplicate" in str(dup_res.json()).lower()

        # Foreign question ID -> 400
        foreign_res = client.post(
            f"/api/v1/quizzes/{quiz_id}/attempts",
            json={"answers": [{"question_id": 9999, "selected_option_index": 0}]},
            headers=stud_headers,
        )
        assert foreign_res.status_code == 400
        assert "does not belong" in str(foreign_res.json()).lower()

        # Out-of-bounds selected option index -> 422
        oob_res = client.post(
            f"/api/v1/quizzes/{quiz_id}/attempts",
            json={"answers": [{"question_id": qid, "selected_option_index": 99}]},
            headers=stud_headers,
        )
        assert oob_res.status_code == 422
