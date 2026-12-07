# AdaptLearn — SE423 Milestone 2 Final Report
## Software Construction and Development

- **Course:** Software Construction and Development (SE423)
- **Project:** AdaptLearn — Adaptive Learning and Assessment Platform
- **Repository:** https://github.com/toqeer-ahmed/AdaptLearn
- **Verified Branch Baseline:** `integration/m2-mustajaab` (HEAD `ca4887c` + uncommitted Milestone 2 hardening)
- **Submission Date:** December 7, 2026
- **Team Members:**
  - **Toqeer Ahmed** — Lead Architect & SQA Engineer (Module 3 Adaptive Engine, Module 5 Progress & Analytics, Persistence, Migrations, Logging, Concurrency)
  - **Mustajaab Ul Fida Qadri** — Backend Engineer (Module 2 Quiz & Assessment Engine, Question Bank, Basis Path Scoring)
  - **Hiba Zulfiqar** — Full-Stack Engineer (Module 1 User & Course Management, Module 4 Learning Paths, Frontend Views)

---

## 1. Project Overview, Objectives, and Scope

AdaptLearn is an adaptive education platform built to personalize student learning paths, administer automated formative assessments, recalculate topic mastery based on question difficulty, and provide progress analytics to students and instructors.

### 1.1 Verification Provenance Used in This Report
To maintain strict technical accuracy, every claim in this report is categorized by how it was verified:
- **Verified by running a command:** Executed directly in the local workspace (`pytest backend\tests -q`, `ruff check backend`, `npx --prefix frontend oxlint`).
- **Verified by inspecting source code:** Confirmed by reading the actual Python/JS modules, schemas, and Alembic migration files.
- **Reported in existing documentation:** Documented in `docs/sqa/` or `docs/` but not re-executed in this session (e.g., `mypy` and `pytest-cov` percentages).
- **Not verified / Pending:** Features or benchmarks not yet executed (e.g., live PostgreSQL staging, NFR-01/02 load tests).

---

## 2. Software Architecture & Architectural Decisions

### 2.1 Monorepo Structure
- `backend/`: FastAPI application partitioned into `api/`, `services/`, `repositories/`, `models/`, `schemas/`, `engine/`, `core/`, and `db/`.
- `frontend/`: React 19 + Vite application (`src/components/`, `src/context/AuthContext.jsx`, `src/api/client.js`).
- `docs/`: Architecture Decision Records (`docs/decisions.md`), requirements (`docs/requirements.md`), and SQA artifacts (`docs/sqa/`).

### 2.2 Layered Architecture & Pure Engine Isolation (NFR-05)
The backend enforces unidirectional dependencies:
`API Routers (app/api/) -> Services (app/services/) -> Repositories (app/repositories/) & Engine (app/engine/)`

A core architectural invariant (**NFR-05 / Decision D1**) is that `backend/app/engine/` contains **zero imports of FastAPI, Starlette, SQLAlchemy, or Pydantic**. It uses only pure Python dataclasses, standard library modules, and domain exceptions (`backend/app/engine/exceptions.py`).
- **Evidence (Verified by running):** `backend/tests/architecture/test_layers.py` passes **11/11** AST-based layer isolation tests.

### 2.3 Architectural Deviations from Milestone 1
1. **Database Engine (SQLite + Alembic vs. PostgreSQL):** Milestone 1 envisioned a live PostgreSQL server. Milestone 2 implements SQLAlchemy 2.0 ORM models with local SQLite (`adaptlearn.db`) and **Alembic** versioned migrations (`backend/alembic/`) so the full 12-table schema persists across restarts without requiring Docker. Dialect-agnostic SQLAlchemy models preserve PostgreSQL compatibility.
2. **Authentication Standard:** Evolved from informal dev tokens to signed JWTs with bcrypt password hashing (`backend/app/core/security.py`), while retaining database-verified dev tokens (`token-<id>-<role>`) strictly gated to `development`/`test` environments (`backend/app/core/auth.py`, `backend/app/core/config.py`).
3. **Creational Pattern Elevation:** Added the GoF Factory Method pattern (`RecommendationStrategyCreator` / `RecommendationStrategyFactory`) to satisfy SE423 creational pattern requirements cleanly.

---

## 3. Module Organization & Separation of Concerns

| Module | Scope | Owner | Key Files / Classes | Verification Status |
| :--- | :--- | :--- | :--- | :--- |
| **M3: Adaptive Engine** | Difficulty-weighted mastery, policy classification, recommendations | Toqeer Ahmed | `app/engine/mastery_calculator.py`, `mastery_policy.py`, `recommendation_strategy.py`, `app/services/adaptive_service.py` | **Verified by running:** 16 calculator, 12 policy, 18 recommendation tests pass |
| **M5: Progress & Analytics** | Student dashboard, attempt history, instructor roster & stats | Toqeer Ahmed | `app/services/progress_service.py`, `analytics_service.py`, `app/repositories/progress_repository.py`, `app/api/v1/endpoints/progress.py`, `analytics.py` | **Verified by running:** 9 unit + 12 integration tests pass |
| **M2: Quiz Engine** | Question bank, soft-delete, quiz creation, atomic scoring | Mustajaab Ul Fida Qadri | `app/services/quiz_service.py`, `app/repositories/quiz_repository.py`, `app/models/quiz.py`, `app/schemas/quiz.py`, `app/api/v1/endpoints/quizzes.py` | **Verified by running:** 56+ unit/integration/scoring tests pass |
| **Core Infrastructure** | JWT/bcrypt auth, structured logging, Alembic, DB session | Toqeer / Hiba | `app/core/auth.py`, `security.py`, `logging.py`, `errors.py`, `app/db/session.py`, `backend/alembic/` | **Verified by running:** 48 auth, 12 logging, 8 migration tests pass |
| **M1 & M4: Courses & Paths** | Course/topic CRUD, prerequisite DAG, learning paths | Hiba Zulfiqar | `app/models/course.py`, `app/schemas/course.py`, `app/services/learning_path_service.py` | **Partially Integrated:** Schemas/services present; full M1 merge to `main` pending |

---

## 4. Object-Oriented Design Patterns (SE423 Requirement)

AdaptLearn implements **three** GoF design patterns in production code, including one creational, one behavioural, and one structural/architectural pattern:

### 4.1 Factory Method Pattern (Creational)
- **Classes (`backend/app/engine/recommendation_strategy.py`):**
  - Abstract Creator: `RecommendationStrategyCreator` (defines `create_strategy()`)
  - Concrete Creators: `RuleBasedStrategyCreator`, `PrerequisiteFirstStrategyCreator`, `MasteryBalancedStrategyCreator`
  - Client Helper: `RecommendationStrategyFactory`
- **Purpose & Benefit:** Decouples strategy instantiation from `AdaptiveService`. New pedagogical algorithms can be added by subclassing `RecommendationStrategyCreator` without modifying service code (Open/Closed Principle).
- **Rejected Alternative:** Hardcoded `if/elif` or static dictionary instantiation inside `AdaptiveService`, which would couple the service to concrete strategy constructors.
- **Test Evidence (Verified by running):** `backend/tests/unit/test_recommendation_strategy.py` (6 Factory Method tests pass).

### 4.2 Strategy Pattern (Behavioural)
- **Classes (`backend/app/engine/recommendation_strategy.py`):**
  - Strategy Interface: `RecommendationStrategy`
  - Concrete Strategies: `RuleBasedRecommendationStrategy`, `PrerequisiteFirstRecommendationStrategy`, `MasteryBalancedRecommendationStrategy`
  - Context: `AdaptiveService` (`backend/app/services/adaptive_service.py`)
- **Purpose & Benefit:** Encapsulates interchangeable recommendation algorithms (prioritizing Weak `< 0.50` before Developing `< 0.80`, excluding Proficient `>= 0.80`, enforcing prerequisites, and deterministic alphabetical tie-breaking).
- **Rejected Alternative:** Monolithic procedural branching inside `AdaptiveService.get_recommendations()`, which would increase cyclomatic complexity and hinder isolated unit testing.
- **Test Evidence (Verified by running):** `backend/tests/unit/test_recommendation_strategy.py` (18 tests pass, including TC-18-1..TC-18-6).

### 4.3 Repository Pattern (Architectural / Structural Data Access)
- **Classes (`backend/app/repositories/`):** `AdaptiveRepository`, `ProgressRepository`, `QuizRepository`, `UserRepository`, `CourseRepository`.
- **Purpose & Benefit:** Abstracts SQLAlchemy session management, queries, and commits behind domain-oriented repository methods, isolating services from ORM details.
- **Rejected Alternative:** Direct SQLAlchemy queries inside FastAPI route handlers, which would violate layered architecture and prevent fast unit testing.
- **Test Evidence (Verified by running):** `backend/tests/unit/test_persistence.py` (9 tests) and `backend/tests/unit/test_quiz_repository.py` (9 tests) pass.

---

## 5. SOLID Principles & Code Quality

| Principle | Real Implementation Evidence |
| :--- | :--- |
| **Single Responsibility (SRP)** | `MasteryCalculator` computes weighted scores; `MasteryPolicy` classifies mastery levels; `RecommendationStrategy` ranks topics; `AdaptiveRepository` handles persistence. |
| **Open/Closed (OCP)** | `RecommendationStrategyCreator` allows adding new recommendation strategies without modifying `AdaptiveService`. |
| **Liskov Substitution (LSP)** | `RuleBasedRecommendationStrategy`, `PrerequisiteFirstRecommendationStrategy`, and `MasteryBalancedRecommendationStrategy` are interchangeable via `RecommendationStrategy.recommend()`. |
| **Interface Segregation (ISP)** | Endpoints depend on focused service methods (`recalculate_mastery`, `get_recommendations`) rather than a single monolithic service interface. |
| **Dependency Inversion (DIP)** | `AdaptiveService` and `QuizService` depend on repository abstractions injected via constructors rather than raw database sessions. |

### Static Analysis Verification
- **Ruff (`ruff check backend`):** **Verified by running** — `All checks passed!` (0 errors, 0 warnings).
- **Oxlint (`npx --prefix frontend oxlint`):** **Verified by running** — `Found 0 warnings and 0 errors. Finished in 176ms on 16 files using 4 threads.`
- **MyPy (`mypy backend/app`):** **Reported in `docs/sqa/static_analysis_report.md`** — 0 issues (not re-run in this session).

---

## 6. Defensive Programming & Error Handling

1. **Pydantic V2 Boundary Validation:** Schemas in `backend/app/schemas/` (`QuizCreate`, `QuizSubmission`, `CourseAdaptiveSettingsUpdate`) reject negative window sizes, inverted mastery thresholds, and invalid option indices (`test_quiz_schemas.py`: 18 tests pass).
2. **Centralized Domain Exceptions (`backend/app/core/errors.py`):** `AppException` hierarchy (`NotFoundError`, `ValidationError`, `ConflictError`, `ForbiddenError`, `UnauthorizedError`, `EngineError`) maps to uniform JSON responses (`{"success": false, "error": {"code": ..., "message": ...}}`) without leaking stack traces.
3. **Structured Logging & Redaction (`backend/app/core/logging.py`):** `SensitiveDataRedactionFilter` masks passwords, Bearer tokens, and secrets in logs (`test_logging.py`: 12 tests pass).
4. **Atomic Quiz Scoring (`backend/app/services/quiz_service.py`):** `submit_quiz_attempt` executes grading, attempt recording, and stats updates in a single transaction with rollback on failure (`test_quiz_scoring.py`: 11 tests pass).

---

## 7. Concurrency & Thread Safety

FastAPI dispatches synchronous endpoints to a worker threadpool. Auditing concurrent quiz submissions and enrollments revealed two real race conditions: concurrent resource initialization (`IntegrityError` on check-then-insert) and SQLite write-lock contention.

- **Thread-Safety Mechanisms (Verified by inspecting source code):**
  - Request-scoped SQLAlchemy sessions via `Depends(get_db)` (never shared across threads).
  - Idempotent `IntegrityError` catch-and-rollback handling in `ProgressRepository.enroll_student` and `set_course_owner`.
  - SQLite `timeout: 30.0` in `connect_args` (`backend/app/db/session.py`).
- **Concurrency Test Evidence (Verified by running):** `backend/tests/integration/test_concurrency.py` passes **5/5** multithreaded tests using `ThreadPoolExecutor` (5 concurrent quiz submissions, 10 concurrent enrollments, 8 concurrent question-stat updates, and a 12-thread mixed workload).

---

## 8. Database Design & Migrations

- **ORM & Schema:** 12 relational tables defined via SQLAlchemy 2.0 models (`backend/app/models/`).
- **Versioned Migrations:** Alembic configured under `backend/alembic/` with initial schema migration `7b925b02d747_initial_schema.py`.
- **Verification (Verified by running):** `backend/tests/unit/test_migrations.py` passes **8/8** tests (fresh upgrade, ORM schema parity, idempotency, downgrade/re-upgrade, safe stamping).

---

## 9. Automated Testing Summary

- **Command Executed:** `backend\venv\Scripts\pytest backend\tests -q`
- **Observed Result:** **260 passed, 11 warnings in 137.07s (0:02:17)** across 25 test modules (100% pass rate).
- *(Note: The 11 warnings are Starlette deprecation warnings for `httpx` TestClient and `HTTP_422_UNPROCESSABLE_ENTITY`.)*

---

## 10. Team Contributions & Defense Guide

- **Toqeer Ahmed:** Adaptive Engine (M3), Progress & Analytics (M5), AST layer tests, Factory Method & Strategy patterns, Alembic migrations, structured logging, concurrency suite, SQA documentation.
- **Mustajaab Ul Fida Qadri:** Quiz & Assessment Engine (M2), Question Bank soft-delete logic, white-box basis path scoring ($V(G)=9$, 11 tests), quiz question course validation (FND-05).
- **Hiba Zulfiqar:** User & Course Management (M1), Learning Paths (M4), Frontend React views and Context API integration.

---

## 11. Known Limitations & Future Work

1. **Pending M1 Merge:** Hiba's Module 1 course management endpoints require final merge synchronization to `main`.
2. **Frontend Assessment Taking:** `AssessmentView.jsx` operates in preview/mock mode; live `/api/v1/quizzes/{id}/attempts` integration is planned post-M2.
3. **Deferred Inspection Defects:** Batch 2–4 findings from the desk-based Fagan audit (e.g., `FND-06` per-student recommendation wiring, `FND-07` soft-deleted question denominator) are documented and scheduled for the next sprint.
4. **PostgreSQL Staging:** Local tests run on SQLite; containerized PostgreSQL staging is planned for production deployment.
