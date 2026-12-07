# AdaptLearn: SE423 Milestone 3 Final Report
## Software Construction and Development

| Item | Detail |
| :--- | :--- |
| Course | Software Construction and Development (SE423) |
| Project | AdaptLearn: Adaptive Learning and Assessment Platform |
| Repository | https://github.com/toqeer-ahmed/AdaptLearn |
| Branch and baseline | `main` after PR #11 (final). Final code measured at `2bea4a9` (PR #10). Fixes for FND-006 and DEF-M3-003 (PR #14) measured at `fdbdb31`. |
| Date | 7 December 2026 |

### Team

| Member | GitHub identity | Role | Primary ownership |
| :--- | :--- | :--- | :--- |
| Toqeer Ahmed | `toqeer-ahmed` | Lead Architect and SQA Engineer | Module 3 (Adaptive Engine), Module 5 (Progress and Analytics), persistence, migrations, logging, concurrency, SQA documentation, refactoring R1, R2, R5 |
| Mustajaab Ul Fida Qadri | `mustajaab1` | Backend Engineer | Module 2 (Quiz and Assessment), question bank, atomic scoring, refactoring R3 (done, PR #9) |
| Hiba Zulfiqar | `Hiba Zulfiqar` / `hibazulfi` | Full-Stack Engineer | Module 1 (User and Course Management), Module 4 (Learning Paths), refactoring R4 (done, PR #8), final risk register and RTM (PR #11) |

Ownership in this report follows the git author of each commit and the module ownership assigned by the team.

---

## 1. Final system completeness and correctness (20%)

### 1.1 Modules

AdaptLearn is organised into five functional modules. Each module has one owner and a bounded set of files. The API surface is 59 operations in the OpenAPI schema.

| Module | Scope | Owner | Key files | API operations |
| :--- | :--- | :--- | :--- | :---: |
| M1 User and Course Management | Courses, topics, prerequisite graph, enrolment | Hiba Zulfiqar | `backend/app/models/course.py`, `backend/app/services/course_service.py`, `backend/app/api/v1/endpoints/courses.py` | 31 (`courses.py`) |
| M2 Quiz and Assessment | Question bank, quiz creation, atomic scoring | Mustajaab Ul Fida Qadri | `backend/app/services/quiz_service.py`, `backend/app/repositories/quiz_repository.py`, `backend/app/api/v1/endpoints/quizzes.py` | 12 (`quizzes.py`) |
| M3 Adaptive Engine | Difficulty-weighted mastery, policy levels, recommendations | Toqeer Ahmed | `backend/app/engine/mastery_calculator.py`, `mastery_policy.py`, `recommendation_strategy.py`, `backend/app/services/adaptive_service.py` | 4 (`adaptive.py`) |
| M4 Learning Paths | Personalised learning path per course | Hiba Zulfiqar | `backend/app/services/learning_path_service.py`, `backend/app/api/v1/endpoints/learning_paths.py` | 1 (`learning_paths.py`) |
| M5 Progress and Analytics | Student progress, attempt history, instructor analytics | Toqeer Ahmed | `backend/app/services/progress_service.py`, `analytics_service.py`, `backend/app/api/v1/endpoints/progress.py`, `analytics.py` | 5 (2 + 3) |
| Shared core | JWT and bcrypt authentication, errors, logging, configuration, database session | Toqeer Ahmed, Hiba Zulfiqar | `backend/app/core/`, `backend/app/db/session.py`, `backend/alembic/` | 3 auth, 1 health, 2 application root |

The 59 operations are the 57 operations in the router files plus `GET /` and `GET /health` declared at application level. The frontend uses the authentication, quiz, adaptive and progress and analytics operations. It does not provide screens for course, topic, enrolment or learning-path management. Those operations are reachable through the Swagger UI at `/docs` only.

### 1.2 Integration story

The Milestone 2 codebase existed as two divergent lines of development. The first line (Toqeer Ahmed) carried the adaptive engine, progress and analytics, authentication hardening and the frontend views. The second line (Hiba Zulfiqar and Mustajaab Ul Fida Qadri) carried the course management, learning path and quiz modules. Pull request #5 (`feature/m3-integration`) merged the two lines into `main` at merge commit `c34d02e`. The team recorded 14 conflicts during that merge. This count is taken from the team record and is not recoverable from the repository history.

The merge was followed by an Alembic migration, `64efac80ab14_add_m1_course_topic_tables.py` (commit `2b7cadc`). It revises the initial schema `7b925b02d747` and adds the M1 course, topic and prerequisite tables. The test `test_migrations.py` requires the Alembic head to match the ORM definitions (commit `f80d373`). The ORM defines 15 tables, not the 12 stated in the Milestone 2 report.

Post-merge integration checks recorded for this milestone are: 429 tests passing after the merge, ruff clean, frontend build passing, oxlint with 0 warnings and 0 errors across 14 files, and 4 frontend node tests passing.

### 1.3 Rubric minimum requirements (Section 3.1) against evidence

| Requirement | Evidence | Status |
| :--- | :--- | :--- |
| At least four modules | Five modules with owners (section 1.1) | Met |
| SOLID principles with justification | Section 6.2 gives a table with a code example for each principle | Met |
| At least three design patterns, including one creational | Factory Method (creational), Strategy, Repository (section 6.3). Factory Method and Strategy each currently have one concrete variant in code (see note below) | Met (see note) |
| Concurrent operation with thread-safety strategy | Request-scoped sessions, idempotent upserts, SQLite timeout, single-transaction submission (section 4) | Met |
| Defensive programming | Pydantic v2 boundary validation, centralised domain errors, redaction filter, atomic scoring (section 6.4) | Met |
| Persistent data layer with schema | SQLAlchemy 2.0 ORM, 15 tables, Alembic migrations `7b925b02d747` and `64efac80ab14` | Met |
| TDD with at least 60% core-logic coverage and red-green history | Overall line coverage 95%; core logic 91% to 100% (section 2); CI gate at 60% | Met |
| Hosted git with individual history | GitHub repository with per-member commit authors | Met |
| CI runs on push | `.github/workflows/ci.yml` runs on push to any branch and on pull requests into `main` | Met |
| Full end-to-end usage of all modules through the UI | The frontend has no course, enrolment, topic or learning-path screens. Those features are API only | Partially met |

**Note on patterns.** The code contains one concrete creator (`RuleBasedStrategyCreator`) and one concrete strategy (`RuleBasedRecommendationStrategy`). The Milestone 2 report lists two further strategies (`PrerequisiteFirst...` and `MasteryBalanced...`) and a `RecommendationStrategyFactory` class. None of these names exist in the code or the test suite at the time of writing. They appear only in the Milestone 2 documents. The pattern structure is present and tested, but the variation that the Strategy and Factory Method patterns are meant to support is not yet implemented. This gap is recorded as an open item in section 8.3.

---

## 2. TDD test suite and coverage (15%)

### 2.1 Test count trajectory

| Stage | Commit | Tests passing | Line coverage |
| :--- | :--- | :---: | :---: |
| Milestone 2 local baseline | `ca4887c` plus uncommitted hardening | 260 | 94% (2,027 statements) |
| `main` after PRs #1 to #4 | `c03d184` | 374 | 94% (2,725 statements) |
| `main` after PR #5 | `c34d02e` | 429 | 94% (2,887 statements) |
| After R1, R2, R5 | `c73215d` | 439 | 94% |
| PR #6 head | `f60c1d4` plus M3 documentation | 440 | 94% (2,936 statements) |
| Final build (R3 and R4 merged) | `2bea4a9` | 489 | 95% (2,984 statements) |
| FND-006 fix (PR #14) | `fdbdb31` | 493 | 95% (2,994 statements) |

The `fdbdb31` row is the current figure. Earlier rows are kept as the history of the build.

### 2.2 Core-logic coverage

| Module or file | Line coverage (`2bea4a9`; `adaptive_service` on `fdbdb31`) |
| :--- | :---: |
| `mastery_policy` (engine) | 97% |
| `recommendation_strategy` (engine) | 98% |
| `mastery_calculator` (engine) | 95% |
| `adaptive_service` | 96% (`fdbdb31`; 94% on `2bea4a9`) |
| `auth_service` | 95% |
| `analytics_service` | 100% |
| `progress_service` | 98% |
| `learning_path_service` | 100% |
| `course_service` | 91% |
| `quiz_service` | 92% |

The CI gate requires at least 60% line coverage across `app/`. The measured value on `fdbdb31` is 95% (2,994 statements, 493 backend tests passing, 0 failed). On `2bea4a9` it was 489 tests and 2,984 statements. Frontend `npm test` gives 16 passed.

**Honest note on one changed test.** The FND-006 fix (`fdbdb31`) changed one existing test, `test_get_recommendations_tc_18_3_scenario` in `backend/tests/integration/test_adaptive_api.py`. The old test relied on the defect: it showed stored course-level mastery to student 101. It now gives student 101 real responses (5 Easy answers per topic). The expected TC-18-3 scores and order are unchanged. The change is recorded in `docs/sqa/test_execution_report.md` (addendum).

### 2.3 Test categories

| Category | Location | Purpose |
| :--- | :--- | :--- |
| Unit | `backend/tests/unit/` | Engine calculations, policies, schemas, services, repositories, migrations, logging, security |
| Integration | `backend/tests/integration/` | HTTP endpoint behaviour, cross-module flows, frontend API contracts |
| Architecture (AST) | `backend/tests/architecture/test_layers.py` (12 tests) | Engine isolation (NFR-05) and router boundaries (no repository or model imports in `app/api/`) |
| Concurrency | `backend/tests/integration/test_concurrency.py` (5 tests) | Parallel enrolment, submission and statistics updates (section 4) |
| Failure injection | `backend/tests/integration/test_failure_injection.py` (6 test functions, 7 collected cases because one is parametrized) | Database and token failure scenarios (section 4) |
| Frontend node tests | `frontend/` (`npm test`) | 16 tests passing (4 auth client, 4 progress view, 5 analytics view, 3 health view; was 4 before DEF-M3-003) |

### 2.4 Red-green evidence

Each row lists a RED commit (a failing test) followed by a GREEN commit (the implementation or fix that passes it).

**Milestone 3 (Toqeer Ahmed)**

| Concern | RED commit | GREEN commit |
| :--- | :--- | :--- |
| Migration head must match ORM including M1 tables | `f80d373` (test) | `2b7cadc` (feat, migration) |
| Architecture: API routers must not import repositories | `5cfba2e` (test) | `767c780` (refactor, FND-29) |
| Complexity gate enforced in CI | `747587d` (ci, gate first) | `d4e0d0d` (refactor, R2) |
| Robustness: injected database and token failures | `32176c1` (test, xfail) | `c73215d` (fix, R5) |
| `/auth/me` must reject a token whose user no longer exists (FND-35) | `b0138ae` (test) | `f60c1d4` (fix) |

R3 (Mustajaab Ul Fida Qadri) and R4 (Hiba Zulfiqar) each start with a characterization-test commit that passed on the original code before the refactoring: `ddb52a5` for R3 and `4dfb561` for R4. The refactoring commits are `4d93a92` (R3) and `725a1a4` (R4).

**Milestone 2 (Mustajaab Ul Fida Qadri)**

| Concern | RED commit | GREEN commit |
| :--- | :--- | :--- |
| Quiz persistence models and repository | `f5cf7f6` (test) | `be9a4ab` (feat) |
| Schema validation and boundaries | `6567f65` (test) | `38908f5` (feat) |
| Quiz service and API router | `22a98be` (test) | `da5fe57` (feat) |
| Basis path scoring and duplicate-answer prevention | `7210b04` (test) | `1cb831c` (feat) |

**Honest note on history.** The commit history does not show a strict RED-then-GREEN sequence for every feature. Module 1 and Module 4 (Hiba Zulfiqar, commits `445e11d` and `a902c2f`) and the early Module 3 engine work landed as larger commits that combined tests and implementation. The pairs above are the cases where the failing test was committed separately.

---

## 3. Refactoring and code-smell remediation (15%)

The full before and after record is in `docs/sqa/refactoring/REFACTORING_LOG.md`. Detection used `ruff check --select C901` at McCabe threshold 10, `grep` on router imports, and `wc -l`.

### 3.1 Completed refactorings

| ID | Smell | Owner | Status | Before | After |
| :--- | :--- | :--- | :--- | :--- | :--- |
| R1 | Layer violation: routers imported `ProgressRepository` (FND-29) | Toqeer Ahmed | Done (`5cfba2e`, `767c780`) | 3 routers import repositories. `progress.py` 124 lines, `adaptive.py` 145 lines, `analytics.py` 95 lines | 0 routers import repositories. `progress.py` 87 lines, `adaptive.py` 124 lines, `analytics.py` 86 lines. Architecture tests 11 to 12, all passing |
| R2 | Long method: `get_current_user` | Toqeer Ahmed | Done (`747587d`, `d4e0d0d`) | McCabe 16 | McCabe 6. Helpers `_extract_bearer_token` (4), `_resolve_dev_token_user` (4), `_decode_jwt_user` (2), `_load_active_user` (2), `_ensure_role_matches` (2) |
| R5 | Missing error boundary for database and unexpected errors | Toqeer Ahmed | Done (`c73215d`) | Database lock during authentication returned `500 text/plain` | JSON error envelope. `setup_exception_handlers` reached McCabe 11 during the change and was reduced to 8 by extracting `_log_http_error` |
| R3 | Long method: `submit_quiz_attempt`, McCabe 17 | Mustajaab Ul Fida Qadri | Done (PR #9; commits `ddb52a5` test, `4d93a92` refactor, `69590ed` docs). 20 characterization tests in `tests/unit/test_quiz_submit_characterization.py`, passed on the original code. See `docs/sqa/refactoring/R3_submit_quiz_attempt.md` | 17 | 1. All helpers McCabe 6 or less |
| R4 | Long method: `get_learning_path`, McCabe 19 | Hiba Zulfiqar | Done (PR #8; commits `4dfb561` test, `725a1a4` refactor, `42bdf00` docs). 29 characterization tests in `tests/unit/test_learning_path_characterization.py`, passed on the original code. See `docs/sqa/refactoring/R4_get_learning_path.md` | 19 | 2. All helpers McCabe 6 or less |

**Note on R4 (pinned quirk).** The R4 characterization tests pin one existing behaviour. If the engine returned a locked topic's ID, that topic would be tagged as recommended. The engine never receives locked topics, so this does not happen today. The refactoring keeps the current behaviour and does not change it.

**Note on CAPA-M3-08.** R3 kept the raw exception text in the quiz error response on purpose, because R3 must not change behaviour. CAPA-M3-08 stays open.

### 3.2 Complexity gate

Commit `747587d` added a gate. `backend/pyproject.toml` enables ruff rule set `C90` with `max-complexity = 10`. The rule runs in CI through `ruff check .`. The temporary per-file ignores for `quiz_service.py` and `learning_path_service.py` were removed in `2bea4a9`, after R3 and R4 merged. The gate now covers all production code. No function is over McCabe 10. Test files are excluded from the gate.

---

## 4. Concurrency correctness and robustness (10%)

### 4.1 Thread-safety strategy

FastAPI runs synchronous endpoints in a worker thread pool, so the design must handle concurrent requests.

1. **Request-scoped sessions.** Each request receives its own SQLAlchemy session through `Depends(get_db)`. Sessions are not shared between threads.
2. **Idempotent upserts.** `ProgressRepository.enroll_student` and `set_course_owner` catch `IntegrityError`, roll back, and treat the duplicate as success. Commit `1725d8b` made enrolment and settings upserts idempotent under parallel load.
3. **Bounded lock wait.** The SQLite connection uses `timeout: 30.0` (`backend/app/db/session.py`).
4. **Single-transaction quiz submission.** Grading, attempt recording and statistics updates run in one transaction, with rollback on failure.

### 4.2 Concurrency suite

`backend/tests/integration/test_concurrency.py` contains five `ThreadPoolExecutor` tests:

1. `test_concurrent_enrollment_attempts_are_idempotent`
2. `test_multiple_independent_students_submitting_concurrently`
3. `test_concurrent_updates_to_uninitialized_question_stats`
4. `test_rapid_simultaneous_submissions_by_same_student`
5. `test_mixed_concurrent_workload_database_integrity`

### 4.3 Failure-injection scenarios

`backend/tests/integration/test_failure_injection.py` injects six kinds of failure:

1. Database lock during quiz attempt submission. The result is a clean error and a rollback.
2. Engine failure in the middle of a transaction. Flushed rows are rolled back.
3. Six concurrent submissions with one forced failure. Five records persist, with no loss and no duplicates.
4. Database lock during authentication. The response is a JSON error envelope.
5. Malformed or truncated JWT. The response is 401 with an envelope and no stack trace.
6. JWT with a forged signature. The response is 401 with an envelope.

### 4.4 Defects found and fixed

| Defect | Found by | Fix | Commits |
| :--- | :--- | :--- | :--- |
| Concurrent enrolment and settings upserts failed on check-then-insert (`IntegrityError`) | Concurrency audit | Idempotent catch-and-rollback | `1725d8b` |
| Database lock during authentication returned plain-text `500` | Failure injection (`test_database_lock_during_authentication_returns_json_envelope`), committed as `xfail` | JSON envelope handlers for database and unhandled errors (R5) | `32176c1`, `c73215d` |
| `/auth/me` synthesised a profile for a deleted user (FND-35) | Fagan finding FND-35, test first | Reject the request instead of synthesising a profile | `b0138ae`, `f60c1d4` |
| Recommendations ignored the student (FND-06, FR-18) | Demo rehearsal. The M3 audit had wrongly listed it as fixed | Test first (4 tests). `get_recommendations` uses the student's own mastery | `47452fe`, `fdbdb31` (PR #14) |
| Frontend read field names the progress and analytics APIs do not return (DEF-M3-003) | Browser demo rehearsal | Test first (12 frontend tests). Field mapping moved into `progressView.js`, `analyticsView.js` and `healthView.js` (the health badge checked `ok` while the API returns `healthy`) | `ef044df`, `b21fa39`, `99d1920`, `ae04c71`, `ccc01b7`, `111ce2a` |

---

## 5. CI and build pipeline (10%)

### 5.1 Workflow

The workflow is `.github/workflows/ci.yml`.

| Element | Setting |
| :--- | :--- |
| Triggers | `push` on all branches (`**`) and `pull_request` into `main` |
| Backend job | Python 3.10. Gate 1: `ruff check .` (including the C90 complexity rule). Gate 2: `pytest` with `--cov-fail-under=60`. Coverage XML uploaded as an artifact |
| Frontend job | Node 20 with `npm ci`. Gate 1: `npx oxlint src`. Gate 2: `npm test`. Gate 3: `npm run build` |

### 5.2 Run statistics

Statistics are for runs from 20 November to 7 December 2026, collected at the time of writing.

| Measure | Value |
| :--- | :---: |
| Total runs (20 Nov to 7 Dec, after PR #14) | 44 |
| Successful | 43 |
| Failed (fixed) | 1 (21 November, fixed in `fb4d3c5`) |
| Success rate | 43 of 44 (98%) |

A screenshot of the run history is in the appendix. Every run is listed at https://github.com/toqeer-ahmed/AdaptLearn/actions.

---

## 6. Architecture, SOLID and pattern integrity (10%)

### 6.1 Layered architecture

```mermaid
flowchart TD
    FE[React 19 frontend<br/>frontend/src] -->|REST and JSON, Bearer token| RT[API routers<br/>app/api/v1/endpoints]
    RT --> SV[Services<br/>app/services]
    SV --> RP[Repositories<br/>app/repositories]
    SV --> EN[Adaptive engine<br/>app/engine, pure Python]
    RP --> DB[(SQLite via SQLAlchemy 2.0<br/>Alembic migrations)]
```

The rules are as follows. Routers call services only. Services call repositories and the engine. Repositories are the only code that imports models or runs sessions. The engine imports no FastAPI, SQLAlchemy or Pydantic code (NFR-05, decision D1). The architecture tests in `backend/tests/architecture/test_layers.py` enforce the first and the last rule by AST inspection.

### 6.2 SOLID principles

| Principle | Example in the code | Justification |
| :--- | :--- | :--- |
| Single Responsibility | `MasteryCalculator` (`mastery_calculator.py`) computes scores. `MasteryPolicy` (`mastery_policy.py`) assigns levels. R1 moved authorisation out of routers so that each router only translates HTTP. | Each class changes for one reason |
| Open/Closed | `RecommendationStrategyCreator` and the registry in `get_strategy_creator` allow a new creator to be added by subclassing. `AdaptiveService` is not modified | Extension without editing the service. Only one concrete creator exists so far |
| Liskov Substitution | Concrete subclasses of `RecommendationStrategy` are interchangeable through `recommend()` | Contract is enforced by the abstract base. Only one concrete subclass exists so far, so the substitution is not yet tested across several variants |
| Interface Segregation | Routers call specific service methods such as `get_recommendations_for_viewer` and `authorize_progress_view` | Callers depend only on the methods they use |
| Dependency Inversion | Dependencies are supplied through FastAPI `Depends(...)` factories (for example `get_progress_repository`, shown in the R1 example). R1 removed the direct repository import from routers | Higher-level code receives injected collaborators rather than constructing the ORM session itself |

### 6.3 Design patterns

| Pattern | Classes and files | Rationale | Rejected alternative | Test evidence |
| :--- | :--- | :--- | :--- | :--- |
| Factory Method (creational) | `RecommendationStrategyCreator` (abstract), `RuleBasedStrategyCreator`, `get_strategy_creator` in `backend/app/engine/recommendation_strategy.py` | Separates the choice of strategy from its use in `AdaptiveService` | Hard-coded `if` or `elif` selection inside the service | `backend/tests/unit/test_recommendation_strategy.py` |
| Strategy (behavioural) | `RecommendationStrategy` (abstract), `RuleBasedRecommendationStrategy`. Context: `AdaptiveService` | Recommendation ordering is an interchangeable algorithm. The rules are weak before developing, proficient excluded, prerequisite first, and alphabetical tie-break | Monolithic branching in `get_recommendations()`, which raises complexity | Requirements TC-18-1 to TC-18-6 in `test_recommendation_strategy.py` |
| Repository (structural) | `AdaptiveRepository`, `ProgressRepository`, `QuizRepository`, `UserRepository`, `CourseRepository` in `backend/app/repositories/` | Isolates SQLAlchemy queries and commits from services and makes services testable | Direct queries in route handlers, which breaks the layer rule | `test_persistence.py`, `test_quiz_repository.py` |

### 6.4 Defensive programming

1. Pydantic v2 schemas in `backend/app/schemas/` reject invalid input at the boundary.
2. Domain errors in `backend/app/core/errors.py` are returned as a JSON envelope, with no stack trace.
3. `SensitiveDataRedactionFilter` in `backend/app/core/logging.py` masks passwords and bearer tokens in logs.
4. Quiz scoring is atomic (section 4.1).

### 6.5 Deviations from Milestone 1

| Deviation | Reason | Status |
| :--- | :--- | :--- |
| SQLite is used instead of PostgreSQL | Runs without Docker. The models are dialect-agnostic | PostgreSQL staging is not implemented |
| Services raise `PermissionError` and routers map it to HTTP 403 | Keeps services free of HTTP types. The status and message text are unchanged | Accepted as a documented deviation, recorded in the R1 entry of the refactoring log |

---

## 7. Final documentation (10%)

### 7.1 Documents

The documents below exist in the repository. The README and the architecture overview were refreshed in PR #7 and now state the final test count and coverage. The Milestone 2 statements listed in 7.2 are discrepancies in the Milestone 2 documents. Correcting those source documents is an open item (section 8.3).

| Document | Path | M3 status |
| :--- | :--- | :--- |
| Project README and setup guide | `README.md` | Refreshed in PR #7 (489 tests then). Final figures after the FND-006 fix: 493 backend tests, 95% coverage |
| Contribution guide | `CONTRIBUTING.md` | Present |
| AI rules | `AGENTS.md` | Present |
| Architecture overview | `docs/architecture_overview.md` | Refreshed in PR #7. R3 and R4 done |
| API reference | `docs/api.md` | Present |
| Decisions | `docs/decisions.md` | Present |
| Requirements | `docs/requirements.md` | Present |
| AI usage log | `docs/ai-usage-log.md` | Present |
| SQA plan, GQM, M3 audit | `docs/sqa/SQAP.md`, `docs/sqa/GQM.md`, `docs/sqa/M3_final_audit.md` | Present |
| Refactoring log | `docs/sqa/refactoring/REFACTORING_LOG.md` | Present. Final table covers R1 to R5 |
| Test execution report | `docs/sqa/test_execution_report.md` | Final report by Mustajaab Ul Fida Qadri |
| Risk register and traceability matrix | `docs/sqa/risk_register.md`, `docs/sqa/requirements_traceability_matrix.md` | Final versions from PR #11 (Hiba Zulfiqar): 21 risks, 47 RTM rows |

### 7.2 Discrepancies in the Milestone 2 documents

The following statements in the Milestone 2 report or in other documents were checked against the code. This report uses the code-verified version. The source documents still need correcting (section 8.3):

| Statement in M2 or other documents | Finding |
| :--- | :--- |
| `backend/app/engine/exceptions.py` is part of the engine | The file does not exist |
| `AssessmentView` runs in mock or preview mode | It calls `POST /api/v1/quizzes/{id}/attempts` live |
| 12 relational tables | 15 ORM tables |
| MyPy reports 0 issues | MyPy 2.4.1 reports 81 errors (legacy `Column()` typing). Deferred under CAPA-M3-07 |
| Three concrete strategies and three creators, plus `RecommendationStrategyFactory` | One concrete strategy and one concrete creator exist. The factory is implemented as functions (`get_strategy_creator`, `get_recommendation_strategy`) |
| Module 1 endpoints are pending merge to `main` | Merged in PR #1 to PR #5 |
| `README.md` states 246 tests and `architecture_overview.md` states 87 | Current count is 493 (`fdbdb31`) |
| M3 audit said FND-06 was handled (students get their own recommendations) | False. Found in the demo rehearsal | Fixed in `fdbdb31` (PR #14). CAPA-FND-006 closed |
| Quiz page described mastery in a way the rule does not support ("Bayesian-style") | Mastery is a difficulty-weighted rule | Wording corrected to "difficulty-weighted" in `b31ddb6` |

---

## 8. Live demo and individual Q&A (10%)

### 8.1 Demo script

The demo has not been performed. The steps below are the planned script.

1. Start the backend (`uvicorn app.main:app --reload --port 8000`) and the frontend (`npm run dev`). Both commands are in `README.md`.
2. Open the login screen. Use the persona switcher (`frontend/src/context/AuthContext.jsx`) to sign in as a student.
3. Show the student dashboard. Explain the mastery levels and the topic list.
4. Open the assessment view. Take a quiz. Submit answers through the live attempt endpoint.
5. Show the results. Explain how the answers update topic mastery.
6. Show the recommendations on the dashboard. Explain the rule that caused each one.
7. Switch to the instructor persona. Show the instructor analytics: mastery distribution, question statistics and student roster.
8. Show adaptive settings. Change the window size or a threshold and save.
9. Show the system health view.
10. Open Swagger UI at `/docs`. Show the course, topic, prerequisite and learning-path operations, which have no frontend screen. Note that the default course is hard-coded to ID 1 in the frontend.

### 8.2 Defence table

Each member explains the modules, decisions, tests and refactorings they own. Ownership follows the git author of each commit.

| Member | Module and files | Design decisions to defend | Tests to explain | Refactoring to explain |
| :--- | :--- | :--- | :--- | :--- |
| Toqeer Ahmed | M3 engine (`app/engine/`), M5 (`progress_service.py`, `analytics_service.py`), shared core (`app/core/`, `app/db/session.py`) | Pure engine (NFR-05), Factory Method and Strategy, request-scoped sessions, idempotent upserts, JSON error envelope | Architecture AST tests, concurrency suite, failure injection, unit tests for mastery and recommendations | R1, R2, R5. CI gate design |
| Mustajaab Ul Fida Qadri | M2 (`quiz_service.py`, `quiz_repository.py`, `quizzes.py`) | Atomic single-transaction scoring, soft-delete of questions, Pydantic validation of quiz input | Quiz unit and integration tests, basis path scoring tests, quiz persistence tests | R3 (done, PR #9). Explain the helper split, the 20 characterization tests and the 17 to 1 result |
| Hiba Zulfiqar | M1 (`course_service.py`, `courses.py`), M4 (`learning_path_service.py`, `learning_paths.py`) | Prerequisite graph, course ownership, learning path generation | Course service and schema tests, learning path tests, course API tests | R4 (done, PR #8). Explain the 29 characterization tests, the 19 to 2 result and the pinned quirk |

The frontend views are authored in commit `7d6a7c4` by `toqeer-ahmed`. Any member asked about the frontend should be able to explain the API client and the views.

### 8.3 Open items

1. The Strategy and Factory Method patterns have one concrete variant each in code. The variants described in the Milestone 2 documents are not implemented. Either the variants should be added and tested, or the documents should be corrected.
2. The frontend has no screens for course, enrolment, topic or learning-path management.
3. MyPy reports 81 errors (CAPA-M3-07, deferred).
4. No load or usability tests exist for NFR-01, NFR-02, NFR-12 and NFR-13.
5. The Fagan inspection recorded 40 findings: 10 fixed, 3 partially fixed, 1 accepted, 1 awaiting clarification and 25 open. None is severity S1. The inspection was desk-based; no formal Fagan meeting was held.
6. Eight S2 defects are open in the defect log: DEF-FE-001, DEF-FND-007 to DEF-FND-012, and DEF-M3-002. Closed in the last update: DEF-FND-006 (found in the demo rehearsal) and DEF-M3-003 (frontend and API field names, found in the browser demo rehearsal).

---

## Appendix A — CI run evidence (screenshots attached in PDF)

GitHub Actions run history, taken 7 Dec 2026 after PR #14 was merged. It shows the 11 most recent of the 44 runs, all green. The one failed run (21 Nov, fixed in `fb4d3c5`) is older and not in view. Full list: https://github.com/toqeer-ahmed/AdaptLearn/actions

![GitHub Actions run history](images/ci_runs.png)

---

## AI usage statement

Generative AI tools were used during the project for code, tests and documentation. In M3 this includes the integration, the R1 to R5 refactorings with their tests, and these reports, produced with Anthropic Claude (log entries 33 to 36; entries 34 and 35 cover the work committed under Mustajaab's and Hiba's names, and entry 36 covers the demo-rehearsal fixes in PR #14). Every entry, including the tool, the model version, the prompt summary and the verification performed, is recorded in `docs/ai-usage-log.md`. Each team member must be able to explain the design decisions, tests and code credited to them, and the figures in this report come from the measurements recorded for this milestone and from the repository state at the time of writing.
