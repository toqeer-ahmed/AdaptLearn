# Software Defect Log

> **Document Status**: Active Defect Tracking Baseline<br>
> **Project**: AdaptLearn<br>
> **Course**: Software Quality Assurance (SE431)<br>
> **Standard Reference**: IEEE Std 1044 (Standard Classification for Software Anomalies)<br>
> **Current Active Defects**: **8 open (16 resolved or closed, 1 partially resolved, 1 accepted risk; 26 records in total)** *(Updated 7 Dec 2026 for M3 final: DEF-FND-035 closed; DEF-M3-001 added and closed; DEF-M3-002 added and open; DEF-FND-006 closed by `fdbdb31`; DEF-M3-003 found in the browser demo rehearsal and closed. Counts in Section 4 are recounted from the Section 2 table.)*

---

## 1. Severity & Priority Classifications

In accordance with IEEE Std 1044, defects are categorized by technical impact (severity) and urgency of resolution (priority):

### Severity (Technical Impact)
- **Critical (S1)**: Complete system crash, calculation corruption, security/privacy breach (NFR-06), or violation of pure engine architecture isolation (NFR-05).
- **Major (S2)**: Primary functional requirement failing (e.g., incorrect mastery recalculation, prerequisite ordering inverted) with no workaround.
- **Moderate (S3)**: Secondary functionality impaired or unexpected behavior with a documented temporary workaround.
- **Minor (S4)**: Cosmetic discrepancy, documentation typo, or non-functional convention defect.

### Priority (Resolution Urgency)
- **P1 (Immediate)**: Blocker; must be fixed immediately prior to any merge or deployment.
- **P2 (High)**: Must be resolved within current milestone sprint before sign-off.
- **P3 (Normal)**: Scheduled for resolution during regular development cycle.
- **P4 (Low)**: Deferred to future maintenance sprint.

---

## 2. Defect Log Records

| Defect ID | Source & Finding Ref | Description | Severity | Priority | Affected File & Line | Assigned Owner | Resolution Status | CAPA Ref | Retest Evidence |
| :---: | :---: | :--- | :---: | :---: | :--- | :---: | :---: | :---: | :--- |
| **DEF-AUTH-001** | FINAL-03 Audit | Frontend/backend token format mismatch (`dev-token-...` vs `token-...`) causing live HTTP 401 errors. | S1 - Critical | P1 - Immediate | `frontend/src/context/presets.js`<br>`frontend/src/api/client.js`<br>`backend/app/core/auth.py:24` | Toqeer Ahmed | **RESOLVED** | CAPA-AUTH-001 | Verified by `backend/tests/unit/test_auth.py` (18/18 passed) |
| **DEF-AUTH-002** | FINAL-03 Audit | Auth credentials lack cryptographic signing, HMAC/RSA validation, and expiry checks (simulated regex). | S1 - Critical | P1 - Immediate | `backend/app/core/security.py`<br>`backend/app/core/auth.py` | Toqeer Ahmed | **RESOLVED** | CAPA-AUTH-002 | Verified by `backend/tests/unit/test_security_auth.py` (30/30 passed) |
| **DEF-AUTH-003** | FINAL-03 Audit | Missing backend user registration, login, and salted bcrypt password hashing endpoints. | S1 - Critical | P1 - Immediate | `backend/app/api/v1/endpoints/auth.py`<br>`backend/app/core/security.py` | Toqeer / Hiba | **RESOLVED** | CAPA-AUTH-003 | Verified by `backend/tests/unit/test_security_auth.py` (30/30 passed) |
| **DEF-DATA-001** | FINAL-03 Audit | Repositories rely on volatile in-memory dicts; 100% data loss across restart; zero ACID transactions. | S2 - Major | P1 - Immediate | `backend/app/repositories/adaptive_repository.py`<br>`backend/app/repositories/progress_repository.py` | Toqeer Ahmed | **RESOLVED** | CAPA-DATA-001 | Verified by `backend/tests/unit/test_persistence.py` (9/9 passed) |
| **DEF-MOD-001** | FINAL-03 Audit | Missing Module 1 (Hiba) and Module 2 (Mustajaab) backend implementations on `main` branch. | S1 - Critical | P1 - Immediate | `backend/app/api/v1/api.py:18-21` | Hiba / Mustajaab | **PARTIALLY RESOLVED** | CAPA-MOD-001 | Module 2 100% verified on `feature/m2-quiz-engine` (56/56 tests passing); awaiting Module 1 & `main` merge |
| **DEF-ARCH-001** | FINAL-03 Audit | SE423 rubric requirement for Creational Pattern (Factory Method) unmet (only dictionary lookup exists). | S3 - Moderate | P2 - High | `backend/app/engine/recommendation_strategy.py`<br>`backend/app/services/adaptive_service.py` | Toqeer Ahmed | **RESOLVED** | CAPA-ARCH-001 | Verified by `backend/tests/unit/test_recommendation_strategy.py` (18/18 passed) |
| **DEF-FE-001** | FINAL-03 Audit | Frontend Assessment and Authentication views operate in simulated/preview mode with blocked backend endpoints. | S2 - Major | P2 - High | `frontend/src/components/AssessmentView.jsx`<br>`frontend/src/components/AuthView.jsx` | Toqeer Ahmed | **OPEN** | CAPA-FE-001 | Awaiting Batch A/D fix |
| **DEF-DOC-001** | FINAL-03 Audit | SQA documentation test count discrepancy: earlier documents cite 82/87 tests instead of 150. | S3 - Moderate | P2 - High | `docs/sqa/requirements_traceability_matrix.md`<br>`docs/sqa/risk_register.md`<br>`docs/sqa/formal_inspection_report.md`<br>`docs/sqa/test_execution_report.md` | Toqeer Ahmed | **RESOLVED** | CAPA-DOC-001 | Verified in Task COMMIT-07 across all 14 test modules (150/150 passed) |
| **DEF-CI-001** | GitHub Actions CI | Missing tracked backend schema, service, endpoint, and test files in Git causing CI test collection crash (`ModuleNotFoundError: No module named 'app.schemas.adaptive'`). | S1 - Critical | P1 - Immediate | `backend/app/schemas/adaptive.py`<br>`backend/app/services/__init__.py` | Toqeer Ahmed | **RESOLVED** | CAPA-CI-001 | Verified by clean-checkout simulation passing all 150 tests |
| **DEF-FND-001** | FND-01 | Adaptive endpoints lack authentication dependencies (`get_current_user` / `require_role`) and instructor course ownership verification. | S1 - Critical | P1 - Immediate | `backend/app/api/v1/endpoints/adaptive.py:26` | Toqeer Ahmed | **RESOLVED** | CAPA-FND-001 | Verified by `backend/tests/integration/test_batch1_security.py::TestFND01AdaptiveEndpointsSecurity` (4/4 passed) |
| **DEF-FND-002** | FND-02 | Unsigned dev tokens accepted for unknown user IDs with requested role; hardcoded JWT secret permitted in production. | S1 - Critical | P1 - Immediate | `backend/app/core/auth.py:122`<br>`backend/app/core/config.py:48` | Toqeer Ahmed | **RESOLVED** | CAPA-FND-002 | Verified by `backend/tests/integration/test_batch1_security.py::TestFND02DevTokenSecurity` (4/4 passed) |
| **DEF-FND-003** | FND-03 | UserRepository unconditionally seeds default accounts with known password in all environments. | S1 - Critical | P1 - Immediate | `backend/app/repositories/user_repository.py:36` | Toqeer Ahmed | **RESOLVED** | CAPA-FND-003 | Verified by `backend/tests/integration/test_batch1_security.py::TestFND03UserRepositorySeeding` (2/2 passed) |
| **DEF-FND-004** | FND-04 | User registration allows client to select role (student/instructor) without admin approval. | S3 - Moderate | P4 - Low | `backend/app/schemas/auth.py:12` | Toqeer / Hiba | **ACCEPTED RISK** | SEC-RSK-001 | Per FR-01 baseline spec: Academic prototype role self-selection accepted risk; verified intact by `test_fnd04_registration_role_selection_preserved_as_accepted_risk` |
| **DEF-FND-005** | FND-05 | `create_quiz` does not validate that `question_ids` exist, are active, and belong to target `course_id`. | S1 - Critical | P1 - Immediate | `backend/app/services/quiz_service.py:201` | Mustajaab Ul Fida Qadri | **RESOLVED** | CAPA-FND-005 | Verified by `backend/tests/integration/test_batch1_security.py::TestFND05QuizQuestionValidation` (3/3 passed) |
| **DEF-FND-006** | FND-06 | `get_recommendations` ignores `student_id`, returning identical non-personalized topics (violates FR-18). | S2 - Major | P2 - High | `backend/app/services/adaptive_service.py:119` | Toqeer Ahmed | **CLOSED** | CAPA-FND-006 | Found in demo rehearsal. RED `47452fe` (2 of 4 tests failed on old code), fix `fdbdb31` (PR #14). `backend/tests/unit/test_personalized_recommendations.py::TestRecommendationsArePersonalized` (4 passed). Full suite 493 passed on `fdbdb31` |
| **DEF-FND-007** | FND-07 | Quiz score denominator counts soft-deleted questions, deflating student scores. | S2 - Major | P2 - High | `backend/app/services/quiz_service.py:442` | Mustajaab Ul Fida Qadri | **OPEN** | CAPA-FND-007 | Awaiting Rework (planned regression test `test_quiz_scoring_ignores_soft_deleted_questions`, not yet written) |
| **DEF-FND-008** | FND-08 | `has_quiz_questions` queries wrong table, allowing topics with questions to be deleted without FK. | S2 - Major | P3 - Normal | `backend/app/repositories/course_repository.py:276` | Hiba / Mustajaab | **OPEN** | CAPA-FND-008 | Awaiting Rework (planned regression test `test_topic_deletion_blocked_by_unanswered_question_bank_items`, not yet written) |
| **DEF-FND-009** | FND-09 | `TopicCreate.order_index` defaults to 0, causing unhandled 500 error on duplicate index collision. | S2 - Major | P3 - Normal | `backend/app/schemas/course.py:126` | Hiba Zulfiqar | **OPEN** | CAPA-FND-009 | Awaiting Rework (planned regression test `test_create_topics_without_order_index_auto_increments_cleanly`, not yet written) |
| **DEF-FND-010** | FND-10 | Inactive prerequisite handling inconsistency between M3 and M4 causes permanent topic lock. | S2 - Major | P3 - Normal | `backend/app/services/learning_path_service.py:174` | Hiba / Toqeer | **OPEN** | CAPA-FND-010 | Awaiting Rework (planned regression test `test_deactivated_prerequisite_does_not_permanently_lock_learning_path`, not yet written) |
| **DEF-FND-011** | FND-11 | Quiz attempts omit unanswered questions from adaptive history; idempotency key ignored. | S2 - Major | P2 - High | `backend/app/services/quiz_service.py:363` | Mustajaab Ul Fida Qadri | **OPEN** | CAPA-FND-011 | Awaiting Rework (planned regression test `test_quiz_attempt_idempotency_and_omitted_questions_recorded`, not yet written) |
| **DEF-FND-012** | FND-12 | Patch question validator desynchronizes options and `correct_option_index`. | S2 - Major | P2 - High | `backend/app/schemas/quiz.py:124` | Mustajaab Ul Fida Qadri | **OPEN** | CAPA-FND-012 | Awaiting Rework (planned regression test `test_patch_question_options_alone_validates_against_existing_index`, not yet written) |
| **DEF-FND-013** | FND-13 | `get_student_enrollments` allows instructors to inspect enrollments in courses they do not own (breaches NFR-06). | S1 - Critical | P1 - Immediate | `backend/app/services/course_service.py:506`<br>`backend/app/repositories/progress_repository.py` | Hiba Zulfiqar | **RESOLVED** | CAPA-FND-013 | Verified by `backend/tests/integration/test_batch1_security.py::TestFND13InstructorEnrollmentIsolation` (1/1 passed) |
| **DEF-FND-035** | FND-35 | `/auth/me` creates synthetic user profile for non-existent authenticated user ID. | S1 - Critical | P1 - Immediate | `backend/app/api/v1/endpoints/auth.py:64` | Toqeer Ahmed | **CLOSED** | CAPA-FND-035 | Failing test in `b0138ae`; fix in `f60c1d4` (PR #6). Retest 7 Dec 2026: `backend/tests/integration/test_batch1_security.py::TestFND35AuthMeMissingUser::test_auth_me_rejects_user_deleted_after_token_validation` (1/1 passed; fails at `b0138ae`) |
| **DEF-M3-001** | M3 Failure Injection (`backend/tests/integration/test_failure_injection.py`) | Database error during authentication returned a plain-text 500 instead of the JSON error envelope (NFR-14). | S2 - Major | P2 - High (proposed) | `backend/app/core/errors.py`<br>`backend/app/core/auth.py` | Toqeer Ahmed (fix commit `c73215d`) | **CLOSED** | CAPA-M3-05 | Strict xfail added in `32176c1`; fixed in `c73215d`. Retest 7 Dec 2026: `backend/tests/integration/test_failure_injection.py::TestFailureInjection::test_database_lock_during_authentication_returns_json_envelope` (PASSED) |
| **DEF-M3-002** | CAPA-M3-08 (observed in M3 failure injection) | Quiz submission HTTP 500 `detail` includes raw exception text (`Atomic quiz submission transaction failed: {exc!s}`), which discloses internal details (information disclosure). | S2 - Major | P2 - High (proposed) | `backend/app/services/quiz_service.py:573` | Mustajaab Ul Fida Qadri | **OPEN** (Retained-Open) | CAPA-M3-08 | No fix yet. Kept out of refactoring R3 on purpose (see `docs/sqa/refactoring/R3_submit_quiz_attempt.md`). Pinned by `backend/tests/unit/test_quiz_submit_characterization.py::TestSubmitPersistenceFailureCharacterization::test_commit_failure_returns_500_with_exact_detail_and_chains_cause`, which must change with the fix |
| **DEF-M3-003** | Demo rehearsal (browser, end-to-end) | Frontend read field names the API does not return. Student dashboard showed "0 of 0 topics mastered" and "NaN%" recommendation scores. Instructor roster cells were empty, and opening "Question Performance Stats" crashed the page (`TypeError: Cannot read properties of undefined (reading 'toFixed')`). | S2 - Major | P2 - High (proposed) | `frontend/src/utils/progressView.js`<br>`frontend/src/utils/analyticsView.js` | `14f3d0f` | **CLOSED** | CAPA-M3-10 | RED `ef044df`, `b21fa39`; fix `ae04c71`, `ccc01b7`. `frontend/test/progress_view.test.js` (4) and `frontend/test/analytics_view.test.js` (5). `npm test`: 16 passed (was 4). Browser check: dashboard shows "1 of 3 topics mastered", question stats render, roster shows per-topic mastery |

---

## 3. Detailed Defect Records (IEEE 1044 Compliant)

### [DEF-AUTH-001]: Frontend/Backend Token Format Mismatch (Live HTTP 401 Error)
- **Date Reported**: 2026-11-21
- **Reported By**: Toqeer Ahmed (Lead SQA Engineer)
- **Source**: FINAL-03 Critical Blocker Audit
- **Assigned To**: Toqeer Ahmed
- **Module Affected**: `frontend/src/context/presets.js`, `frontend/src/api/client.js`, `backend/app/core/auth.py`
- **Severity**: S1 - Critical
- **Priority**: P1 - Immediate
- **Target Baseline Commit**: `efeba33`

#### Description & Trigger Condition
The frontend presets in `frontend/src/context/presets.js` define preset tokens as `dev-token-student-101` and `dev-token-instructor-1`. The backend in `backend/app/core/auth.py` matches tokens against `re.compile(r"^Bearer\s+token-(\d+)-(student|instructor)$", re.I)`. When the frontend makes an API call, regex matching fails and returns HTTP 401 Unauthorized with `"Invalid authentication token format. Expected: Bearer token-<id>-<role>"`.

#### Requirement Violation
- NFR-04 (Token-based Session Authorization), NFR-14 (Reliability)

#### Expected Result
Default frontend personas should authenticate cleanly against the backend and render live dashboard data.

#### Actual Result
Live student dashboard and instructor analytics fail to load on clean startup due to HTTP 401 rejection.

#### Associated CAPA Reference
- `CAPA-AUTH-001` (Batch A fast-track closure)

#### Corrective Action Taken
1. **Frontend Alignment**:
   - Updated `frontend/src/context/presets.js` to define tokens strictly adhering to `token-<id>-<role>`:
     - `student` (ID: 101) $\rightarrow$ `token-101-student`
     - `instructor` (ID: 1) $\rightarrow$ `token-1-instructor`
     - `nonOwnerInstructor` (ID: 2) $\rightarrow$ `token-2-instructor`
   - Updated fallback authorization token in `frontend/src/api/client.js` from `'dev-token-student-101'` to `'token-101-student'`.
2. **Regression Test Suite**:
   - Created `backend/tests/unit/test_auth.py` with 18 unit and integration test cases covering:
     - Student preset credential authentication.
     - Instructor and non-owner instructor preset authentication.
     - Case insensitivity and whitespace handling.
     - Rejection of legacy mismatch token format (`dev-token-...`) with HTTP 401.
     - Rejection of missing/empty Authorization header with HTTP 401.
     - Rejection of malformed tokens and unauthorized roles with HTTP 401.
     - End-to-end authorized API requests against protected endpoints (`/api/v1/courses/{id}/progress` and `/api/v1/courses/{id}/analytics/mastery-distribution`).

#### Resolution & Verification
- **Status**: **RESOLVED**
- **Verified Date**: 2026-11-21
- **Verification Evidence**: All 18 regression tests in `backend/tests/unit/test_auth.py` passed; full backend suite of 105 tests passed in 1.10s. Frontend `vite build` completed cleanly; `oxlint` reported 0 errors and 0 warnings.

---

### [DEF-AUTH-002]: Authentication Lacks Cryptographic Signing and Expiry Validation
- **Date Reported**: 2026-11-21
- **Reported By**: Toqeer Ahmed (Lead SQA Engineer)
- **Source**: FINAL-03 Critical Blocker Audit
- **Assigned To**: Toqeer Ahmed
- **Module Affected**: `backend/app/core/auth.py`
- **Severity**: S1 - Critical
- **Priority**: P1 - Immediate
- **Target Baseline Commit**: `efeba33`

#### Description & Trigger Condition
`get_current_user` extracts `user_id` and `role` purely from regex capture groups from an unhashed plaintext bearer string. There is zero cryptographic signature validation, no secret key verification, and no expiration timestamp enforcement. Any client can forge any role or identity by modifying the authorization header.

#### Requirement Violation
- NFR-04 (Signed tokens with expiry time), NFR-05 (Server-side access control)

#### Expected Result
Tokens must be cryptographically signed JSON Web Tokens (JWT) verified against a secure secret key.

#### Actual Result
Tokens are simulated via plaintext string regex matching without cryptographic validity.

#### Associated CAPA Reference
- `CAPA-AUTH-002` (Batch B fast-track closure)

#### Corrective Action Taken
1. **Cryptographic JWT Implementation**:
   - Implemented standard JWT encoding and decoding in `backend/app/core/security.py` using `pyjwt` (HS256 algorithm) with mandatory 60-minute expiration.
   - Configured `JWT_SECRET_KEY` in `backend/app/core/config.py` using a secure 256-bit key.
2. **Server-Side Token Verification & Spoofing Prevention**:
   - Refactored `get_current_user` in `backend/app/core/auth.py` to validate JWT signatures, expiry timestamps, and required claims (`sub`, `role`, `exp`, `iat`).
   - Validates user identity and role against `UserRepository` to prevent user ID and role claim spoofing.
   - Guarded development fallback behind `settings.ALLOW_DEV_TOKENS=False` in production.

#### Resolution & Verification
- **Status**: **RESOLVED**
- **Verified Date**: 2026-11-21
- **Verification Evidence**: Verified by `backend/tests/unit/test_security_auth.py` (30/30 passed). Demonstrates rejection of invalid signatures, expired tokens, missing claims, malformed strings, and user/role spoofing.

---

### [DEF-AUTH-003]: Missing User Registration, Login, and Password Hashing Endpoints
- **Date Reported**: 2026-11-21
- **Reported By**: Toqeer Ahmed (Lead SQA Engineer)
- **Source**: FINAL-03 Critical Blocker Audit
- **Assigned To**: Toqeer Ahmed / Hiba Zulfiqar
- **Module Affected**: `backend/app/api/v1/endpoints/auth.py`, `backend/app/services/auth_service.py`, `backend/app/repositories/user_repository.py`, `backend/app/core/security.py`
- **Severity**: S1 - Critical
- **Priority**: P1 - Immediate
- **Target Baseline Commit**: `efeba33`

#### Description & Trigger Condition
No registration (`POST /api/v1/auth/register`) or login (`POST /api/v1/auth/login`) routes exist in the backend. `backend/app/api/v1/api.py` has the user/auth router mounts commented out. Passwords are never hashed using bcrypt or Argon2.

#### Requirement Violation
- FR-01 (User Registration), FR-02 (User Login/Logout), NFR-03 (Bcrypt/Argon2 Salted Hashes)

#### Expected Result
Backend provides registration and login endpoints that hash passwords using bcrypt and return signed session tokens.

#### Actual Result
Backend has zero authentication endpoints implemented.

#### Associated CAPA Reference
- `CAPA-AUTH-003` (Batch B / Batch D fast-track closure)

#### Corrective Action Taken
1. **Password Hashing (NFR-03, Decision D5)**:
   - Implemented `hash_password` and `verify_password` in `backend/app/core/security.py` using `bcrypt` with 12 rounds of salt.
   - Enforced 8 to 72 character bounds per Decision D5; passwords never logged or returned in responses.
2. **User Persistence**:
   - Created `backend/app/repositories/user_repository.py` managing `UserRecord` entities and seeding default personas.
3. **Authentication Business Logic & Endpoints**:
   - Created `backend/app/schemas/auth.py` with strict Pydantic v2 validation.
   - Created `backend/app/services/auth_service.py` with duplicate email rejection (HTTP 409) and generic login failure handling (HTTP 401).
   - Created `backend/app/api/v1/endpoints/auth.py` exposing `POST /register`, `POST /login`, and `GET /me`.
   - Mounted auth router on `/api/v1/auth` in `backend/app/api/v1/api.py`.

#### Resolution & Verification
- **Status**: **RESOLVED**
- **Verified Date**: 2026-11-21
- **Verification Evidence**: Verified by 30 security tests in `backend/tests/unit/test_security_auth.py` and 135 total backend tests passing. Endpoint contracts documented in `docs/api.md`.

---

### [DEF-DATA-001]: Volatile In-Memory Repositories & Total Data Loss Across Restart
- **Date Reported**: 2026-11-21
- **Reported By**: Toqeer Ahmed (Lead SQA Engineer)
- **Source**: FINAL-03 Critical Blocker Audit
- **Assigned To**: Toqeer Ahmed
- **Module Affected**: `backend/app/repositories/adaptive_repository.py`, `backend/app/repositories/progress_repository.py`
- **Severity**: S2 - Major
- **Priority**: P1 - Immediate
- **Target Baseline Commit**: `efeba33`

#### Description & Trigger Condition
All application entities (course settings, attempts, question stats, student responses) reside in Python dictionary structures (`self._course_settings`, `self._attempts`). Restarting Uvicorn clears all state. No ACID transactions (`commit`/`rollback`) or row locks exist.

#### Requirement Violation
- NFR-08 (Single Transaction Attempt Submission), NFR-09 (Referential Integrity), NFR-21 (Persistence)

#### Expected Result
Submitted quiz attempts, student progress records, and course settings must persist across server restarts.

#### Actual Result
All data is lost upon server reload or restart.

#### Associated CAPA Reference
- `CAPA-DATA-001` (Batch C fast-track closure)

#### Corrective Action Taken
1. **SQLAlchemy 2.0 ORM Integration**:
   - Added `sqlalchemy>=2.0.0,<3.0.0` dependency to `backend/requirements.txt`.
   - Created `backend/app/db/base.py` (`DeclarativeBase`) and `backend/app/db/session.py` providing dialect-agnostic engine creation, session factory (`SessionLocal`), and `init_db()` startup hook.
2. **Declarative Persistence Models**:
   - Created `backend/app/models/adaptive.py` (`CourseSettingsModel`, `StudentTopicResponseModel`, `CourseTopicModel`).
   - Created `backend/app/models/progress.py` (`EnrollmentModel`, `CourseOwnerModel`, `AttemptModel`, `QuestionStatsModel`).
   - Created `backend/app/models/user.py` (`UserModel`).
   - Registered all models with `Base.metadata` in `backend/app/models/__init__.py`.
3. **Persistent Transactional Repositories**:
   - Refactored `AdaptiveRepository`, `ProgressRepository`, and `UserRepository` to execute queries and transactional commits/rollbacks via SQLAlchemy sessions.
   - Maintained 100% backward compatibility for all public method signatures, domain dataclass return types (`MasteryParameters`, `ResponseRecord`, `TopicRecommendationInput`, `AttemptRecord`, `QuestionStatsRecord`), and caller contracts.
   - Seeded default personas (`student@adaptlearn.edu`, `instructor@adaptlearn.edu`) upon database initialization.
4. **App Startup Hook**:
   - Updated `backend/app/main.py` lifespan handler to invoke `init_db()` ensuring all tables exist before serving HTTP traffic.
5. **Restart Survival & Concurrency Tests**:
   - Authored comprehensive test suite in `backend/tests/unit/test_persistence.py` demonstrating data persistence across repository instance destruction and recreation against physical SQLite database files.

#### Resolution & Verification
- **Status**: **RESOLVED**
- **Verified Date**: 2026-11-21
- **Verification Evidence**: All 9 persistence tests in `backend/tests/unit/test_persistence.py` passed; 144 total backend tests passing. State reload verified on disk with zero data loss.

---

### [DEF-MOD-001]: Missing Teammate Modules M1 and M2 on Main Branch
- **Date Reported**: 2026-11-21
- **Reported By**: Toqeer Ahmed (Lead SQA Engineer)
- **Source**: FINAL-03 Critical Blocker Audit
- **Assigned To**: Hiba Zulfiqar / Mustajaab Ul Fida Qadri
- **Module Affected**: `backend/app/api/v1/api.py`, `backend/app/models/`
- **Severity**: S1 - Critical
- **Priority**: P1 - Immediate
- **Target Baseline Commit**: `efeba33`

#### Description & Trigger Condition
Neither Hiba (M1/M4) nor Mustajaab (M2) has pushed code to the repository. The router mounts in `api.py` are commented out, and database models in `app/models/` are empty docstrings.

#### Requirement Violation
- FR-01 through FR-14 (User Management, Course Management, Question Authoring, Quiz Taking)

#### Expected Result
Integrated multi-module backend with M1, M2, M3, M4, and M5 active on `main`.

#### Actual Result
Module 1 is absent from the Git repository. Module 2 was initially absent from `main`.

#### Associated CAPA Reference
- `CAPA-MOD-001` (Batch D fast-track closure)

#### Corrective Action Taken (Module 2 — Mustajaab Ul Fida Qadri)
1. **Relational Models (`backend/app/models/quiz.py`)**:
   - Implemented `QuestionModel`, `QuizModel`, `QuizQuestionModel`, and `AttemptAnswerModel` registered with `Base.metadata`.
2. **Persistent Repository (`backend/app/repositories/quiz_repository.py`)**:
   - Implemented question CRUD, soft-delete check (`AttemptAnswerModel` check), ordered quiz assembly, and active practice question filtering.
3. **Pydantic v2 Schemas (`backend/app/schemas/quiz.py`)**:
   - Implemented strict input validation and student-safe response projection stripping answers and explanations prior to submission.
4. **Service & Atomic Transaction (`backend/app/services/quiz_service.py`)**:
   - Implemented question authoring, quiz lifecycle, and single atomic database transaction persisting attempt summary, attempt answers, question performance stats (FR-24), and adaptive topic responses (FR-16).
5. **REST API Endpoints (`backend/app/api/v1/endpoints/quizzes.py`)**:
   - Exposed all quiz management, practice generation, and taking/scoring endpoints with RBAC enforcement.
6. **Automated Verification Suite (56 Automated Tests)**:
   - `backend/tests/unit/test_quiz_repository.py` (9 passed)
   - `backend/tests/unit/test_quiz_schemas.py` (18 passed)
   - `backend/tests/unit/test_quiz_service.py` (14 passed)
   - `backend/tests/unit/test_quiz_scoring.py` (11 passed, white-box basis path testing)
   - `backend/tests/integration/test_quiz_api.py` (4 passed)

#### Resolution & Verification
- **Status**: **PARTIALLY RESOLVED** (Module 2 100% verified on `feature/m2-quiz-engine`; Module 1 pending)
- **Verified Date**: 2026-11-21
- **Verification Evidence**: All 56 Module 2 tests passing in 8.5s; 83/83 total regression tests passing. Zero regressions across existing persistence and recommendation strategy suites.

---

### [DEF-ARCH-001]: Absence of Creational Design Pattern (Factory Method)
- **Date Reported**: 2026-11-21
- **Reported By**: Toqeer Ahmed (Lead SQA Engineer)
- **Source**: FINAL-03 Critical Blocker Audit
- **Assigned To**: Toqeer Ahmed
- **Module Affected**: `backend/app/engine/recommendation_strategy.py`
- **Severity**: S3 - Moderate
- **Priority**: P2 - High
- **Target Baseline Commit**: `efeba33`

#### Description & Trigger Condition
The SE423 rubric requires at least 3 design patterns, including at least one creational pattern. Currently, only the Strategy pattern (`RecommendationStrategy`) and Repository pattern exist. Instantiation is handled by a simple dictionary lookup helper rather than a formal GoF Factory Method hierarchy.

#### Requirement Violation
- SE423 Course Rubric (Design Pattern Requirements)

#### Expected Result
Formal GoF Factory Method pattern implemented with abstract creator and concrete creator classes.

#### Actual Result
Only a flat dictionary lookup helper `get_recommendation_strategy()` exists.

#### Associated CAPA Reference
- `CAPA-ARCH-001` (Batch B fast-track closure)

#### Corrective Action Taken
1. **Abstract Creator Abstraction**:
   - Created `RecommendationStrategyCreator(ABC)` in `backend/app/engine/recommendation_strategy.py` declaring the abstract factory method `create_strategy() -> RecommendationStrategy` and template method `recommend()`.
2. **Concrete Creator**:
   - Created `RuleBasedStrategyCreator(RecommendationStrategyCreator)` in `backend/app/engine/recommendation_strategy.py` overriding `create_strategy()` to instantiate `RuleBasedRecommendationStrategy`.
3. **Creator Registry & Dependency Inversion**:
   - Implemented `STRATEGY_CREATORS` registry and `get_strategy_creator()` resolver.
   - Refactored `AdaptiveService` in `backend/app/services/adaptive_service.py` to depend on `RecommendationStrategyCreator` abstraction.
4. **Unit & Architecture Testing**:
   - Authored unit test suite in `backend/tests/unit/test_recommendation_strategy.py` (`TestFactoryMethodPattern`) covering instantiation guards, polymorphic creators, creator delegation, and registry resolution.

#### Resolution & Verification
- **Status**: **RESOLVED**
- **Verified Date**: 2026-11-21
- **Verification Evidence**: Verified by 18 unit tests in `backend/tests/unit/test_recommendation_strategy.py` (all passed in 0.06s) and 150 total backend tests. AST layer scanner confirmed zero forbidden imports in `app/engine/`.

---

### [DEF-FE-001]: Frontend Assessment and Auth Views in Simulated/Blocked Mode
- **Date Reported**: 2026-11-21
- **Reported By**: Toqeer Ahmed (Lead SQA Engineer)
- **Source**: FINAL-03 Critical Blocker Audit
- **Assigned To**: Toqeer Ahmed
- **Module Affected**: `frontend/src/components/AssessmentView.jsx`, `frontend/src/components/AuthView.jsx`
- **Severity**: S2 - Major
- **Priority**: P2 - High
- **Target Baseline Commit**: `efeba33`

#### Description & Trigger Condition
`AuthView.jsx` validates registration/login on the client but reports that backend endpoints are BLOCKED. `AssessmentView.jsx` displays static preview questions and blocks question authoring submission.

#### Requirement Violation
- FR-01, FR-02, FR-08..FR-14

#### Expected Result
Frontend views connect to live functional backend APIs.

#### Actual Result
Views operate in preview/blocked simulation mode.

#### Associated CAPA Reference
- `CAPA-FE-001` (Batch A / Batch D fast-track closure)

#### Resolution & Verification
- **Status**: **OPEN**

---

### [DEF-DOC-001]: SQA Documentation Test Count Discrepancy (82 vs. 87 Tests)
- **Date Reported**: 2026-11-21
- **Reported By**: Toqeer Ahmed (Lead SQA Engineer)
- **Source**: FINAL-03 Critical Blocker Audit
- **Assigned To**: Toqeer Ahmed
- **Module Affected**: `docs/sqa/requirements_traceability_matrix.md`, `risk_register.md`, `formal_inspection_report.md`
- **Severity**: S3 - Moderate
- **Priority**: P2 - High
- **Target Baseline Commit**: `efeba33`

#### Description & Trigger Condition
Documents authored during SQA-01..04 state an 82-test evidence baseline. Task INT-01 added 5 cross-module integration tests, bringing the verified suite to 87 tests. Later documents cite 87 tests, creating an internal documentation inconsistency.

#### Requirement Violation
- IEEE Std 1012 (Verification & Traceability Consistency)

#### Expected Result
All quality documents cite the identical, accurate automated test count (87 passed tests).

#### Actual Result
Earlier SQA documents report 82 tests, out of sync with actual 87 tests.

#### Corrective Action Taken
1. Executed full automated regression suite verifying exact test distribution across 14 test modules (150 tests total).
2. Updated all upstream and downstream SQA documentation (`requirements_traceability_matrix.md`, `test_execution_report.md`, `verification_validation_plan.md`, `risk_register.md`, `formal_inspection_report.md`) to cite the verified 150-test evidence baseline.
3. Aligned RTM status and test execution reports with verified post-fix implementation artifacts.

#### Resolution & Verification
- **Status**: **RESOLVED**
- **Verified Date**: 2026-11-21
- **Verification Evidence**: All SQA documents synchronized to cite 150 automated passing tests; verified by Pytest run (`150 passed in 35.39s`).

---

### [DEF-CONC-001]: Race Condition on First-Time Course Adaptive Settings Creation
- **Date Reported**: 2026-11-22
- **Reported By**: Antigravity (Lead SQA Engineer)
- **Source**: Concurrency & Race-Condition Audit
- **Assigned To**: Toqeer Ahmed
- **Module Affected**: `backend/app/repositories/adaptive_repository.py:55`
- **Severity**: S2 - Major
- **Priority**: P1 - Immediate
- **Target Baseline Commit**: `integration/m2-mustajaab`

#### Description & Trigger Condition
When multiple concurrent requests attempt to configure or save adaptive parameters for a newly initialized course, both threads execute check-then-insert (`session.query(CourseSettingsModel).filter_by(course_id=course_id).first()` returns None). Both threads invoke `session.add(CourseSettingsModel(course_id=course_id))`. The second thread's `session.commit()` fails with `sqlalchemy.exc.IntegrityError: (sqlite3.IntegrityError) UNIQUE constraint failed: course_adaptive_settings.course_id`.

#### Requirement Violation
- NFR-08 (Transactional Integrity & ACID Compliance), FR-20 (View and update adaptive parameters)

#### Expected Result
Concurrent updates to course adaptive parameters must be atomic and idempotent without crashing or bubbling uncaught `IntegrityError` exceptions to callers.

#### Actual Result
Second thread crashes with uncaught `IntegrityError`, failing the request.

#### Corrective Action Taken
In `AdaptiveRepository.save_course_settings`, wrapped `session.commit()` with a `try...except IntegrityError` block. Upon encountering a collision from a concurrent insert, the session rolls back, re-fetches the newly committed row, updates the parameters, and commits cleanly. Verified in `test_mixed_concurrent_workload_database_integrity`.

#### Resolution & Verification
- **Status**: **RESOLVED**
- **Verified Date**: 2026-11-22
- **Verification Evidence**: `backend/tests/integration/test_concurrency.py` passed 5 consecutive runs with zero flakiness.

---

### [DEF-CONC-002]: Race Condition on Concurrent Student Enrollment and Course Ownership Initialization
- **Date Reported**: 2026-11-22
- **Reported By**: Antigravity (Lead SQA Engineer)
- **Source**: Concurrency & Race-Condition Audit
- **Assigned To**: Toqeer Ahmed
- **Module Affected**: `backend/app/repositories/progress_repository.py:74,94`
- **Severity**: S2 - Major
- **Priority**: P1 - Immediate
- **Target Baseline Commit**: `integration/m2-mustajaab`

#### Description & Trigger Condition
Concurrent enrollment requests for the same student and course (`(student_id, course_id)`) or concurrent ownership assignments for the same course both execute check-then-insert before either transaction commits. The losing thread fails on `session.commit()` with `IntegrityError` due to `UniqueConstraint("student_id", "course_id")` or primary key collision.

#### Requirement Violation
- NFR-08 (Transactional Integrity), FR-04 & FR-21 (Student Enrollment Idempotency)

#### Expected Result
Enrollment is an idempotent operation; duplicate concurrent requests should safely ensure the student is enrolled without crashing.

#### Actual Result
Concurrent enrollment calls crashed with unhandled `IntegrityError`.

#### Corrective Action Taken
In `ProgressRepository.enroll_student` and `ProgressRepository.set_course_owner`, wrapped commits in `try...except IntegrityError` handlers with automatic rollback and re-query mechanisms.

#### Resolution & Verification
- **Status**: **RESOLVED**
- **Verified Date**: 2026-11-22
- **Verification Evidence**: `test_concurrent_enrollment_attempts_are_idempotent` passed 10 simultaneous threads without errors.

---

### [DEF-CONC-003]: SQLite Connection Lock Timeout Contention Under Multithreaded Writes
- **Date Reported**: 2026-11-22
- **Reported By**: Antigravity (Lead SQA Engineer)
- **Source**: Concurrency & Race-Condition Audit
- **Assigned To**: Toqeer Ahmed
- **Module Affected**: `backend/app/db/session.py:17`
- **Severity**: S3 - Moderate
- **Priority**: P2 - High
- **Target Baseline Commit**: `integration/m2-mustajaab`

#### Description & Trigger Condition
Under heavy concurrent write bursts, Python's default SQLite connection timeout of 5.0 seconds was susceptible to `sqlite3.OperationalError: database is locked`.

#### Requirement Violation
- NFR-14 (System Reliability & Fault Tolerance)

#### Expected Result
Concurrent transactions should queue gracefully without premature lock timeouts.

#### Actual Result
Potential lock acquisition failure under sustained high-concurrency writes.

#### Corrective Action Taken
Configured `timeout: 30.0` in `connect_args` for SQLite engine initialization in `backend/app/db/session.py`.

#### Resolution & Verification
- **Status**: **RESOLVED**
- **Verified Date**: 2026-11-22
- **Verification Evidence**: Mixed-load test with 12 parallel threads (`test_mixed_concurrent_workload_database_integrity`) executed cleanly with 0 database lock errors.

---

### [DEF-FND-001]: Adaptive Endpoints Lack Authentication and Course Ownership Authorization
- **Date Reported**: 2026-11-22
- **Reported By**: Sawaiz (Fagan Inspection Report / FND-01)
- **Source**: Formal Fagan Inspection Batch 1
- **Assigned To**: Toqeer Ahmed
- **Module Affected**: `backend/app/api/v1/endpoints/adaptive.py`
- **Severity**: S1 - Critical
- **Priority**: P1 - Immediate
- **Target Baseline Commit**: `integration/m2-mustajaab`

#### Description & Trigger Condition
Adaptive endpoints (`GET/PUT /courses/{id}/adaptive-settings`, `GET /courses/{id}/recommendations`, `POST /courses/{id}/recalculate-mastery`) completely lacked authentication dependencies (`CurrentUser`) and authorization checks, allowing unauthenticated callers or non-owner instructors to modify settings, view recommendations, or recalculate mastery.

#### Requirement Violation
- NFR-04 (Token-based Session Authorization), NFR-05 (Server-side Role-based Access Control), NFR-06 (Student Privacy Isolation)

#### Corrective Action Taken
Added `CurrentUser` and `ProgressRepository` dependencies to all 4 adaptive router endpoints. Enforced that adaptive settings and mastery recalculation require `instructor` role AND course ownership (`progress_repo.get_course_owner(course_id) == current_user.id`). Enforced that recommendations require authentication, with students restricted to courses they are enrolled in and instructors restricted to courses they own.

#### Resolution & Verification
- **Status**: **RESOLVED**
- **Verified Date**: 2026-11-22
- **Verification Evidence**: `backend/tests/integration/test_batch1_security.py::TestFND01AdaptiveEndpointsSecurity` (4 tests passed: unauthenticated 401, non-owner instructor 403, unenrolled student 403, authorized access 200).

---

### [DEF-FND-002]: Unsigned Development Tokens Allow Forging Nonexistent Users and Insecure Production Defaults
- **Date Reported**: 2026-11-22
- **Reported By**: Sawaiz (Fagan Inspection Report / FND-02)
- **Source**: Formal Fagan Inspection Batch 1
- **Assigned To**: Toqeer Ahmed
- **Module Affected**: `backend/app/core/auth.py:122`, `backend/app/core/config.py:48`
- **Severity**: S1 - Critical
- **Priority**: P1 - Immediate
- **Target Baseline Commit**: `integration/m2-mustajaab`

#### Description & Trigger Condition
Dev tokens (`token-<id>-<role>`) were parsed purely with regex without verifying against the database, allowing arbitrary user IDs (e.g. `token-999-instructor`) to masquerade as valid users. Furthermore, production environment settings allowed `ALLOW_DEV_TOKENS=True` and fallback to default development JWT secrets.

#### Requirement Violation
- NFR-04 (Signed Session Tokens & Verification), NFR-20 (Secure Configuration Management)

#### Corrective Action Taken
1. In `get_current_user`, dev tokens now query `user_repo.get_by_id(dev_id)`. Nonexistent users return 401 Unauthorized; mismatched role claims return 401 Unauthorized.
2. In `backend/app/core/config.py`, added a Pydantic `model_validator` enforcing that when `ENVIRONMENT="production"`, `ALLOW_DEV_TOKENS` cannot be True and `JWT_SECRET_KEY` cannot match the default insecure development secret.

#### Resolution & Verification
- **Status**: **RESOLVED**
- **Verified Date**: 2026-11-22
- **Verification Evidence**: `backend/tests/integration/test_batch1_security.py::TestFND02DevTokenSecurity` (4 tests passed: nonexistent user rejected 401, mismatched role rejected 401, production rejects dev tokens, production rejects default secret).

---

### [DEF-FND-003]: UserRepository Unconditionally Seeds Default Development Personas in Production
- **Date Reported**: 2026-11-22
- **Reported By**: Sawaiz (Fagan Inspection Report / FND-03)
- **Source**: Formal Fagan Inspection Batch 1
- **Assigned To**: Toqeer Ahmed
- **Module Affected**: `backend/app/repositories/user_repository.py:36`
- **Severity**: S1 - Critical
- **Priority**: P1 - Immediate
- **Target Baseline Commit**: `integration/m2-mustajaab`

#### Description & Trigger Condition
`UserRepository.seed_default_users()` executed unconditionally on repository instantiation, inserting static demonstration accounts with known default passwords in any environment including production.

#### Requirement Violation
- NFR-03 (Secure Credential Storage), NFR-20 (Secure Configuration Isolation)

#### Corrective Action Taken
Guarded `seed_default_users()` with `if settings.ENVIRONMENT.lower() in ("development", "test", "testing"):`, preventing default user seeding in production while safely preserving demo personas in local test and development environments.

#### Resolution & Verification
- **Status**: **RESOLVED**
- **Verified Date**: 2026-11-22
- **Verification Evidence**: `backend/tests/integration/test_batch1_security.py::TestFND03UserRepositorySeeding` (2 tests passed: seeding in development, zero seeding in production).

---

### [DEF-FND-004 / SEC-RSK-001]: User Registration Allows Direct Client Role Self-Selection
- **Date Reported**: 2026-11-22
- **Reported By**: Sawaiz (Fagan Inspection Report / FND-04)
- **Source**: Formal Fagan Inspection Batch 1
- **Assigned To**: Toqeer Ahmed / Hiba Zulfiqar
- **Module Affected**: `backend/app/schemas/auth.py:12`
- **Severity**: S3 - Moderate
- **Priority**: P4 - Low
- **Target Baseline Commit**: `integration/m2-mustajaab`

#### Description & Trigger Condition
The registration endpoint allows clients to specify `role: "student"` or `role: "instructor"`, allowing arbitrary self-provisioning of instructor privileges.

#### Requirement Alignment & Disposition
Per official project specification **FR-01** ("System shall provide a registration interface allowing new users to create an account by providing name, email, password, and role (student or instructor)"), this is explicit intended system behavior for an academic demonstration prototype. Documented as an accepted security risk (`SEC-RSK-001`). Preserved intentionally without breaking baseline contract.

#### Resolution & Verification
- **Status**: **ACCEPTED RISK**
- **Verified Date**: 2026-11-22
- **Verification Evidence**: `backend/tests/integration/test_batch1_security.py::test_fnd04_registration_role_selection_preserved_as_accepted_risk` passed.

---

### [DEF-FND-005]: Quiz Creation Question Validation Omits Foreign Course and Inactive Questions
- **Date Reported**: 2026-11-22
- **Reported By**: Sawaiz (Fagan Inspection Report / FND-05)
- **Source**: Formal Fagan Inspection Batch 1
- **Assigned To**: Mustajaab Ul Fida Qadri / Toqeer Ahmed
- **Module Affected**: `backend/app/services/quiz_service.py:201`
- **Severity**: S1 - Critical
- **Priority**: P1 - Immediate
- **Target Baseline Commit**: `integration/m2-mustajaab`

#### Description & Trigger Condition
`QuizService.create_quiz()` did not validate that `question_ids` exist, are currently active, and belong to the target `course_id`, allowing quizzes to link questions from foreign courses or soft-deleted questions.

#### Requirement Violation
- FR-10 (Instructor Quiz Creation), NFR-06 (Multi-Tenant Course Isolation), NFR-09 (Data Integrity)

#### Corrective Action Taken
In `create_quiz()`, added explicit question validation iterating through all `payload.question_ids`:
1. Verify question existence (returns HTTP 400 if nonexistent).
2. Verify course ownership (`q.course_id == course_id`, returns HTTP 400 if foreign).
3. Verify question active status (`q.is_active is True`, returns HTTP 400 if soft-deleted).

#### Resolution & Verification
- **Status**: **RESOLVED**
- **Verified Date**: 2026-11-22
- **Verification Evidence**: `backend/tests/integration/test_batch1_security.py::TestFND05QuizQuestionValidation` (3 tests passed: foreign question rejected 400, nonexistent question rejected 400, inactive question rejected 400).

---

### [DEF-FND-006]: Recommendations Ignore the Requesting Student's Mastery
- **Date Reported**: 2026-12-07
- **Reported By**: Demo rehearsal (`demo_seed.py` on a fresh database). Earlier logged as Fagan FND-06
- **Source**: Dynamic end-to-end check (demo rehearsal). The Fagan inspection had recorded the same finding as a static review item
- **Assigned To**: Toqeer Ahmed
- **Module Affected**: `backend/app/services/adaptive_service.py:119`
- **Severity**: S2 - Major
- **Priority**: P2 - High
- **Target Baseline Commit**: `ba230a1` (parent of the RED commit `47452fe`)

#### Description & Trigger Condition
`GET /courses/{id}/recommendations` returned the same course-level list to every student. In the rehearsal, Alice scored 3/3 on Arrays. Her learning path then showed Arrays as Proficient, but her recommendations still showed Arrays as "Not Assessed" with score 0.

Root cause: `AdaptiveService.get_recommendations` accepted `student_id` (default `1`) but never used it.

#### Requirement Violation
- FR-18 (individualised recommendations per student)

#### Expected Result
Each student's recommendations reflect that student's own mastery. The recommendations and the learning path agree.

#### Actual Result (before fix)
Every student received the same course-level recommendations, based on stored course-level mastery.

#### Corrective Action Taken
1. `47452fe` (RED): added `tests/unit/test_personalized_recommendations.py` with 4 tests. Two failed on the old code. Two control tests passed.
2. `fdbdb31` (GREEN): `get_recommendations` now takes `student_id=None`. When a student id is given, a new helper, `_with_student_mastery`, computes each topic's mastery from that student's responses, using the course's settings through `MasteryCalculator`. The instructor view stays course-level.
3. `fdbdb31`: updated `test_get_recommendations_tc_18_3_scenario` in `tests/integration/test_adaptive_api.py`. That test relied on the defect, because it showed course-level stored mastery to student 101. Student 101 now has real responses (5 Easy answers per topic). The TC-18-3 scores and order are unchanged.

#### Resolution & Verification
- **Status**: **CLOSED**
- **Verified Date**: 2026-12-07
- **Verification Evidence**: `backend/tests/unit/test_personalized_recommendations.py::TestRecommendationsArePersonalized` (4 passed on `fdbdb31`). `backend/tests/integration/test_adaptive_api.py::TestRecommendationsEndpoint::test_get_recommendations_tc_18_3_scenario` (passed). Full suite: 493 passed, 0 failed. Line coverage 95% (2,994 statements). `adaptive_service.py` 96% (was 94%).
- **Note**: The M3 audit (CAPA-FND-006) first said students already received their own recommendations. That was wrong. It was corrected after the rehearsal.
- **Known design point (not a defect)**: the rule-based engine ranks non-Proficient topics even when their prerequisites are not met. The learning path only sends unlocked topics to the engine, so a locked topic can still appear as "practice recommended" on the dashboard. This is the existing TC-18 engine rule.

---

### [DEF-FND-013]: Instructor Visibility Allowed Viewing Enrollments for Foreign Courses
- **Date Reported**: 2026-11-22
- **Reported By**: Sawaiz (Fagan Inspection Report / FND-13)
- **Source**: Formal Fagan Inspection Batch 1
- **Assigned To**: Hiba Zulfiqar / Toqeer Ahmed
- **Module Affected**: `backend/app/services/course_service.py:506`, `backend/app/repositories/progress_repository.py`
- **Severity**: S1 - Critical
- **Priority**: P1 - Immediate
- **Target Baseline Commit**: `integration/m2-mustajaab`

#### Description & Trigger Condition
Instructors querying student enrollments could see all course enrollments for a student across the entire institution, leaking student participation in courses taught by other instructors.

#### Requirement Violation
- NFR-06 (Student Privacy and Course Isolation)

#### Corrective Action Taken
Enforced course ownership filtering in enrollment queries: instructors can only view enrollment records for courses they explicitly own. Foreign course enrollments are filtered out.

#### Resolution & Verification
- **Status**: **RESOLVED**
- **Verified Date**: 2026-11-22
- **Verification Evidence**: `backend/tests/integration/test_batch1_security.py::TestFND13InstructorEnrollmentIsolation` (1 test passed: instructor restricted to owned course enrollments).

---

### [DEF-M3-001]: Database Error During Authentication Returns Plain-Text 500 (NFR-14)
- **Date Reported**: 2026-12-07
- **Reported By**: M3 failure-injection suite (test added in commit `32176c1`)
- **Source**: M3 Failure Injection (`backend/tests/integration/test_failure_injection.py`); CAPA-M3-05 in `docs/sqa/M3_final_audit.md`
- **Assigned To**: Toqeer Ahmed (fix commit `c73215d`)
- **Module Affected**: `backend/app/core/errors.py`, `backend/app/core/auth.py` (bearer-token validation path)
- **Severity**: S2 - Major
- **Priority**: P2 - High (proposed)
- **Detected At**: `32176c1` (test added as a strict xfail)

#### Description & Trigger Condition
A database error (a simulated `SQLAlchemyError` lock) raised while the bearer token was being checked against the user table (`UserRepository.get_by_id`) was not caught by any handler. The client received a plain-text `500 Internal Server Error` instead of the JSON error envelope. The existing handlers covered only `HTTPException` and request validation errors.

#### Requirement Violation
- NFR-14 (plain-language error messages with no internal details exposed)

#### Expected Result
HTTP 500 with the JSON error envelope and a generic message. No stack trace or internal text.

#### Actual Result (before fix)
Plain-text `500 Internal Server Error` response, as recorded in the xfail reason in `32176c1`.

#### Corrective Action Taken
1. `32176c1`: added the failing test as a strict xfail, so the defect was documented without blocking CI.
2. `c73215d`: added `SQLAlchemyError` and catch-all handlers in `backend/app/core/errors.py`. These return a uniform 500 JSON envelope with a generic message. The xfail marker was removed, so the test now runs as a normal regression test.

#### Resolution & Verification
- **Status**: **CLOSED**
- **Verified Date**: 2026-12-07
- **Verification Evidence**: `backend/tests/integration/test_failure_injection.py::TestFailureInjection::test_database_lock_during_authentication_returns_json_envelope` PASSED in the M3 final run on `2bea4a9`. The two files `test_failure_injection.py` and `test_concurrency.py` gave 12 passed.

---

### [DEF-M3-003]: Frontend Read Field Names the Progress and Analytics APIs Do Not Return
- **Date Reported**: 2026-12-07
- **Reported By**: End-to-end demo rehearsal in the browser
- **Source**: Dynamic end-to-end check (browser demo rehearsal)
- **Assigned To**: Toqeer Ahmed (M5 analytics owner)
- **Module Affected**: Student dashboard and instructor analytics views (`frontend/src`), via the progress and analytics APIs
- **Severity**: S2 - Major
- **Priority**: P2 - High (proposed)
- **Target Baseline Commit**: `14f3d0f` (branch `fix/fnd-006-personalized-recommendations`, PR #14)

#### Description & Trigger Condition
The student dashboard read `progress.topics`, `mastery_score` and `response_count`. `GET /courses/{id}/progress` returns `topic_breakdown` with `score`. The mastery table was empty ("0 of 0 topics mastered"), and recommendation scores showed "NaN%".

The instructor analytics page read field names that the API does not return. The API returns `topic_masteries`, `score`, `correct_percentage`, `times_answered`, `correct_count` and `question_text`. The roster cells were empty. Opening "Question Performance Stats" crashed the whole page with `TypeError: Cannot read properties of undefined (reading 'toFixed')`.

#### Requirement Violation
FR-17 and FR-21 (dashboard mastery and completion), FR-18 and FR-19 (recommendation level and score), FR-22 (roster per-topic mastery) and FR-24 (question statistics). These are the IDs named in the headers of the new frontend tests.

#### Expected Result
The dashboard and analytics views show the values the API returns. Scores and roster cells are filled, and the stats page does not crash.

#### Actual Result (before fix)
Empty mastery table, `NaN%` scores, empty roster cells, and a page crash when the question statistics panel was opened.

#### Corrective Action Taken
1. RED: `ef044df` (dashboard test) and `b21fa39` (analytics test) were written first, against the API field names. The same class of defect was then found in the System Diagnostics badge: it read `health.status === 'ok'`, but `GET /health` returns `healthy`, so it always showed CHECKING. RED `99d1920` (`frontend/test/health_view.test.js`, 3 tests). Also in this set: stale module status text (said Modules 1 and 2 were pending backend endpoints), corrected in `111ce2a`, and raw `$N$` LaTeX in adaptive settings labels, removed in `14f3d0f`.
2. GREEN: `ae04c71` and `ccc01b7`, and `111ce2a` (`frontend/src/utils/healthView.js`). The field mapping moved into pure helpers, `frontend/src/utils/progressView.js` and `frontend/src/utils/analyticsView.js`. The components call these helpers.
3. Root cause: frontend and backend field names drifted apart. No test checked the frontend against real API response shapes. The 4 existing frontend tests covered only the auth client.
4. Preventive action (CAPA-M3-10): the view-model helpers are tested against response shapes captured from the live API.

#### Resolution & Verification
- **Status**: **CLOSED**
- **Verified Date**: 2026-12-07
- **Verification Evidence**: `frontend/test/progress_view.test.js` (4 tests) and `frontend/test/analytics_view.test.js` (5 tests). `npm test`: 16 passed (was 4). Health badge: RED `99d1920` (`frontend/test/health_view.test.js`, 3 tests), GREEN `111ce2a` (`frontend/src/utils/healthView.js`); the same commit corrected stale module status text. Raw LaTeX fix `14f3d0f` (adaptive settings labels). `oxlint`: 0 warnings, 0 errors. `vite build`: OK. Browser check: the dashboard shows "1 of 3 topics mastered", the question stats render, and the roster shows per-topic mastery.

---

## 4. Defect Metrics & Current Quality Summary

Counts below were recounted from the Section 2 table on 7 Dec 2026 (M3 final).

- **Defect records in the Section 2 table**: **26**
- **Closed / resolved**: **16** (`DEF-AUTH-001..003`, `DEF-DATA-001`, `DEF-ARCH-001`, `DEF-DOC-001`, `DEF-CI-001`, `DEF-FND-001`, `DEF-FND-002`, `DEF-FND-003`, `DEF-FND-005`, `DEF-FND-006`, `DEF-FND-013`, `DEF-FND-035`, `DEF-M3-001`, `DEF-M3-003`)
- **Partially resolved**: **1** (`DEF-MOD-001`, awaiting the Module 1 merge)
- **Open**: **8** (`DEF-FE-001`, `DEF-FND-007` to `DEF-FND-012`, `DEF-M3-002`). All 8 are S2. None is S1
- **Accepted risks**: **1** (`DEF-FND-004` / `SEC-RSK-001`, registration role self-selection per FR-01)
- **Detailed records in Section 3**: **20** (17 earlier records, plus `DEF-M3-001`, `DEF-FND-006` and `DEF-M3-003`)
- **Related records not in the Section 2 table**: `DEF-CONC-001..003` (detail records marked RESOLVED, no table row)
- **Automated regression status (after the FND-006 fix, commit `fdbdb31`)**: **493 passed, 0 failed, 0 xfail, 0 skipped** (backend, pytest 9.2.0). The earlier M3 final run on `2bea4a9` gave 489. Frontend `npm test`: **16 passed** (after DEF-M3-003). Full evidence is in `docs/sqa/test_execution_report.md`.
- **Static analysis**: `ruff check .` passed. No function in `app/` is above McCabe complexity 10.
