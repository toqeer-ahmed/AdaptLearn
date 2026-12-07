# Requirements Traceability Matrix (RTM)

> **Document Status**: Final M3 Baseline (reconciled with `docs/requirements.md`)<br>
> **Project**: AdaptLearn<br>
> **Course**: Software Quality Assurance (SE431)<br>
> **Source Baseline**: `docs/requirements.md` (Transferred from Official Milestone 1 Report §4.1–§5.2)<br>
> **Evidence Cutoff**: 493 automated backend tests passing (Pytest 9.2.0, Python 3.12.16); line coverage 95% (2,994 statements, after the FND-006 fix `fdbdb31`)

---

## 1. Traceability Overview

The Requirements Traceability Matrix (RTM) establishes bidirectional traceability across all phases of the AdaptLearn engineering lifecycle. It links every baseline functional requirement (FR-01 through FR-25) and non-functional requirement (NFR-01 through NFR-21) to its architectural implementation file, automated test case, and verified execution status.

In accordance with `AGENTS.md` (Zero Fabrication Policy), requirements are marked as **Verified** only when accompanied by actual, passing automated test execution evidence. Requirements whose production code exists but whose tests are missing or failing are **Partially Verified**. Unbuilt requirements are **Not Implemented**, and unexecuted tests are labeled **Not Verified**.

---

## 2. Functional Requirements Traceability Matrix

| Requirement ID | Requirement Description | Source Baseline | Module & Owner | Implementation Reference | Test Case ID | Verification Status | Evidence Reference |
| :---: | :--- | :--- | :---: | :--- | :--- | :---: | :--- |
| **FR-01** | User registration with name, unique email, password, role (Student/Instructor). | M1 §4.1 | M1 (Hiba / Core) | `backend/app/api/v1/endpoints/auth.py`<br>`backend/app/services/auth_service.py`<br>`backend/app/repositories/user_repository.py` | TC-01-1, TC-01-2, TC-01-3 | **Verified** | `backend/tests/unit/test_security_auth.py::TestUserRegistrationApi` (9 tests passed: valid creation, duplicate 409 rejection, field validation) |
| **FR-02** | User login and logout with JWT session tokens. | M1 §4.1 | M1 (Hiba / Core) | `backend/app/api/v1/endpoints/auth.py`<br>`backend/app/services/auth_service.py`<br>`backend/app/core/security.py` | TC-02-1, TC-02-2, TC-02-3 | **Verified** | `backend/tests/unit/test_security_auth.py::TestUserLoginApi` (3 tests passed: token issuance, generic 401 on invalid pass/email) |
| **FR-03** | Server-side role-based access control per course and user role. | M1 §4.1 | Cross-Cutting | `backend/app/core/auth.py`<br>`backend/app/api/v1/endpoints/analytics.py`<br>`backend/app/api/v1/endpoints/progress.py` | TC-03-1, TC-03-2, TC-22-2 | **Verified** | `tests/integration/test_instructor_analytics_api.py::TestInstructorAccessControl::test_student_calling_instructor_endpoint_rejected_tc_03_1`<br>`tests/integration/test_instructor_analytics_api.py::TestInstructorAccessControl::test_wrong_instructor_calling_course_rejected_tc_22_2` |
| **FR-04** | Student enrolment in a course with a course code given by the instructor, and view of enrolled courses. | M1 §4.1 | M1 (Hiba) | `backend/app/api/v1/endpoints/courses.py`<br>`backend/app/services/course_service.py`<br>`backend/app/repositories/course_repository.py`<br>`backend/app/models/course.py` | TC-04-1, TC-04-2, TC-04-3 | **Verified** | `tests/integration/test_course_api.py::TestEnrollmentApi::test_student_enrollment_lifecycle`<br>`tests/integration/test_course_api.py::TestEnrollmentApi::test_student_enrollment_privacy_nfr06`<br>`tests/integration/test_course_api.py::TestEnrollmentApi::test_enrollment_in_archived_course_rejected_400`<br>`tests/unit/test_course_service.py::TestEnrollmentOperations` (7 tests: success, non-student rejected, duplicate rejected, archived rejected, mismatched course code rejected, listing privacy) |
| **FR-05** | Instructor create, edit, archive courses. Archived courses are not offered for enrolment. | M1 §4.1 | M1 (Hiba) | `backend/app/api/v1/endpoints/courses.py`<br>`backend/app/services/course_service.py`<br>`backend/app/repositories/course_repository.py`<br>`backend/app/models/course.py` | TC-05-1, TC-05-2 | **Verified** | `tests/integration/test_course_api.py::TestCourseManagementApi::test_create_course_success_as_instructor`<br>`tests/integration/test_course_api.py::TestCourseManagementApi::test_update_course_as_owner`<br>`tests/integration/test_course_api.py::TestCourseManagementApi::test_update_course_forbidden_for_non_owner_403`<br>`tests/integration/test_course_api.py::TestCourseManagementApi::test_archive_and_publish_course_lifecycle`<br>`tests/integration/test_course_api.py::TestCourseManagementApi::test_archived_course_visibility_policy`<br>`tests/unit/test_course_service.py::TestCourseOperations::test_archiving_and_publishing_lifecycle`<br>`tests/unit/test_course_service.py::TestCourseOperations::test_archived_course_read_only_access_rules` |
| **FR-06** | Instructor create, edit, delete topics within a course, with sequential order. | M1 §4.1 | M1 (Hiba) | `backend/app/api/v1/endpoints/courses.py`<br>`backend/app/services/course_service.py`<br>`backend/app/repositories/course_repository.py`<br>`backend/app/models/course.py` | TC-06-1, TC-06-2 | **Verified** | `tests/integration/test_course_api.py::TestTopicManagementApi::test_create_and_list_topics`<br>`tests/integration/test_course_api.py::TestTopicManagementApi::test_update_topic_as_owner`<br>`tests/integration/test_course_api.py::TestTopicManagementApi::test_atomic_topic_reordering`<br>`tests/integration/test_course_api.py::TestTopicManagementApi::test_delete_topic_success_and_safety_checks`<br>`tests/unit/test_course_service.py::TestTopicOperations::test_atomic_topic_reordering`<br>`tests/unit/test_course_service.py::TestTopicOperations::test_delete_topic_success`<br>`tests/unit/test_course_service.py::TestTopicOperations::test_delete_topic_rejected_when_quiz_questions_exist` |
| **FR-07** | Define topic prerequisites and reject circular dependencies (self-prerequisite, cycles, cross-course topics). | M1 §4.1 | M1 (Hiba) | `backend/app/api/v1/endpoints/courses.py`<br>`backend/app/services/course_service.py`<br>`backend/app/models/course.py` (`Course.add_prerequisite`) | TC-07-1 to TC-07-4 | **Verified** | `tests/integration/test_course_api.py::TestPrerequisiteManagementApi::test_prerequisite_addition_and_cycle_prevention`<br>`tests/integration/test_course_api.py::TestPrerequisiteManagementApi::test_duplicate_prerequisite_edge_rejected_409`<br>`tests/unit/test_course_service.py::TestTopicOperations::test_prerequisite_graph_and_cycle_detection`<br>`tests/unit/test_course_models.py::TestM1CourseModels::test_self_prerequisite_rejection`<br>`tests/unit/test_course_models.py::TestM1CourseModels::test_circular_dependency_rejection`<br>`tests/unit/test_course_models.py::TestM1CourseModels::test_cross_course_prerequisite_rejection` |
| **FR-08** | MCQ question management (2-5 options, 1 correct, difficulty, topic). | M1 §4.2 | M2 (Mustajaab) | `backend/app/models/quiz.py`<br>`backend/app/repositories/quiz_repository.py`<br>`backend/app/schemas/quiz.py`<br>`backend/app/services/quiz_service.py`<br>`backend/app/api/v1/endpoints/quizzes.py` | TC-08-1 to TC-08-3 | **Verified** | `backend/tests/unit/test_quiz_repository.py` (9 tests), `backend/tests/unit/test_quiz_schemas.py` (18 tests), `backend/tests/unit/test_quiz_service.py` (14 tests), `backend/tests/integration/test_quiz_api.py` (4 tests) |
| **FR-09** | Soft-delete answered questions (`is_active = false`). | M1 §4.2 | M2 (Mustajaab) | `backend/app/models/quiz.py`<br>`backend/app/repositories/quiz_repository.py`<br>`backend/app/services/quiz_service.py` | TC-09-1, TC-09-2 | **Verified** | `backend/tests/unit/test_quiz_repository.py::TestQuizRepositoryQuestionManagement::test_question_hard_delete_when_unanswered`<br>`backend/tests/unit/test_quiz_repository.py::TestQuizRepositoryQuestionManagement::test_question_soft_delete_when_answered`<br>`backend/tests/unit/test_quiz_service.py::TestQuizServiceQuestionBank::test_delete_question_soft_delete_when_answered` |
| **FR-10** | Instructor create quiz from question bank, publish/unpublish. | M1 §4.2 | M2 (Mustajaab) | `backend/app/models/quiz.py`<br>`backend/app/repositories/quiz_repository.py`<br>`backend/app/services/quiz_service.py`<br>`backend/app/api/v1/endpoints/quizzes.py` | TC-10-1, TC-10-2 | **Verified** | `backend/tests/unit/test_quiz_repository.py::TestQuizRepositoryQuizManagement::test_quiz_creation_and_question_association`<br>`backend/tests/unit/test_quiz_repository.py::TestQuizRepositoryQuizManagement::test_quiz_publish_toggle`<br>`backend/tests/unit/test_quiz_service.py::TestQuizServiceQuizManagement::test_create_and_publish_quiz`<br>`backend/tests/unit/test_quiz_service.py::TestQuizServiceQuizManagement::test_publish_empty_quiz_rejected` |
| **FR-11** | Enrolled student start attempt on published quiz. | M1 §4.2 | M2 (Mustajaab) | `backend/app/schemas/quiz.py`<br>`backend/app/services/quiz_service.py`<br>`backend/app/api/v1/endpoints/quizzes.py` | TC-11-1 to TC-11-3 | **Verified** | `backend/tests/unit/test_quiz_schemas.py::TestQuizSchemas::test_quiz_student_safe_response`<br>`backend/tests/unit/test_quiz_service.py::TestQuizServiceQuizManagement::test_get_quiz_for_taking_student_safe_strips_answers`<br>`backend/tests/unit/test_quiz_service.py::TestQuizServiceQuizManagement::test_get_quiz_for_taking_unenrolled_student_rejected`<br>`backend/tests/integration/test_quiz_api.py::TestQuizApiTakingAndGrading::test_end_to_end_quiz_lifecycle` |
| **FR-12** | Enrolled student start practice quiz for topic with active questions. | M1 §4.2 | M2 (Mustajaab) | `backend/app/repositories/quiz_repository.py`<br>`backend/app/services/quiz_service.py`<br>`backend/app/api/v1/endpoints/quizzes.py` | TC-12-1, TC-12-2 | **Verified** | `backend/tests/unit/test_quiz_repository.py::TestQuizRepositoryQuestionManagement::test_get_active_questions_by_topic`<br>`backend/tests/unit/test_quiz_service.py::TestQuizServiceQuizManagement::test_create_practice_quiz_success` |
| **FR-13** | Student submit attempt with automated grading in single transaction. | M1 §4.2 | M2 (Mustajaab) | `backend/app/services/quiz_service.py`<br>`backend/app/repositories/quiz_repository.py`<br>`backend/app/api/v1/endpoints/quizzes.py` | TC-13-1 to TC-13-5 | **Verified** | `backend/tests/unit/test_quiz_service.py::TestQuizServiceSubmissionAndGrading::test_submit_quiz_attempt_scoring_and_atomic_persistence`<br>`backend/tests/unit/test_quiz_scoring.py` (11 basis path & defensive tests passed)<br>`backend/tests/integration/test_quiz_api.py::TestQuizApiTakingAndGrading::test_end_to_end_quiz_lifecycle` |
| **FR-14** | Display attempt results (score, student answer, correct answer, explanation). | M1 §4.2 | M2 (Mustajaab) | `backend/app/schemas/quiz.py`<br>`backend/app/services/quiz_service.py`<br>`backend/app/api/v1/endpoints/quizzes.py` | TC-14-1, TC-14-2 | **Verified** | `backend/tests/unit/test_quiz_service.py::TestQuizServiceSubmissionAndGrading::test_get_attempt_result_privacy_enforcement`<br>`backend/tests/unit/test_quiz_scoring.py::TestBasisPathScoring::test_basis_path_1_all_correct_scoring`<br>`backend/tests/integration/test_quiz_api.py::TestQuizApiTakingAndGrading::test_end_to_end_quiz_lifecycle` |
| **FR-15** | Store submitted attempt history and let student view course attempt history. | M1 §4.2 / §4.5 | M5 (Toqeer) | `backend/app/api/v1/endpoints/progress.py`<br>`backend/app/services/progress_service.py`<br>`backend/app/repositories/progress_repository.py` | TC-15-1, TC-15-2 | **Verified** | `tests/unit/test_progress_service.py::TestAttemptHistoryPagination`<br>`tests/integration/test_progress_api.py::TestStudentAttemptHistoryEndpoint` |
| **FR-16** | Recalculate mastery score after attempt (difficulty-weighted over recent N responses). | M1 §4.3 | M3 (Toqeer) | `backend/app/engine/mastery_calculator.py`<br>`backend/app/services/adaptive_service.py`<br>`backend/app/api/v1/endpoints/adaptive.py` | TC-16-1, TC-16-2, TC-16-4 | **Verified** | `tests/unit/test_mastery_calculator.py` (16 tests passed)<br>`tests/integration/test_adaptive_api.py::TestRecalculateMasteryEndpoint` |
| **FR-17** | Classify mastery score (Weak, Developing, Proficient, Not Assessed). | M1 §4.3 | M3 (Toqeer) | `backend/app/engine/mastery_policy.py` | TC-17-1 to TC-17-4 | **Verified** | `tests/unit/test_mastery_policy.py` (12 tests passed: boundaries 0.49, 0.50, 0.79, 0.80, min_responses=3) |
| **FR-18** | Generate ordered list of recommended topics (Weak before Developing, Proficient excluded, prerequisite constraints). Covers the M4 learning-path endpoint, which has no separate requirement ID in `docs/requirements.md`. | M1 §4.4 | M4/M3 (Hiba, Toqeer) | `backend/app/engine/recommendation_strategy.py`<br>`backend/app/services/adaptive_service.py`<br>`backend/app/services/learning_path_service.py`<br>`backend/app/api/v1/endpoints/adaptive.py`<br>`backend/app/api/v1/endpoints/learning_paths.py` | TC-18-1 to TC-18-6 | **Verified** | `tests/unit/test_recommendation_strategy.py` (18 tests passed: TC-18-1..TC-18-6)<br>`tests/integration/test_adaptive_api.py::TestRecommendationsEndpoint`<br>`tests/unit/test_personalized_recommendations.py::TestRecommendationsArePersonalized` (FND-06 fix, per-student mastery)<br>`tests/unit/test_learning_path_service.py::TestLearningPathServiceCalculations::test_topic_locked_when_prerequisite_not_proficient`<br>`tests/unit/test_learning_path_service.py::TestLearningPathServiceCalculations::test_recommendation_tagging_from_engine`<br>`tests/integration/test_learning_path_api.py::TestPrerequisiteLocking::test_chain_locked_when_first_prerequisite_not_proficient`<br>`tests/integration/test_learning_path_api.py::TestRecommendationTagging::test_weak_topic_recommended_before_developing` |
| **FR-19** | Display mastery score, level and cause rationale for each recommended topic. Covers the learning-path response. | M1 §4.4 | M4/M3 (Hiba, Toqeer) | `backend/app/engine/recommendation_strategy.py`<br>`backend/app/schemas/adaptive.py`<br>`backend/app/schemas/learning_path.py` | TC-19-1, TC-19-2 | **Verified** | `tests/unit/test_recommendation_strategy.py::TestPrerequisiteAndBoundaryEdgeCases::test_recommendation_rationale_non_empty`<br>`tests/integration/test_adaptive_api.py::TestRecommendationsEndpoint::test_get_recommendations_tc_18_3_scenario`<br>`tests/unit/test_learning_path_schemas.py::TestTopicPathItemSchema::test_topic_path_item_with_recommendation_and_rationale`<br>`tests/unit/test_learning_path_service.py::TestLearningPathServiceCalculations::test_recommendation_tagging_from_engine` |
| **FR-20** | Instructor view and change course adaptive parameters (N, weights, thresholds, min responses). | M1 §4.3 | M3 (Toqeer) | `backend/app/api/v1/endpoints/adaptive.py`<br>`backend/app/services/adaptive_service.py`<br>`backend/app/schemas/adaptive.py` | TC-20-1, TC-20-2 | **Verified** | `tests/unit/test_mastery_calculator.py::TestConfigurabilityAndValidation::test_custom_parameters_via_mastery_parameters`<br>`tests/integration/test_adaptive_api.py::TestAdaptiveSettingsEndpoints` |
| **FR-21** | Student dashboard with course topic mastery, recommended topics, and recent attempts. | M1 §4.5 | M5 (Toqeer) | `backend/app/api/v1/endpoints/progress.py`<br>`backend/app/services/progress_service.py`<br>`backend/app/schemas/progress.py` | TC-21-1, TC-21-2 | **Verified** | `tests/unit/test_progress_service.py::TestCompletionPercentage`<br>`tests/unit/test_progress_service.py::TestTC212StudentWithNoAttempts`<br>`tests/integration/test_progress_api.py::TestStudentProgressEndpoint` |
| **FR-22** | Instructor view enrolled student roster with topic mastery matrix. | M1 §4.5 | M5 (Toqeer) | `backend/app/api/v1/endpoints/analytics.py`<br>`backend/app/services/analytics_service.py`<br>`backend/app/schemas/analytics.py` | TC-22-1, TC-22-2 | **Verified** | `tests/unit/test_analytics_service.py::TestStudentRosterMatrix::test_student_roster_matrix`<br>`tests/integration/test_instructor_analytics_api.py::TestInstructorAnalyticsEndpoints::test_get_student_roster_authorized_instructor` |
| **FR-23** | Instructor view course topic mastery distribution (student counts per level). | M1 §4.5 | M5 (Toqeer) | `backend/app/api/v1/endpoints/analytics.py`<br>`backend/app/services/analytics_service.py`<br>`backend/app/schemas/analytics.py` | TC-23-1, TC-23-2 | **Verified** | `tests/unit/test_analytics_service.py::TestMasteryDistributionAggregation::test_mastery_distribution_counts`<br>`tests/integration/test_instructor_analytics_api.py::TestInstructorAnalyticsEndpoints::test_get_mastery_distribution_authorized_instructor` |
| **FR-24** | Instructor view question performance statistics (answer counts, percentage correct). | M1 §4.5 | M5 (Toqeer) | `backend/app/api/v1/endpoints/analytics.py`<br>`backend/app/services/analytics_service.py`<br>`backend/app/schemas/analytics.py` | TC-24-1, TC-24-2 | **Verified** | `tests/unit/test_analytics_service.py::TestQuestionStatistics::test_question_statistics_calculation`<br>`tests/unit/test_analytics_service.py::TestQuestionStatistics::test_question_statistics_boundary_zero_answers_tc_24_2`<br>`tests/integration/test_instructor_analytics_api.py::TestInstructorAnalyticsEndpoints::test_get_question_stats_authorized_instructor` |
| **FR-25** | Server-side user input validation with clear descriptive error messages. | M1 §4.6 | Cross-Cutting | `backend/app/schemas/quiz.py`<br>`backend/app/schemas/adaptive.py`<br>`backend/app/schemas/progress.py`<br>`backend/app/schemas/analytics.py` | TC-25-1 to TC-25-3 | **Verified** | `backend/tests/unit/test_quiz_schemas.py` (18 boundary tests passed), `tests/integration/test_adaptive_api.py::TestAdaptiveSettingsEndpoints::test_update_adaptive_settings_rejects_inverted_thresholds` |

---

## 3. Non-Functional Requirements Traceability Matrix

| Requirement ID | Category | Requirement Description | Implementation Reference | Verification Mechanism | Verification Status | Evidence Reference |
| :---: | :---: | :--- | :--- | :--- | :---: | :--- |
| **NFR-01** | Performance | 95% of ordinary requests complete within 2s with 50 concurrent users. | Infrastructure / Deployment | Locust load test harness | **Not Verified** | Awaiting production container environment & load test setup. Load test results: no evidence yet (RSK-017) |
| **NFR-02** | Performance | Grading and mastery recalculation for up to 30 questions completes within 3s. | `backend/app/engine/mastery_calculator.py` | Benchmark test suite | **Not Verified** | Single attempt runs in <10ms; formal 30-question load benchmark pending (RSK-017) |
| **NFR-03** | Security | Passwords stored only as salted bcrypt hashes; never logged or returned. | `backend/app/core/security.py` | Bcrypt salt & hash verification tests | **Verified** | `backend/tests/unit/test_security_auth.py::TestPasswordHashingAndBcrypt` (3 tests passed: 12-round salt, unique hashes, safe verification) |
| **NFR-04** | Security | Sessions use signed tokens with expiry; reject invalid or expired tokens. | `backend/app/core/security.py`<br>`backend/app/core/auth.py` | Cryptographic JWT token & header tests | **Verified** | `backend/tests/unit/test_security_auth.py::TestJwtCryptographicPrimitives` (5 tests passed)<br>`backend/tests/unit/test_auth.py` (20 tests passed) |
| **NFR-05** | Security / Arch | Server-side access control on all endpoints; pure engine isolation (zero web/ORM imports). | `backend/app/core/auth.py`<br>`backend/app/engine/` | Role check integration tests & AST architecture scanner | **Verified** | `tests/architecture/test_layers.py` (12 tests passed: zero framework imports in `app/engine/`)<br>`tests/integration/test_instructor_analytics_api.py` |
| **NFR-06** | Privacy | Student results and mastery visible only to that student and course instructor. | `backend/app/api/v1/endpoints/progress.py`<br>`backend/app/services/progress_service.py` | Multi-tenant privacy integration tests | **Partially Verified** | `tests/integration/test_progress_api.py::TestStudentProgressEndpoint::test_get_progress_forbidden_cross_student_access` (progress and mastery, API level)<br>`tests/unit/test_quiz_service.py::TestQuizServiceSubmissionAndGrading::test_get_attempt_result_privacy_enforcement` (attempt results, service level)<br>Not covered: cross-student access to `GET /courses/{id}/attempts` (attempt history). No test checks it. The earlier reference `test_student_cannot_view_other_student_attempts` did not exist. |
| **NFR-07** | Security | Parameterized queries via ORM against SQL injection; no committed repository secrets. | Repository layer & `.gitignore` | AST import verification & Git history check | **Verified** | Confirmed zero raw SQL string interpolations; `.env` excluded via `.gitignore` (lines 53 to 57); `git log --all -- backend/.env .env` returns no commits |
| **NFR-08** | Reliability | Atomic transaction for quiz submission, responses, and mastery updates under serial and concurrent load. | `backend/app/services/quiz_service.py`<br>`backend/app/repositories/quiz_repository.py`<br>`backend/app/repositories/progress_repository.py` | SQLAlchemy session transaction & ThreadPoolExecutor concurrency tests | **Verified** | `backend/tests/unit/test_quiz_service.py::TestQuizServiceSubmissionAndGrading::test_submit_quiz_attempt_scoring_and_atomic_persistence`<br>`backend/tests/unit/test_quiz_scoring.py::TestScoringBoundaryAndDefensivePaths::test_atomic_transaction_rollback_on_persistence_error`<br>`backend/tests/integration/test_concurrency.py` (5 multithreaded concurrency tests passed) |
| **NFR-09** | Data Integrity | Database schema enforces referential integrity and uniqueness constraints. | `backend/app/models/`<br>`backend/app/db/session.py` | Relational model DDL & constraint tests | **Verified** | `backend/tests/unit/test_persistence.py` (14 tests passed, verifying uniqueness and relational integrity) |
| **NFR-10** | Reliability | Deterministic mastery and recommendation calculations (no stochastic or non-repeatable logic). | `backend/app/engine/mastery_calculator.py`<br>`backend/app/engine/recommendation_strategy.py` | Algorithmic unit tests with identical inputs | **Verified** | `tests/unit/test_mastery_calculator.py`<br>`tests/unit/test_recommendation_strategy.py::TestTC18M1BaselineScenarios::test_tc_18_4_determinism_and_name_tie_breaking` |
| **NFR-11** | Compliance | Adaptive engine rules documented in repo; zero external AI service dependency. | `backend/app/engine/`<br>`docs/requirements.md`<br>`docs/decisions.md` | Codebase inspection & architecture tests | **Verified** | `tests/architecture/test_layers.py` passes with zero third-party AI or network dependencies |
| **NFR-12** | Usability | Student can log in, start quiz, and view results without assistance. | Frontend UI | Peer walkthrough evaluation | **Not Verified** | Pending peer walkthrough (RSK-017). No evidence yet |
| **NFR-13** | Usability | Responsive user interface down to 360px viewport across Chrome, Firefox, Edge. | Frontend UI | Cross-browser viewport tests | **Not Verified** | No cross-browser viewport run recorded (RSK-017). No evidence yet |
| **NFR-14** | Reliability | Plain language error messages with no internal stack traces exposed; structured logging. | `backend/app/core/errors.py`<br>`backend/app/core/logging.py`<br>FastAPI exception handlers | Centralized error handler & logging security tests | **Verified** | `backend/tests/unit/test_logging.py` (12 tests passed: `TestExceptionHandlerLogging`, `TestSensitiveDataRedactionFilter`). Open item: quiz submission error detail still includes raw exception text (CAPA-M3-08, RSK-015) |
| **NFR-15** | Architecture | Clean layered architecture (`Router -> Service -> Repository -> Engine`) and GoF Design Patterns (Strategy, Repository, Factory Method). | `backend/app/` layered packages & `backend/app/engine/recommendation_strategy.py` | AST architecture scanner & Unit tests | **Verified** | `tests/architecture/test_layers.py` (12 tests passed), `tests/unit/test_recommendation_strategy.py` (18 tests passed) |
| **NFR-16** | Code Quality | Backend passes Ruff linting and formatting with zero errors. | `ruff.toml` / repository config | Static analysis tool execution | **Verified** | Clean Ruff execution across backend modules (`ruff check .`, M3 audit §2) |
| **NFR-17** | Testing | Pytest suite achieving >= 80% line coverage of business logic by submission. | `backend/tests/` | Pytest coverage tool (`pytest-cov`) | **Verified** | 493 automated tests passing; 95% line coverage at the final build. Per-file engine coverage (measured at `c03d184`, engine unchanged since): 95% to 98% (`docs/sqa/GQM.md`, §3) |
| **NFR-18** | CI/CD | GitHub Actions workflow runs linter and full test suite on every pull request. | `.github/workflows/ci.yml` | GitHub Actions execution status | **Verified** | Workflow configured for automated pull request gating (`ci.yml` runs on all branches since `68e85a4`); branch protection on `main` (CAPA-M3-09) |
| **NFR-19** | Documentation | OpenAPI documentation generated automatically; local setup guide provided. | FastAPI OpenAPI & `README.md` | Interactive documentation (`/docs`) & docs review | **Verified** | Verified interactive OpenAPI UI generated at `/docs` with detailed schema descriptions |
| **NFR-20** | Config | Environment settings provided via environment variables excluded from Git. | `backend/app/core/config.py` | Pydantic Settings inspection | **Verified** | `Settings` class loads from `.env`; default fallback values configured safely |
| **NFR-21** | Maintainability | Database structure managed via versioned migration scripts in repository. | `backend/alembic/`<br>`backend/alembic.ini`<br>`backend/alembic/versions/7b925b02d747_initial_schema.py`<br>`backend/alembic/versions/64efac80ab14_add_m1_course_topic_tables.py` | Alembic migration automated test suite | **Verified** | `backend/tests/unit/test_migrations.py` (8 automated tests passed: fresh upgrade, ORM schema parity, idempotency, downgrade/reupgrade, safe stamping) |

---

## 4. System Core Requirements

| Requirement ID | Requirement Description | Source Document | Module | Implementation Reference | Test Case ID | Verification Status | Evidence Reference |
| :---: | :--- | :--- | :---: | :--- | :---: | :---: | :--- |
| **REQ-SYS-001** | System Health and Readiness Monitoring | Project Initialization | Core | `backend/app/api/v1/endpoints/health.py` | `TC-SYS-HEALTH` | **Verified** | `backend/tests/test_health.py` (3 tests passed: root `/`, `/health`, schema response) |

---

## 5. Traceability Status Summary

Counts are taken from the status column of the tables in Sections 2 to 4 (47 rows).

- **Total Requirements Documented**: 47 (25 Functional, 21 Non-Functional, 1 Core System)
- **Verified Requirements**: 42 (89.4%)
  - FR: FR-01 to FR-25 (25 FRs)
  - NFR: NFR-03, NFR-04, NFR-05, NFR-07, NFR-08, NFR-09, NFR-10, NFR-11, NFR-14, NFR-15, NFR-16, NFR-17, NFR-18, NFR-19, NFR-20, NFR-21 (16 NFRs)
  - Core: REQ-SYS-001 (1 Core)
- **Partially Verified Requirements**: 1 (2.1%)
  - NFR-06 (privacy): attempt-history endpoint cross-student access has no test
- **Not Implemented / Pending Modules**: 0 (0.0%). FR-04 to FR-07 were Not Implemented in the M2 RTM. They are implemented and verified in this baseline.
- **Not Verified (Awaiting Execution/Environment)**: 4 (8.5%)
  - NFR-01, NFR-02 (Load and performance testing harness)
  - NFR-12, NFR-13 (Frontend peer usability and viewport testing)
- **Blocked**: 0 (0.0%)

Check: 42 + 1 + 0 + 4 + 0 = 47.

---

## 6. Verification Runs

Commands were run from `backend/` with `-p no:cacheprovider` on branch `feature/m3-risk-rtm` (HEAD `035a29f`).

| Scope | Command | Result |
| :--- | :--- | :--- |
| Course files (FR-04 to FR-07) | `pytest tests/integration/test_course_api.py tests/unit/test_course_service.py tests/unit/test_course_schemas.py tests/unit/test_course_models.py -q` | `85 passed, 1 warning in 7.43s` |
| Learning-path files (FR-18, FR-19) | `pytest tests/unit/test_learning_path_service.py tests/integration/test_learning_path_api.py tests/unit/test_learning_path_schemas.py -q` | `46 passed, 1 warning in 7.86s` |
| Defect traceability tests | See Section 7 | 4 of 4 passed |
| Every test ID cited in the RTM (52 targets: 18 whole files and 34 node IDs) | `pytest <targets> -q` run once from `backend/` | `280 passed, 2 warnings in 24.82s` |
| Whole suite, before R3/R4 (this branch, `035a29f`) | `pytest tests -q` | `440 passed, 4 warnings in 44.77s` |
| Whole suite, final build (`main` after R3 and R4, `7f1808a`, temporary C901 ignores removed) | `pytest tests -q --cov=app` | `489 passed, 6 warnings in 49.48s`; coverage 95% |
| Whole suite after the FND-006 fix (`fdbdb31`) | `pytest tests -q --cov=app` | `493 passed, 6 warnings`; coverage 95% (2,994 statements) |

The 49 extra tests in the final build are the R3 (20) and R4 (29) characterization tests. They pin quiz-submission (FR-13) and learning-path (FR-18, FR-19) behaviour.

All test IDs in this RTM were checked with `pytest --collect-only` on 7 Dec 2026: 0 unresolved.

---

## 7. Defect Traceability

Each M3 defect is linked to its fix commit and to the regression test that guards it. Each test name was found by grep and run in this update.

| Defect | Fix commit | Regression test | Run result |
| :--- | :--- | :--- | :--- |
| **FND-35**: `/auth/me` returned a synthetic profile for a missing user (S1). | RED test `b0138ae`; fix `f60c1d4` | `backend/tests/integration/test_batch1_security.py::TestFND35AuthMeMissingUser` | 1 passed |
| **Failure-injection defect**: a database error during authentication returned a plain-text 500 instead of the JSON envelope (NFR-14). | Strict xfail `32176c1`; fix `c73215d` | `backend/tests/integration/test_failure_injection.py::TestFailureInjection::test_database_lock_during_authentication_returns_json_envelope` | 1 passed |
| **FND-29**: API routers imported repositories (layer violation). | RED test `5cfba2e`; refactor `767c780` | `backend/tests/architecture/test_layers.py::TestApiLayerBoundaries::test_api_files_do_not_import_repositories_or_models` | 1 passed |
| **FND-06**: `get_recommendations` ignored `student_id`, so every student got the same recommendations (FR-18). Found in the demo rehearsal. | RED `47452fe`; fix `fdbdb31` (PR #14) | `backend/tests/unit/test_personalized_recommendations.py::TestRecommendationsArePersonalized` (4 tests, 2 failed before the fix). Also `backend/tests/integration/test_adaptive_api.py::TestRecommendationsEndpoint::test_get_recommendations_tc_18_3_scenario` | 4 passed |
| **Migration gap (CAPA-M3-02)**: M1 course tables were missing from the Alembic head. | Migration revision `64efac80ab14` (file added in commit `2b7cadc`); parity test `f80d373` | `backend/tests/unit/test_migrations.py::TestAlembicMigrationInfrastructure::test_migrations_at_head_match_orm_with_no_pending_changes` | 1 passed |

Note: `64efac80ab14` is an Alembic revision ID, not a git commit hash. The git commit that adds its file is `2b7cadc`.

---

## 8. Requirement Numbering Note

`docs/requirements.md` (used by this RTM) and the M1 report (Table 2) number the functional requirements differently. The M1 report has 22 FRs (FR-01 to FR-22). `docs/requirements.md` has 25 (FR-01 to FR-25). The numbering is different from FR-04 onward. Use the `docs/requirements.md` numbering in this RTM. The mapping below is by matching description. It is not one-to-one in every case.

| M1 report FR | Topic (M1 report) | Current `docs/requirements.md` FR |
| :---: | :--- | :--- |
| FR-01 | Register a student account | FR-01 (same) |
| FR-02 | Sign in | FR-02 (same) |
| FR-03 | Role-based access | FR-03 (same) |
| FR-04 | Create, edit and archive course | FR-05 |
| FR-05 | Add, edit, reorder and remove topics | FR-06 |
| FR-06 | Topic prerequisites, no cycles | FR-07 |
| FR-07 | View courses and enrol | FR-04 (enrolment by code) |
| FR-08 | View topics in course order | No direct equivalent (closest: FR-06) |
| FR-09 | Create quiz and multiple-choice questions | FR-08 (questions) and FR-10 (quiz) |
| FR-10 | Publish quiz; answered questions not deleted | FR-10 and FR-09 |
| FR-11 | Submit attempt | FR-13 |
| FR-12 | Score and store attempt | FR-13 and FR-15 |
| FR-13 | View own result | FR-14 |
| FR-14 | Topic score per attempt | FR-16 (partly) |
| FR-15 | Update mastery level | FR-16 |
| FR-16 | Classify mastery | FR-17 |
| FR-17 | Recommend topics | FR-18 |
| FR-18 | Reason for each recommendation | FR-19 |
| FR-19 | Starting points with no mastery data (Should) | No direct equivalent |
| FR-20 | Student progress view | FR-21 |
| FR-21 | Instructor course overview | FR-22 and FR-23 (partly) |
| FR-22 | Instructor view of one student (Should) | FR-22 (partly) |

FR-20 (instructor adaptive settings), FR-24 (question statistics) and FR-25 (input validation) have no M1 report FR of the same meaning. FR-23 (topic distribution) is partly covered by M1 FR-21. The NFR numbering was not compared in this update.

---

## 9. Status Definitions

- **Verified**: Automated test executed and passed in the automated test suite; verified evidence recorded with specific test function references.
- **Partially Verified**: Subsystem or authorization rules implemented and verified by automated tests, but complete end-to-end functionality depends on unbuilt upstream or downstream modules.
- **Not Implemented**: Requirement baseline documented, but production code has not yet been authored.
- **Not Verified**: Production code or planned validation mechanism exists, but automated testing or formal validation has not yet been executed.
- **Blocked**: Verification cannot proceed due to external architectural or environment blockers.
