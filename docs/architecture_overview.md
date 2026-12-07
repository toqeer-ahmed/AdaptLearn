# AdaptLearn Architecture Overview

> **Status**: Milestone 3 final build<br>
> **Last Updated**: 7 December 2026<br>
> **Baseline**: `main` after PRs #5 to #11 (final build; code measured at `2bea4a9`)

---

## 1. Context

AdaptLearn is an adaptive education platform built for SE431 (Software Quality Assurance) and SE423 (Software Design & Architecture). It personalises learning paths, runs automated quizzes, adjusts recommendations from demonstrated topic mastery, and reports progress to students and instructors.

---

## 2. Layered Architecture

The frontend (`frontend/`, React 19 and Vite) and the backend (`backend/`, FastAPI) are separate applications that communicate over REST JSON under `/api/v1`.

```mermaid
flowchart TD
    FE["React SPA (frontend/src)"] -->|"REST JSON, Bearer token"| MAIN["FastAPI app (app/main.py)"]
    MAIN --> RT["API routers (app/api/v1/endpoints/)"]
    RT --> SVC["Services (app/services/)"]
    SVC --> ENG["Pure engine (app/engine/)"]
    SVC --> REPO["Repositories (app/repositories/)"]
    REPO --> MOD["ORM models (app/models/)"]
    MOD --> DB[("SQLite (adaptlearn.db)")]
    CORE["Core: auth, config, errors, logging, security (app/core/)"] -.->|"auth dependencies"| RT
    CORE -.->|"user lookup"| REPO
    SVC -.->|"known deviation: direct model imports (section 3)"| MOD
```

| Layer | Package | May call | Responsibility |
| :--- | :--- | :--- | :--- |
| Presentation | `app/api/v1/endpoints/` | Services only | HTTP routing, parameter parsing, status codes, auth dependencies |
| Business logic | `app/services/` | Repositories, engine | Authorisation checks, workflow orchestration, response assembly |
| Domain core | `app/engine/` | Standard library only | Mastery calculation, policy, recommendation strategies (NFR-05) |
| Data access | `app/repositories/` | ORM models, SQLAlchemy | Persistence behind typed methods, returns dataclass records |
| Persistence | `app/models/`, `app/db/` | SQLAlchemy | Table definitions, engine and session factory |
| Cross-cutting | `app/core/`, `app/schemas/` | — | JWT auth, settings, error envelope, logging, Pydantic DTOs |

---

## 3. Rule Enforcement

The architecture rules are AGENTS.md Rule 2. They are enforced by `backend/tests/architecture/test_layers.py`, which parses source with Python's `ast` module, so comments and docstrings are ignored.

- **Engine isolation (NFR-05).** Every `app/engine/*.py` file is scanned for imports of `fastapi`, `starlette`, `uvicorn`, `sqlalchemy`, `alembic`, `pydantic`, `pydantic_settings`, `httpx`, `requests`, `aiohttp`, `urllib.request`, `http.client`, `app.api`, `app.services`, `app.repositories` or `app.domain`. Relative imports that escape the package are also rejected.
- **Router boundary (FND-29).** No file under `app/api/` may import `app.repositories` or `app.models`.

**Not enforced by tests (known deviation):** Services are allowed to call repositories and the engine only, but two services import ORM models or the session factory directly:

- `app/services/course_service.py` imports `CourseModel` and `TopicModel` from `app/models/course.py`.
- `app/services/quiz_service.py` imports `SessionLocal` from `app/db/session.py` and several models from `app/models/`.

`app/core/auth.py` also imports `get_user_repository`. This is a deliberate dependency for authentication, not a router import.

---

## 4. Module-to-Package Map

| Module (owner) | Routers | Services | Repositories | Models | Schemas / engine |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **M1** User & Course Management (Hiba) | `endpoints/auth.py`, `endpoints/courses.py` | `auth_service.py`, `course_service.py` | `user_repository.py`, `course_repository.py` | `user.py`, `course.py` | `schemas/auth.py`, `schemas/course.py`; `core/auth.py`, `core/security.py` |
| **M2** Quiz & Assessment (Mustajaab) | `endpoints/quizzes.py` | `quiz_service.py` | `quiz_repository.py` | `quiz.py` | `schemas/quiz.py` |
| **M3** Adaptive Engine (Toqeer) | `endpoints/adaptive.py` | `adaptive_service.py` | `adaptive_repository.py` | `adaptive.py` | `schemas/adaptive.py`; `engine/mastery_calculator.py`, `engine/mastery_policy.py`, `engine/recommendation_strategy.py` |
| **M4** Personalized Learning Paths (Hiba) | `endpoints/learning_paths.py` | `learning_path_service.py` | uses `course_repository.py`, `adaptive_repository.py` | — | `schemas/learning_path.py`; `engine/recommendation_strategy.py` |
| **M5** Progress & Analytics (Toqeer) | `endpoints/progress.py`, `endpoints/analytics.py` | `progress_service.py`, `analytics_service.py` | `progress_repository.py` | `progress.py` | `schemas/progress.py`, `schemas/analytics.py` |

`endpoints/health.py` serves `/api/v1/health`. `app/main.py` serves `/` and `/health`.

---

## 5. Design Patterns

**Factory Method (creational)** in `app/engine/recommendation_strategy.py`.
- `RecommendationStrategyCreator` is the abstract creator. It declares `create_strategy()` and provides `recommend()`, which delegates to the product.
- `RuleBasedStrategyCreator` is the only concrete creator.
- The registry `STRATEGY_CREATORS` maps names to creators. `get_strategy_creator(name)` and `get_recommendation_strategy(name)` resolve them, and unknown names raise `ValueError`.
- Rationale: services select a strategy by name and do not depend on concrete classes. A new strategy is added by registering it in the dictionary.
- Used by `AdaptiveService.get_recommendations` and `LearningPathService`.

**Strategy (behavioural)** in `app/engine/recommendation_strategy.py`.
- `RecommendationStrategy` is the abstract strategy with `recommend()`. Its only concrete implementation is `RuleBasedRecommendationStrategy`, which ranks topics by unmet prerequisites and mastery level and attaches a rationale to each recommendation.
- `ProgressService` instantiates `RuleBasedRecommendationStrategy` directly and does not use the factory. This is a current inconsistency.
- The Milestone 2 reports mention `PrerequisiteFirst` and `MasteryBalanced` strategies. They are not in the code and are not part of the final build.

**Repository (structural)** in `app/repositories/`.
- `AdaptiveRepository`, `ProgressRepository`, `QuizRepository`, `CourseRepository` and `UserRepository` are SQLAlchemy-backed. Each has a `get_*_repository()` accessor.
- Most repositories return typed dataclass records, such as `AttemptRecord`, `QuestionStatsRecord`, `QuizRecord` and `UserRecord`. `CourseRepository` is an exception: it returns `CourseModel` ORM rows, which `course_service.py` uses directly.
- Rationale: services depend on repository methods rather than SQL, so they can be tested with substitute repositories. `QuizService` accepts repository arguments in its constructor for this purpose.

**Dependency injection.** Routers receive services through FastAPI `Depends(get_*_service)` providers. Authentication and role checks are also dependencies: `get_current_user` and `require_role`.

---

## 6. Error-Handling Design

- **Envelope.** `app/core/errors.py` (`setup_exception_handlers`, registered in `app/main.py`) returns `{"success": false, "error": {"code": <int>, "message": ..., "details": [...]}}`. `details` appears only for validation errors.
- **Handlers.**
  - `StarletteHTTPException` returns its status code and `detail`.
  - `RequestValidationError` returns 422 with normalised error details.
  - `SQLAlchemyError` returns a generic 500 message and logs the exception class server-side (R5).
  - Any other `Exception` returns the same generic 500 and logs the traceback server-side (NFR-14).
- **Authorisation errors.** `AdaptiveService`, `AnalyticsService` and `ProgressService` raise `PermissionError`. The routers in `adaptive.py`, `analytics.py` and `progress.py` catch it and return 403.
- **Services that raise HTTP errors.** `AuthService`, `CourseService`, `QuizService` and `LearningPathService` raise `fastapi.HTTPException` directly, so they are coupled to HTTP. Moving these to domain exceptions is not decided and is listed as an open item.
- **Authentication.** `app/core/auth.py` returns 401 with `WWW-Authenticate: Bearer` for missing, malformed, expired or forged tokens and for unknown users, and for a token role claim that does not match the account (`_ensure_role_matches`). `require_role` returns 403 when the authenticated role is not allowed.
- **Engine errors.** `InvalidMasteryLevel` and `InvalidPolicyConfiguration` are `ValueError` subclasses defined in `app/engine/mastery_policy.py`. There is no `app/engine/exceptions.py`.

---

## 7. Concurrency and Thread-Safety Strategy

- **SQLite connection.** `app/db/session.py` sets `check_same_thread=False` and `timeout=30.0`, so concurrent writers wait for the lock instead of failing at once. `autocommit=False` and `autoflush=False` are set on the session factory.
- **Sessions.** Repositories open a short-lived session for each call with `with self.session_factory() as session`. `get_db()` exists in `app/db/session.py` but no route uses it.
- **Single-transaction quiz submission.** `QuizService` writes the attempt, answers, question statistics and adaptive responses in one transaction. It commits once at the end and rolls back on any exception. The resulting 500 includes the exception text in `detail`. This conflicts with the generic-message rule in NFR-14 and is an open item.
- **Idempotent upserts.** Adaptive settings (`adaptive_repository.py`) and enrolment (`progress_repository.py`) catch `IntegrityError` after a race, roll back, and re-read or accept the existing row. Course prerequisite creation (`course_service.py`) maps `IntegrityError` to 409 instead.
- **Tests.** `tests/integration/test_concurrency.py` runs parallel workloads on a `ThreadPoolExecutor`. `tests/integration/test_failure_injection.py` covers a database lock during submission, a failure mid-transaction, concurrent submissions with one forced failure, and a database lock during authentication.
- **Limits.** The code holds no module-level locks. Correctness depends on database constraints, transactions and SQLite's single-writer model. Load testing (NFR-01, NFR-02) has not been done.

---

## 8. Persistence

**ORM models** (`app/models/`, base in `app/db/base.py`) define 15 tables:

| File | Tables |
| :--- | :--- |
| `user.py` | `users` |
| `course.py` | `courses`, `topics`, `topic_prerequisites`, `course_enrollments` |
| `adaptive.py` | `course_adaptive_settings`, `course_topics`, `student_topic_responses` |
| `progress.py` | `course_owners`, `quiz_attempts`, `course_question_stats` |
| `quiz.py` | `questions`, `quizzes`, `quiz_questions`, `attempt_answers` |

**Alembic** (`backend/alembic/`) has two revisions in a linear chain:

1. `7b925b02d747`, initial schema. It creates 12 tables: `users`, `course_adaptive_settings`, `course_enrollments`, `course_owners`, `course_question_stats`, `course_topics`, `questions`, `quiz_attempts`, `quizzes`, `quiz_questions`, `student_topic_responses` and `attempt_answers`.
2. `64efac80ab14`, M1 course tables. It creates `courses`, `topics` and `topic_prerequisites`, and adds the foreign keys on `course_enrollments`. This is the current head.

`backend/tests/unit/test_migrations.py` checks that a fresh database migrates to head and matches the ORM metadata. `app/main.py` also calls `init_db()` (`create_all`) on import.

**Configuration.** `DATABASE_URL` defaults to `sqlite:///./adaptlearn.db`, relative to the working directory.

**Development seeding.** `UserRepository` seeds the default personas when `ENVIRONMENT` is `development`, `test` or `testing`. The lifespan hook in `app/main.py` sets instructor 1 as owner of course 1 and enrols student 101.

---

## 9. M3 Changes on the Final Build

- **R1, layer violation (FND-29).** `progress.py`, `adaptive.py` and `analytics.py` no longer import repositories. Course access checks moved into services (`767c780`). Router imports of repositories went from 3 to 0.
- **R2, long method.** `get_current_user` in `app/core/auth.py` was split into token parsing and user resolution (`d4e0d0d`). Its McCabe complexity went from 16 to 6.
- **R5, missing error boundary.** `app/core/errors.py` gained the `SQLAlchemyError` and catch-all handlers that return the JSON envelope (`c73215d`). The defect was found by failure-injection testing.
- **Complexity gate.** `backend/pyproject.toml` sets Ruff `C90` with `max-complexity = 10` (`747587d`). The temporary per-file ignores for `quiz_service.py` and `learning_path_service.py` were removed in `2bea4a9`, after R3 (`submit_quiz_attempt`, 17 to 1) and R4 (`get_learning_path`, 19 to 2) were merged. No function is over McCabe 10.
- **CI.** `.github/workflows/ci.yml` runs on all branches and on pull requests into `main`. It runs `ruff check .`, `pytest` with a 60% coverage gate, and the frontend `oxlint`, `npm test` and `npm run build` steps (`68e85a4`).
- **Authentication fix.** `/auth/me` rejects a token whose user no longer exists instead of synthesising a profile (FND-35, `f60c1d4`).
- **Measured result.** 493 backend tests passing and 95% line coverage (2,994 statements) on `fdbdb31`, after the FND-006 fix (7 December 2026). The M3 build before that fix had 489 tests (`2bea4a9`).
- **Open items.** MyPy reports 81 deferred errors (CAPA-M3-07). Services that raise `HTTPException` or import ORM models (section 3 and section 6) remain.
