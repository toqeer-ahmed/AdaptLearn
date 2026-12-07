# AdaptLearn — Fagan Inspection Findings Verification & Reconciliation Report

> **Inspection Subject**: AdaptLearn Milestone 2 Integrated Codebase  
> **Target Review Commit**: `c03d1840ddfe248ee3d20fcac2b44a7c7d97a128` (Merged M1–M5 Platform on `main`)  
> **Reconciliation Baseline**: Local Integration Branch `integration/m2-mustajaab` (`ca4887c` + Quality Hardening)  
> **Original Inspection By**: Sawaiz (AI-Prepared Fagan Inspection Report, 22 November 2026)  
> **Independent Reconciliation By**: Toqeer Ahmed (Lead Engine Architect & SQA Engineer)  
> **Document Date**: 22 November 2026  
> **Standard Reference**: IEEE Std 1028 (Software Reviews and Audits) / IEEE Std 1044 (Software Anomalies)  
> **Current Status (7 Dec 2026)**: FND-06 fixed and verified (`fdbdb31`, PR #14). Current dispositions of the 40 findings: 10 fixed and verified, 3 partially fixed, 1 accepted risk, 1 needs clarification, 25 open. The verdict counts in Section 1 are the 22 November audit results and are kept as they were. The live counts are in `M3_final_audit.md` section 3.3.

---

## 1. Executive Summary & Audit Baseline

On 22 November 2026, an external AI-prepared Fagan Inspection Report authored by **Sawaiz** was submitted against commit `c03d184` of the AdaptLearn repository. The report identified **40 candidate findings**:
- **13 Major Defects (S1)**: High-severity security, authentication, grading math, and data integrity vulnerabilities.
- **24 Minor Defects (S2)**: Architecture layer violations, N+1 query patterns, timing side-channels, input bounds, and schema defaults.
- **3 Trivial Defects (S3)**: Deprecated constants, documentation sync gaps, and dead code/magic defaults.

This document presents the **independent, evidence-based verification and reconciliation** of all 40 findings against the actual repository source code, runtime behavior, test suites, and requirements baseline.

### Reconciliation Verdict Summary
- **Total Findings Audited**: **40 of 40 (100%)**
- **Confirmed**: **34 findings** (Behavior verified as real defects in commit `c03d184`).
- **Partially Confirmed / Already Fixed on `integration/m2-mustajaab`**: **3 findings** (`FND-22`, `FND-32`, `FND-38`).
- **Partially Confirmed / Needs Clean-up**: **1 finding** (`FND-23`).
- **Requires Requirement / Faculty Clarification**: **2 findings** (`FND-04`, `FND-16`).
- **Rejected / Not Reproducible**: **0 findings** (0 false positives; all 40 findings correspond to observable code/documentation artifacts).

---

## 2. Scope & Baseline Reconciliation

### 2.1 Branch & Commit Divergence
Sawaiz's inspection evaluated commit `c03d1840ddfe248ee3d20fcac2b44a7c7d97a128` on `origin/main`, where Hiba Zulfiqar merged Pull Requests #1 through #4:
- **PR #1 (`c2220ce` / `445e11d`)**: Module 1 Course Management & Prerequisite Graph.
- **PR #2 (`e161c7d` / `a902c2f`)**: Module 4 Personalized Learning Paths.
- **PR #3 (`066c21a` / `d75863b`)**: Cross-Module Adaptive & Topic Gap Resolution.
- **PR #4 (`c03d184` / `1ef9d1a`)**: Module 2 Quiz Engine Platform Integration.

In contrast, our working environment is on local branch `integration/m2-mustajaab`, where Toqeer Ahmed integrated Mustajaab's quiz engine (`ca4887c`) and completed significant infrastructure hardening:
1. **Alembic Database Migrations** (`backend/alembic/`, `test_migrations.py` — 8 tests) — resolves `FND-32`.
2. **Structured Application Logging** (`app/core/logging.py`, `test_logging.py` — 12 tests) — implements `NFR-14`.
3. **Concurrency & Race-Condition Hardening** (`test_concurrency.py` — 5 tests) — diagnoses and resolves multi-worker settings and enrollment race conditions (`DEF-CONC-001`, `DEF-CONC-002`, `DEF-CONC-003`).
4. **Live Frontend Integration** (`AuthContext.jsx`, `test_frontend_contracts.py` — 7 tests) — resolves query param mismatch in `createPracticeQuiz` (`FND-22`).

### 2.2 Sawaiz Report Scope & Limitations Audit
1. **Mathematical Consistency**: Sawaiz's report claimed inspecting 58 source files comprising 8,308 LOC across `backend/app` and `frontend/src`. Independent verification confirmed the exact count: **58 code files, 8,308 lines** in `c03d184`.
2. **Frontend Scope Omission**: While Sawaiz stated inspecting `frontend/src`, the actual inspection log only reviewed 4 frontend files (`client.js`, `App.jsx`, `main.jsx`, `context/presets.js` — 366 LOC). It **completely omitted all React UI components** in `frontend/src/components/` (`StudentDashboard.jsx`, `InstructorAnalytics.jsx`, `AssessmentView.jsx`, `AuthView.jsx`, `AdaptiveSettings.jsx`, `SystemHealth.jsx` — totaling over 1,200 LOC).
3. **Static Review Limitation**: Sawaiz's report explicitly states: *"Automated tests: not run in this review. The session's sandbox blocked running the project's own test suite, so nothing here relies on test results."* Sawaiz's findings are based purely on static code inspection, not dynamic runtime failures.
4. **Requirements File Claim (`FND-38`)**: Sawaiz claimed `docs/requirements.md` was missing from the repository. In `c03d184`, the file existed locally but was untracked by Git; requirements were formally tracked in `docs/PROJECT_BASELINE.md` and `docs/sqa/requirements_traceability_matrix.md`.

---

## 3. Comprehensive Finding-by-Finding Verification Matrix

### 3.1 Major Defects (S1 — 13 Findings)

| ID | Class | Source Location | Verification Status | Defect Summary & Actual Behavior | Requirement / Decision | Recommended Remediation | Regression Test Needed |
| :---: | :---: | :--- | :---: | :--- | :---: | :--- | :--- |
| **FND-01** | SEC | `backend/app/api/v1/endpoints/adaptive.py:26-99` | **Confirmed** | All 4 adaptive endpoints lack authentication dependencies (`Depends(get_current_user)`). Unauthenticated callers can modify course adaptive settings (PUT) and append arbitrary responses for any student (`recalculate-mastery`), poisoning mastery data. `test_adaptive_api.py` sends no auth headers. | NFR-04, NFR-06, FR-20, FR-18 | Add `require_role("instructor")` and course ownership check to GET/PUT settings. Require enrolled student identity for recommendations. Restrict or internalize `recalculate-mastery`. | `test_adaptive_endpoints_reject_unauthenticated` (assert 401/403). |
| **FND-02** | SEC | `backend/app/core/auth.py:122-142`<br>`core/config.py:11,23,26` | **Confirmed** | Unsigned development tokens (`Bearer token-<id>-<role>`) are accepted by default (`ENVIRONMENT="development"`). Line 142 returns a `CurrentUser` principal for non-existent user IDs with whatever role is requested. Default hard-coded JWT secret is used. | NFR-03, NFR-04, Decision D5 | Validate that `dev_id` exists in `UserRepository` before issuing principal. In production, enforce `ALLOW_DEV_TOKENS=False` and refuse startup if default secret is detected. | `test_dev_token_nonexistent_user_rejected` (assert 401). |
| **FND-03** | SEC | `backend/app/repositories/user_repository.py:36-83` | **Confirmed** | `UserRepository.__init__` unconditionally invokes `self.seed_default_users()`, inserting 3 seeded accounts (2 instructors, 1 student) with known password `Password123!` across all environments. | NFR-03 | Wrap seeding logic in `if settings.ENVIRONMENT == "development":` or extract to a standalone database seed script/migration. | `test_user_repository_does_not_seed_in_production`. |
| **FND-04** | SEC | `backend/app/schemas/auth.py:17`<br>`services/auth_service.py:34-61` | **Requires Clarification** | Public self-registration allows callers to register with `role: "instructor"`. However, Milestone 1 requirement FR-01 verbatim specifies: *"allow users to register an account with a name, email address, password, and role ('Student' or 'Instructor')"*. | FR-01 (M1 Baseline) | Clarify with course instructor: if FR-01 intended open registration for grading demo, record as an Accepted Risk; if not, default self-registration to Student and require admin/invite for Instructor. | `test_registration_role_assignment`. |
| **FND-05** | SEC | `backend/app/services/quiz_service.py:201-220`<br>`repositories/quiz_repository.py:create_quiz` | **Confirmed** | When creating a quiz, `question_ids` are linked via `QuizQuestionModel` without verifying whether questions exist, are active, or belong to `course_id`. An instructor can attach questions from other courses, exposing statements and `correct_option_index`. | NFR-06, FR-10 | Query `QuestionModel` to verify all `question_ids` exist, are active (`is_active=True`), and have `course_id == quiz.course_id`. Raise HTTP 400 on violations. | `test_create_quiz_rejects_foreign_course_questions`. |
| **FND-06** | LOG | `backend/app/services/adaptive_service.py:119-150`<br>`repositories/adaptive_repository.py:147` | **Confirmed** → **Fixed and verified** (7 Dec 2026) | `get_recommendations` accepts `student_id: int = 1` but never utilizes it. It calls `repository.get_course_topics(course_id)` which returns static `CourseTopicModel` rows carrying default "Not Assessed" / 0.0. All students receive identical recommendations, violating FR-18. Found again in the M3 demo rehearsal. The earlier M3 audit wrongly said it was handled; corrected. | FR-18, FR-19 | Pass `student_id` through to repository, query `student_topic_responses`, calculate per-student topic mastery levels, and provide individualized inputs to recommendation strategy. **Done**: RED `47452fe`, fix `fdbdb31` (PR #14). Verified by `backend/tests/unit/test_personalized_recommendations.py::TestRecommendationsArePersonalized` (4 tests, 2 failed before the fix). Full suite 493 passed, 95% coverage. |
| **FND-07** | DAT | `backend/app/services/quiz_service.py:442`<br>vs `:267-275` | **Confirmed** | In `submit_quiz_attempt`, score denominator is `len(quiz.questions)` which counts soft-deleted questions. However, `get_quiz_for_student` filters out inactive questions (`if q.is_active`). Students cannot view or answer soft-deleted questions, but are penalized as incorrect. | FR-13, FR-09 | Calculate score denominator and topic question counts using active questions only (`[q for q in quiz.questions if q.is_active]`). Reject answers to inactive questions. | `test_quiz_scoring_ignores_soft_deleted_questions`. |
| **FND-08** | LOG | `backend/app/repositories/course_repository.py:276-281` | **Confirmed** | Decision D2 check `has_quiz_questions(topic_id)` queries `QuestionStatsModel` instead of `QuestionModel`. Topics with unattempted questions can be deleted. Furthermore, `QuestionModel.topic_id` has no foreign key constraint, leaving orphaned question records. | Decision D2, FR-07, NFR-09 | Update `has_quiz_questions` to query `QuestionModel.filter_by(topic_id=topic_id, is_active=True)`. Add FK constraint from `questions.topic_id` to `topics.id`. | `test_topic_deletion_blocked_by_unanswered_questions`. |
| **FND-09** | BND | `backend/app/schemas/course.py:126`<br>`repositories/course_repository.py:130-137` | **Confirmed** | `TopicCreate.order_index` defaults to 0 (not None). When clients omit `order_index`, the repository's auto-increment branch (`if order_index is None:`) never triggers. Inserting a second topic collides with `uq_course_topic_order`, causing unhandled `IntegrityError` (HTTP 500). | FR-06, NFR-08 | Change `TopicCreate.order_index: int | None = None`. Catch `IntegrityError` in service and return HTTP 409 Conflict. | `test_create_topics_without_order_index_auto_increments`. |
| **FND-10** | LOG | `backend/app/services/learning_path_service.py:174`<br>vs `adaptive_repository.py:138,238` | **Confirmed** | When a prerequisite topic is deactivated (`is_active=False`), M4 `learning_path_service` maps missing mastery to "Not Assessed", permanently locking dependent topics. M3 `adaptive_repository` drops inactive prerequisites from the graph. Results in contradictory UI states. | FR-18, FR-25 | Standardize inactive prerequisite handling across M3 and M4 via a shared helper: ignore inactive prerequisites when evaluating readiness. | `test_deactivated_prerequisite_does_not_permanently_lock_path`. |
| **FND-11** | LOG | `backend/app/services/quiz_service.py:363-548`<br>`schemas/quiz.py:281` | **Confirmed** | Unlimited quiz attempts permitted; attempt response immediately returns full answer key, allowing instant 100% resubmission. Unanswered questions are not recorded in adaptive history, inflating mastery score. `idempotency_key` is accepted in schema but ignored in service. | FR-13, FR-16, NFR-08 | Enforce attempt limits / configure review visibility. Record omitted questions as incorrect in adaptive topic history. Implement idempotency key cache/check. | `test_quiz_attempt_idempotency_and_omitted_questions_recorded`. |
| **FND-12** | BND | `backend/app/schemas/quiz.py:124-136`<br>`services/quiz_service.py:115-141` | **Confirmed** | `QuestionUpdate` validator checks `0 <= correct_option_index < len(options)` only when BOTH fields are supplied. Sending a PATCH with reduced `options` alone or higher `correct_option_index` alone leaves correct index out of bounds, making question unanswerable. | FR-08, FR-09 | In `QuizService.update_question`, merge existing database record with incoming patch fields and re-validate combined state prior to committing. | `test_patch_question_options_alone_validates_against_existing_index`. |
| **FND-13** | SEC | `backend/app/services/course_service.py:506-524`<br>`api/v1/endpoints/courses.py` | **Confirmed** | `get_student_enrollments` restricts students to their own ID, but has no ownership check for instructors. Any instructor can inspect all enrolled courses of any student across the institution, breaching NFR-06. | NFR-06 | Verify instructor teaches at least one course the target student is enrolled in, or restrict endpoint to student self-lookup and system admin. | `test_instructor_forbidden_from_viewing_unrelated_student_enrollments`. |

---

### 3.2 Minor Defects (S2 — 24 Findings)

| ID | Class | Source Location | Verification Status | Defect Summary & Actual Behavior | Requirement / Decision | Recommended Remediation |
| :---: | :---: | :--- | :---: | :--- | :---: | :--- |
| **FND-14** | SEC | `backend/app/api/v1/endpoints/courses.py:96`<br>`services/course_service.py:127-140` | **Confirmed** | `GET /courses?is_archived=true` returns all archived courses to any unauthenticated caller. Breaches Decision D3, which restricts archived course visibility to course owner instructors and enrolled students. | Decision D3 | Enforce Decision D3 in `list_courses`: require authentication and filter archived courses by user ownership/enrollment. |
| **FND-15** | SEC | `backend/app/services/course_service.py:217-225` | **Confirmed** | `GET /topics/{id}` retrieves topic details by primary key without checking if the parent course is archived or if the student is enrolled (unlike `list_course_topics`). | NFR-06, Decision D3 | In `get_topic`, fetch parent course and enforce standard enrollment/ownership access checks. |
| **FND-16** | LOG | `backend/app/services/course_service.py:486` | **Requires Clarification** | `enroll_student` only verifies course code if supplied (`if course_code is not None:`). If omitted, code check is bypassed. In addition, `course_code` is publicly returned in `CourseResponse`. | FR-04 | Clarify whether enrollment code is a private passkey or optional identifier. If mandatory, reject empty code payloads. |
| **FND-17** | LOG | `backend/app/services/auth_service.py:41-54`<br>`repositories/user_repository.py:99-105` | **Confirmed** | Email uniqueness check races under concurrency. `user_repository` raises unhandled `ValueError` on collision, causing HTTP 500 instead of 409. `max(id)+1` races under concurrent registrations. | NFR-08 | Delegate ID generation to database autoincrement. Catch SQLAlchemy `IntegrityError` and raise HTTP 409 Conflict. |
| **FND-18** | LOG | `backend/app/repositories/course_repository.py:64-71`<br>`schemas/course.py:37` | **Confirmed** | `get_course_by_code` uses SQL `ilike()`, where `_` is a wildcard. Course code `CS_01` matches `CS101`, causing false duplicate collisions. | FR-05 | Use exact equality comparison with case normalization: `func.upper(CourseModel.course_code) == course_code.upper()`. |
| **FND-19** | SEC | `backend/app/services/quiz_service.py:535`<br>`core/errors.py:23-34` | **Confirmed** | HTTP 500 handler in `quiz_service` exposes raw database exception text. HTTP 422 handler returns Pydantic `input` dictionary, echoing submitted raw passwords on validation failure. | NFR-03, NFR-07 | Return generic error messages in production. Sanitize/redact sensitive fields (`password`, `token`) from validation error responses. |
| **FND-20** | SEC | `backend/app/services/auth_service.py:41-46, 70-71` | **Confirmed** | Login endpoint short-circuits and skips bcrypt verification when email does not exist, enabling timing attacks to enumerate registered emails (~1ms vs ~50ms). | NFR-03 | Perform dummy bcrypt verification (`verify_password("dummy", DUMMY_HASH)`) when user is not found to equalize response latency. |
| **FND-21** | LOG | `backend/app/services/quiz_service.py:316-357` | **Confirmed** | `create_practice_quiz` saves a public quiz (`is_published=True`) visible to all enrolled students in course quiz lists. Questions are selected sequentially (`active_questions[:n]`) without randomization or adaptive difficulty. | FR-12 | Flag practice quizzes with `is_practice=True`, filter them out of public course listings, and select questions via random sampling or mastery-weighted selection. |
| **FND-22** | INT | `frontend/src/api/client.js:161-165`<br>vs `api/v1/endpoints/quizzes.py:237` | **Already Fixed** | `client.js` in `c03d184` sent `question_count` in POST body while backend expected query parameter. Fixed on `integration/m2-mustajaab` via query string URL formatting. | FR-12 | Maintain query parameter formatting in `client.js`: `.../practice-quiz?question_count=${questionCount}`. |
| **FND-23** | SEC | `frontend/src/api/client.js:19`<br>`frontend/src/App.jsx:13`<br>`context/presets.js` | **Partially Confirmed** | Client fell back to hard-coded dev token `token-101-student`. Fixed live auth flow on `integration/m2-mustajaab`, but fallback in `client.js` should be fully removed before production deployment. | NFR-03, NFR-04 | Remove fallback string in `client.js`. Require valid token in `localStorage` or redirect to login. Ensure `VITE_API_URL` environment variable is used. |
| **FND-24** | DOC | `backend/app/engine/recommendation_strategy.py:202` | **Confirmed** | Recommendation rationale text hardcodes `"score < 0.50"`. If course adaptive settings configure a custom `weak_threshold` (e.g. 0.60 per FR-20), the explanation text is inaccurate. | FR-19, FR-20 | Pass dynamic `weak_threshold` from course settings into rationale generation format string. |
| **FND-25** | DAT | `backend/app/models/adaptive.py:12`<br>vs `engine/mastery_calculator.py:30` | **Confirmed** | Discrepancy in default sliding window size: `CourseAdaptiveSettingsModel.window_size` defaults to 5, whereas `mastery_calculator.py` sets `DEFAULT_WINDOW_SIZE = 10`. | FR-16, FR-20 | Consolidate default sliding window size into a single shared constant (5 or 10 per pedagogical team consensus). |
| **FND-26** | DAT | `backend/app/services/quiz_service.py:590-594` | **Confirmed** | `get_student_attempt_result` reconstructs answer options from current live `QuestionModel` state. If an instructor alters question text or options after submission, historical student review is corrupted. | FR-14, NFR-08 | Store immutable snapshot of question statement, options, and correct index in attempt answer records at submission time. |
| **FND-27** | DAT | `backend/app/services/quiz_service.py:515` | **Confirmed** | Question statistics update performs Python read-modify-write (`stats.times_answered += 1`), risking lost updates under high concurrency. | NFR-08 | Use atomic SQL expressions: `session.execute(update(QuestionStatsModel).where(...).values(times_answered=QuestionStatsModel.times_answered + 1))`. |
| **FND-28** | ARC | `backend/app/repositories/progress_repository.py:96-105`<br>`adaptive_repository.py` | **Confirmed** | Dual sources of truth exist from milestone transitions: `courses.instructor_id` vs `course_owners`, `topics` vs legacy `course_topics`, and separate enrollment tables. | NFR-05, Decision D6 | Deprecate legacy `course_topics` and `course_owners` tables; standardize all queries to authoritative `courses`, `topics`, and `course_enrollments`. |
| **FND-29** | ARC | `backend/app/api/v1/endpoints/progress.py`<br>`analytics.py`, `courses.py` | **Confirmed** | Routers inject repositories directly (`Depends(get_progress_repository)`) and execute business checks (`repo.is_enrolled`), violating NFR-15 ("Router calls Service only"). | NFR-15 | Move enrollment and ownership authorization checks into Service layer methods; remove repository dependencies from router endpoints. |
| **FND-30** | ARC | `backend/app/services/course_service.py:568`<br>`repositories/quiz_repository.py:290`<br>`services/analytics_service.py` | **Confirmed** | N+1 query patterns: `_to_course_response` queries topics and student counts per course in a loop; `_load_quiz_with_questions` queries questions individually. | NFR-01, NFR-08 | Refactor queries to use batch loading via SQL joins or `in_()` clauses with grouped aggregations. |
| **FND-31** | DAT | `backend/app/db/session.py:17-21` | **Confirmed** | SQLite does not enforce foreign keys by default. Application engine lacks `PRAGMA foreign_keys = ON;` connection listener, allowing orphaned records and disabling cascading deletes. | NFR-09 | Add SQLAlchemy connect listener: `@event.listens_for(Engine, "connect") def set_sqlite_pragma(dbapi_connection, connection_record): cursor = dbapi_connection.cursor(); cursor.execute("PRAGMA foreign_keys=ON"); cursor.close()`. |
| **FND-32** | ARC | `backend/app/main.py:20`<br>every repository `__init__` | **Already Fixed** | `c03d184` relied on `create_all()` with no database migrations. Resolved on `integration/m2-mustajaab` by implementing Alembic migration infrastructure (`NFR-21`). | NFR-21 | Merge Alembic migration infrastructure from `integration/m2-mustajaab` to `main`; restrict `create_all()` to test fixtures. |
| **FND-33** | DAT | `backend/tests/integration/*` | **Confirmed** | Integration tests bind to default `./adaptlearn.db` and call `.clear()` / `drop_all()`, modifying or wiping developer working databases during test runs. | SQA Standards | Implement pytest `tmp_path` fixture in `conftest.py` creating an isolated temporary SQLite database per test session. |
| **FND-34** | LOG | `backend/app/services/analytics_service.py:127` | **Confirmed** | Student roster matrix hardcodes `student_name=f"Student {s_id}"` instead of querying student's actual registered name from `UserModel`, violating FR-22. | FR-22 | Join `UserModel` or query `user_repository.get_by_id(s_id)` to display real student full names in instructor roster view. |
| **FND-35** | SEC | `backend/app/api/v1/endpoints/auth.py:64-70` | **Confirmed** | When `service.get_user_by_id(current_user.user_id)` returns None, `/auth/me` creates a synthetic user response (`f"User {current_user.user_id}"`), masking invalid token exploits. | NFR-03, NFR-04 | If authenticated principal does not exist in database, immediately return HTTP 401 Unauthorized or HTTP 404 Not Found. |
| **FND-36** | ARC | `.github/workflows/ci.yml`<br>`backend/requirements.txt` | **Confirmed** | CI pipeline only executes pytest; lacks automated static analysis (`ruff check`), frontend linting (`oxlint`), and test coverage reporting. Dependencies in `requirements.txt` are unpinned. | NFR-16, NFR-17 | Add CI workflow steps for `ruff check backend`, `npx --prefix frontend oxlint`, and `pytest --cov`. Pin core dependency versions. |
| **FND-37** | ARC | `backend/app/core/auth.py:35`<br>`services/quiz_service.py:363`<br>`services/learning_path_service.py:73` | **Confirmed** | High cyclomatic complexity exceeds Ruff C901 limit of 10 (`get_current_user` = 15, `submit_quiz_attempt` = 17, `generate_learning_path` = 19). | NFR-16, SE431 Rubric | Refactor complex monolithic methods into discrete, testable sub-functions (e.g. separate token parsing, JWT verification, and payload validation). |

---

### 3.3 Trivial Defects (S3 — 3 Findings)

| ID | Class | Source Location | Verification Status | Defect Summary & Actual Behavior | Requirement / Decision | Recommended Remediation |
| :---: | :---: | :--- | :---: | :--- | :---: | :--- |
| **FND-38** | DOC | `docs/sqa/formal_inspection_report.md` | **Partially Confirmed** | Inspection report cited untracked `docs/requirements.md` and contained stale line/test counts (163/253 LOC, 150/82 tests). Partially resolved in recent SQA reconciliation. | SQA Baseline | Synchronize all line counts and citations to authentic 246-test / 24-suite baseline. Track `requirements.md` in Git. |
| **FND-39** | DOC | `backend/app/services/quiz_service.py:419` | **Confirmed** | Uses deprecated `status.HTTP_422_UNPROCESSABLE_ENTITY`, while Starlette recommends `status.HTTP_422_UNPROCESSABLE_CONTENT`. Triggers deprecation warnings in test suite. | Python/Starlette Conventions | Replace all occurrences of `HTTP_422_UNPROCESSABLE_ENTITY` with `HTTP_422_UNPROCESSABLE_CONTENT`. |
| **FND-40** | DOC | `backend/app/schemas/quiz.py`<br>`services/quiz_service.py:89, 188`<br>`core/auth.py` | **Confirmed** | Dead code and magic defaults: unused `QuizUpdate` and `QuizAddQuestionsRequest` schemas; empty `CurrentUser.enrolled_course_ids`; magic fallback defaults `topic_id or 1` and `instructor_id=1`. | Code Hygiene | Remove unused schemas or implement corresponding PATCH endpoints. Populate `CurrentUser` course lists or remove fields. Replace magic integer defaults with mandatory parameter validation. |

---

## 4. Requirement & Architecture Traceability Audit

### 4.1 Requirements Traceability Analysis
- **Missing Requirements Document (`FND-38`)**: Sawaiz identified that `docs/requirements.md` was missing from commit `c03d184`. Verification shows the requirements were mirrored verbatim in `docs/PROJECT_BASELINE.md` and `docs/sqa/requirements_traceability_matrix.md`. The standalone file `docs/requirements.md` existed in local working trees and must be formally committed to Git.
- **Requirement Interpretations**:
  - `FR-01` (User Registration): Self-registration allows selecting role ('Student' or 'Instructor'). Sawaiz flagged this as `FND-04` (Major Security). The code strictly implements FR-01 as written, but creates a privilege escalation risk in production.
  - `FR-04` (Enrollment Code): Code check is bypassed when `course_code` is omitted (`FND-16`). The specification does not clarify whether `course_code` is mandatory for all courses or an optional feature.
  - `FR-13` / `FR-14` (Quiz Attempts & Answer Keys): Code immediately returns the full answer key upon submission (`FND-11`). The requirements specify that students view results and feedback, but do not specify attempt limits or answer key suppression until due dates.
  - `FR-16` (Mastery Recalculation): `POST /courses/{id}/recalculate-mastery` is an unauthenticated public endpoint (`FND-01`). In Milestone 1, this was designed as a manual test trigger, but in an integrated system, mastery is recalculated automatically upon quiz attempt submission.

### 4.2 Architecture Decisions Traceability (D1–D7)
All 7 Architecture Decision Records documented in `docs/decisions.md` were audited:
- **D1 (Pure Engine Isolation / NFR-05)**: Fully verified. `app/engine/` contains 0 imports of FastAPI, SQLAlchemy, or Pydantic (11/11 AST tests pass).
- **D2 (Soft-Delete & Topic Integrity)**: Violated by `FND-08` (`has_quiz_questions` queries stats instead of questions).
- **D3 (Archived Course Retention & Visibility)**: Violated by `FND-14` (archived courses visible in public listings) and `FND-15` (topic detail bypasses archived check).
- **D4 (Recommendation Strategy Hierarchy)**: Core algorithm is clean, but violated by `FND-24` (hardcoded rationale threshold).
- **D5 (Cryptographic Auth & Password Hashing)**: Violated by `FND-02` (dev token bypass) and `FND-03` (unconditional user seeding).
- **D6 (Persistent Relational Storage)**: Violated by `FND-31` (SQLite foreign keys disabled by default).
- **D7 (Course Ownership & RBAC)**: Violated by `FND-05` (foreign question attachment) and `FND-13` (cross-student enrollment snooping).

---

## 5. Rework Order & Prioritized Remediation Batches

Remediating all 40 findings must proceed in carefully staged, test-driven batches to prevent regressions across modules:

```mermaid
flowchart TD
    B1["Batch 1: Security & Access Control<br>(FND-01, FND-02, FND-03, FND-05, FND-13, FND-35)"]
    B2["Batch 2: Grading Math & Data Integrity<br>(FND-06, FND-07, FND-08, FND-09, FND-11, FND-12)"]
    B3["Batch 3: Architecture & Persistence<br>(FND-17, FND-28, FND-29, FND-30, FND-31, FND-33)"]
    B4["Batch 4: Robustness & Hygiene<br>(FND-10, FND-14, FND-15, FND-18, FND-19, FND-20, FND-21, FND-24-27, FND-34, FND-36, FND-37, FND-39, FND-40)"]
    B1 --> B2
    B2 --> B3
    B3 --> B4
```

1. **Batch 1 — Critical Access Control & Security**:
   - `FND-01`: Protect all adaptive endpoints with `require_role`.
   - `FND-02`: Validate dev tokens against database; disable dev tokens in production.
   - `FND-03`: Guard default user seeding behind development environment check.
   - `FND-05`: Validate that question IDs belong to the quiz's course.
   - `FND-13`: Restrict `get_student_enrollments` to enrolled course instructors.
   - `FND-35`: Return 401/404 when authenticated user is missing from database.

2. **Batch 2 — Grading Accuracy & Pedagogical Integrity**:
   - `FND-06`: Wire `student_id` into `get_recommendations` and calculate personalized mastery. **Done** (`fdbdb31`, 7 Dec 2026).
   - `FND-07`: Calculate quiz score denominator using only active questions.
   - `FND-08`: Query `QuestionModel` to block deletion of topics with existing questions; add FK.
   - `FND-09`: Set `TopicCreate.order_index: int | None = None` and handle autoincrement cleanly.
   - `FND-11`: Record omitted quiz questions as incorrect in adaptive topic history; implement idempotency key check.
   - `FND-12`: Merge existing question state with incoming patch in `QuestionUpdate`.

3. **Batch 3 — Persistence & Architecture Isolation**:
   - `FND-17`: Delegate user ID generation to database autoincrement; catch duplicate `IntegrityError` (409).
   - `FND-28`: Deprecate redundant legacy tables (`course_topics`, `course_owners`).
   - `FND-29`: Move repository access checks from routers into service layer.
   - `FND-30`: Batch-load entities to eliminate N+1 query patterns.
   - `FND-31`: Enable SQLite `PRAGMA foreign_keys = ON;` via SQLAlchemy connection listener.
   - `FND-33`: Point integration test suite at an isolated temporary SQLite database fixture.

4. **Batch 4 — Robustness, Minor Fixes & Documentation**:
   - Remediate `FND-10`, `FND-14`, `FND-15`, `FND-18` through `FND-27`, `FND-34`, `FND-36`, `FND-37`, `FND-39`, `FND-40`.

---

## 6. Open Decisions for Formal Fagan Inspection Meeting

The following items represent architectural or pedagogical trade-offs that cannot be resolved unilaterally and must be decided during the formal Fagan meeting:

1. **Instructor Self-Registration Policy (`FND-04`)**:
   - *Question*: Should the system continue allowing users to register as instructors (as specified in M1 FR-01), or should instructor registration be restricted to administrator invites / role promotion?
   - *Options*: (A) Retain as-is and log as an Accepted Academic Risk; (B) Require admin invite code; (C) Default all registrations to Student.
2. **Quiz Attempt & Answer Key Disclosure Policy (`FND-11`)**:
   - *Question*: Should students be allowed unlimited attempts, and should the full answer key (with correct options and explanations) be displayed immediately upon submission?
   - *Options*: (A) Show score and topic breakdown only, suppressing answer key until quiz closes; (B) Limit to $N$ attempts; (C) Keep immediate feedback as an intentional formative learning feature.
3. **Public Recalculate Mastery Endpoint Role (`FND-01`)**:
   - *Question*: Is `POST /courses/{id}/recalculate-mastery` intended as an instructor-only maintenance tool, or should it be removed from the public API since quiz submission automatically recalculates mastery?
4. **Mandatory vs. Optional Course Enrollment Code (`FND-16`)**:
   - *Question*: Is `course_code` intended as a private enrollment secret that students must provide, or is self-enrollment open to any student browsing public courses?
5. **Consolidation of Adaptive Window Size (`FND-25`)**:
   - *Question*: Should the default sliding window size for mastery calculation be 5 responses (database default) or 10 responses (engine constant)?
