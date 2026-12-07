# AdaptLearn — SE423 Milestone 2 Report
## Software Construction and Development

> **Course**: Software Construction and Development (SE423)<br>
> **Project**: AdaptLearn — Adaptive Learning and Assessment Platform<br>
> **Repository**: [https://github.com/toqeer-ahmed/AdaptLearn](https://github.com/toqeer-ahmed/AdaptLearn)<br>
> **Verified Branch Baseline**: `integration/m2-mustajaab`<br>
> **Submission Date**: November 22, 2026<br>
> **Development Team**:
> - **Toqeer Ahmed** (Lead Architect & SQA Engineer — Module 3 Adaptive Engine, Module 5 Progress Analytics, Persistence & Concurrency)
> - **Mustajaab Ul Fida Qadri** (Backend Engineer — Module 2 Quiz Engine & Assessment Workflows)
> - **Hiba Zulfiqar** (Full-Stack Engineer — Module 1 User & Course Management, Module 4 Learning Paths)

---

## 1. Executive Summary & Implemented Architecture

AdaptLearn is an adaptive education platform engineered to personalize student learning paths, administer automated formative assessments, dynamically compute topic mastery based on cognitive difficulty, and provide actionable analytics to instructors and students.

### 1.1 Repository Structure (Decoupled Monorepo)

The repository follows an enterprise monorepo layout partitioned into two independent subsystems:
- `backend/`: High-performance FastAPI application structured into layered architectural packages (`api/`, `services/`, `repositories/`, `models/`, `engine/`, `core/`, `db/`).
- `frontend/`: Responsive React 19 application built with Vite, utilizing the Context API for state and session management (`src/context/AuthContext.jsx`), clean view components (`src/components/`), and an isolated API client (`src/api/client.js`).
- `docs/`: Comprehensive engineering records, architectural decision records (`decisions.md`), and IEEE-compliant SQA suites (`docs/sqa/`).

### 1.2 Layered Architecture & Boundary Enforcement

The backend strictly enforces unidirectional, layered dependencies:

```
[ HTTP Request ]
       │
       ▼
┌─────────────────────────────────────────────────────────────┐
│ Web API Routers (backend/app/api/v1/endpoints/)              │
│ - Request deserialization, Pydantic validation, Auth/RBAC   │
└──────────────────────────────┬──────────────────────────────┘
                               │ Calls Services Only
                               ▼
┌─────────────────────────────────────────────────────────────┐
│ Domain Services (backend/app/services/)                      │
│ - Business orchestration, multi-step transaction workflows  │
└──────────────┬───────────────────────────────┬──────────────┘
               │ Calls Engine                  │ Calls Repositories
               ▼                               ▼
┌──────────────────────────────┐┌──────────────────────────────┐
│ Adaptive Engine (app/engine/)││ Repositories (app/repositories)
│ - Pure algorithms & policies ││ - Data access, SQL execution │
│ - ZERO framework imports     ││ - Session lifecycle & ACID   │
└──────────────────────────────┘└──────────────┬───────────────┘
                                               │
                                               ▼
                               ┌──────────────────────────────┐
                               │ Relational Database (SQLite)  │
                               │ - SQLAlchemy 2.0 ORM Models  │
                               │ - Alembic Versioned DDL      │
                               └──────────────────────────────┘
```

#### Pure Engine Boundary Isolation (NFR-05)
A core architectural requirement of AdaptLearn is that the adaptive decision engine (`backend/app/engine/`) remains completely decoupled from external frameworks. The engine contains **zero imports of FastAPI, Starlette, SQLAlchemy, or Pydantic**. It consists solely of standard library Python dataclasses, pure mathematical functions, and custom domain exceptions (`app/engine/exceptions.py`). 

This architectural invariant is verified on every build by an automated Abstract Syntax Tree (AST) architecture scanner in `backend/tests/architecture/test_layers.py` (11 tests passed).

---

## 2. Implemented Modules & Domain Logic

| Module | Name & Scope | Lead Owner | Implemented Classes / Files | Verification Evidence |
| :--- | :--- | :---: | :--- | :--- |
| **Module 3** | **Adaptive Learning Engine** | Toqeer Ahmed | `app/engine/mastery_calculator.py`<br>`app/engine/mastery_policy.py`<br>`app/engine/recommendation_strategy.py`<br>`app/services/adaptive_service.py` | 16 calculator tests, 12 policy tests, 18 recommendation tests passing. |
| **Module 5** | **Progress Analytics & Dashboard** | Toqeer Ahmed | `app/services/progress_service.py`<br>`app/services/analytics_service.py`<br>`app/repositories/progress_repository.py`<br>`app/api/v1/endpoints/progress.py`<br>`app/api/v1/endpoints/analytics.py` | 9 unit tests, 12 integration tests passing (roster matrix, mastery distribution, question statistics). |
| **Module 2** | **Quiz & Assessment Engine** | Mustajaab Ul Fida Qadri | `app/services/quiz_service.py`<br>`app/repositories/quiz_repository.py`<br>`app/models/quiz.py`<br>`app/schemas/quiz.py`<br>`app/api/v1/endpoints/quizzes.py` | 56 tests passing (repository persistence, schema validation, service workflows, basis path scoring). |
| **Core** | **Security, Authentication & Migrations** | Toqeer Ahmed / Hiba Zulfiqar | `app/core/security.py`<br>`app/core/auth.py`<br>`app/core/logging.py`<br>`app/db/session.py`<br>`alembic/versions/` | 48 security/auth tests, 12 logging tests, 8 migration tests passing. |
| **Module 1 & 4** | **Course Management & Learning Paths** | Hiba Zulfiqar | `app/schemas/course.py`<br>`app/models/course.py`<br>`app/services/learning_path_service.py` | Initial schemas present; full end-to-end integration awaiting final teammate merge. |

---

## 3. Object-Oriented Design Patterns

To satisfy SE423 requirements, AdaptLearn implements three distinct GoF Design Patterns across its core construction, including one creational, one behavioural, and one architectural/structural pattern.

### 3.1 Pattern 1: GoF Factory Method Pattern (Creational)

- **Target Classes**:
  - Creator Abstraction: `backend/app/engine/recommendation_strategy.py::RecommendationStrategyCreator`
  - Concrete Creators: `RuleBasedStrategyCreator`, `PrerequisiteFirstStrategyCreator`, `MasteryBalancedStrategyCreator`
  - Concrete Products: `RuleBasedRecommendationStrategy`, `PrerequisiteFirstRecommendationStrategy`, `MasteryBalancedRecommendationStrategy`
  - Client / Factory Helper: `backend/app/engine/recommendation_strategy.py::RecommendationStrategyFactory`
- **Purpose**: Decouples the strategy selection and instantiation logic from the consuming client (`AdaptiveService`). It defines an abstract interface `create_strategy()` letting subclasses decide which concrete strategy to instantiate based on course configuration.
- **Maintainability & Extensibility Benefit**: Enables pedagogical researchers to add new adaptive recommendation algorithms (e.g., probabilistic Bayesian or spaced-repetition models) by creating a new `RecommendationStrategyCreator` subclass without modifying existing services or routers (adhering strictly to the Open/Closed Principle).
- **Rejected Alternative**: Hardcoded conditional instantiation or static dictionary lookup (`{"rule_based": RuleBasedStrategy()}`). This was rejected because it required modifying caller code every time a new strategy was added, violating OCP and hindering dynamic dependency injection during testing.
- **Automated Test Evidence**: `backend/tests/unit/test_recommendation_strategy.py::TestRecommendationStrategyFactoryMethod` (6 tests verifying creator instantiation enforcement, polymorphism, and product interface compliance).

### 3.2 Pattern 2: GoF Strategy Pattern (Behavioural)

- **Target Classes**:
  - Strategy Interface: `backend/app/engine/recommendation_strategy.py::RecommendationStrategy`
  - Concrete Strategy: `RuleBasedRecommendationStrategy`
  - Context: `backend/app/services/adaptive_service.py::AdaptiveService`
- **Purpose**: Encapsulates the recommendation algorithm in a family of interchangeable strategy classes. The `RuleBasedRecommendationStrategy` enforces Milestone 1 pedagogical ordering rules:
  1. Weak topics ($< 0.50$) prioritized before Developing topics ($0.50 \le \text{score} < 0.80$).
  2. Proficient topics ($\ge 0.80$) strictly excluded from recommendations.
  3. Prerequisite gating: a topic is blocked until all its prerequisites achieve Proficient status.
  4. Deterministic tie-breaking: ties in mastery score are broken alphabetically by topic name.
- **Maintainability Benefit**: Algorithm variants can be tested in isolation and hot-swapped at runtime based on course-level adaptive settings (`CourseAdaptiveSettings`).
- **Rejected Alternative**: A monolithic `if/elif/else` procedural block inside `AdaptiveService.get_recommendations`. Rejected because it mixed business routing with pedagogical mathematics, producing high cyclomatic complexity ($V(G) > 14$).
- **Automated Test Evidence**: `backend/tests/unit/test_recommendation_strategy.py` (18 tests verifying TC-18-1 through TC-18-6, determinism, and rationale explanations).

### 3.3 Pattern 3: Repository Pattern (Architectural / Structural Data Access)

- **Target Classes**:
  - `backend/app/repositories/adaptive_repository.py::AdaptiveRepository`
  - `backend/app/repositories/progress_repository.py::ProgressRepository`
  - `backend/app/repositories/quiz_repository.py::QuizRepository`
  - `backend/app/repositories/user_repository.py::UserRepository`
- **Purpose**: Mediates between domain services and database tables, providing a clean collection-like interface for accessing and persisting domain entities while completely encapsulating SQLAlchemy session lifecycles, SQL queries, and transaction commits/rollbacks.
- **Maintainability Benefit**: Services depend exclusively on repository interfaces rather than raw database sessions. This allows unit tests to execute lightning-fast in-memory doubles without database disk I/O, while production executes relational SQLite/PostgreSQL models.
- **Rejected Alternative**: Direct SQLAlchemy ORM querying or raw SQL statements within FastAPI endpoint functions. Rejected because it violated layered architecture boundaries, leaked ORM semantics into the web layer, and made unit testing impossible without active database mocks.
- **Automated Test Evidence**: `backend/tests/unit/test_persistence.py` (9 tests verifying database restart survival), `backend/tests/unit/test_quiz_repository.py` (9 tests verifying question bank CRUD and soft-delete transitions).

---

## 4. Defensive Programming & Error Handling

AdaptLearn employs robust defensive programming techniques at every layer to prevent corrupted state, security leakage, and unhandled crashes:

### 4.1 Boundary Validation via Pydantic V2
- All incoming payloads are validated at the API boundary using Pydantic V2 models (`QuizCreate`, `QuizSubmission`, `TopicRecommendationInput`, `CourseAdaptiveSettingsUpdate`).
- Custom field validators reject invalid domains:
  - Negative or zero response window sizes (`recent_responses_window >= 1`).
  - Inverted threshold bounds (`weak_threshold < proficient_threshold`).
  - Out-of-bounds difficulty weights and empty question option arrays.
  - Test evidence: `backend/tests/unit/test_quiz_schemas.py` (18 boundary tests) and `backend/tests/integration/test_adaptive_api.py`.

### 4.2 Standardized Domain Exception Hierarchy
The application defines a centralized domain exception hierarchy under `backend/app/core/errors.py`:
- `AppException` (Base)
  - `NotFoundError` (HTTP 404)
  - `ValidationError` (HTTP 400)
  - `ConflictError` (HTTP 409)
  - `ForbiddenError` (HTTP 403)
  - `UnauthorizedError` (HTTP 401)
  - `EngineError` (HTTP 500)
- Custom FastAPI exception handlers capture all domain errors and normalize responses into a uniform JSON structure:
  ```json
  {
    "success": false,
    "error": {
      "code": "RESOURCE_NOT_FOUND",
      "message": "Course with ID 999 not found"
    }
  }
  ```
  Internal Python stack traces are strictly suppressed to prevent information leakage (NFR-14).

### 4.3 Structured Logging & Sensitive Data Redaction
- Centralized Python logging configuration (`backend/app/core/logging.py`) with structured formatting across services, routers, and repositories.
- `SensitiveDataRedactionFilter`: Automatically scans log records and regex-redacts passwords, JWT tokens, Bearer authorization credentials, and API secrets.
- Test evidence: `backend/tests/unit/test_logging.py` (12 tests verifying logging levels, exception formatting, and redaction).

### 4.4 Transaction Atomicity & Scoring Boundary Defense
- Quiz attempt submission (`QuizService.submit_quiz_attempt`) executes scoring, attempt recording, question statistics accumulation, and response persistence inside an atomic SQLAlchemy session transaction.
- If any repository write fails, the entire transaction rolls back automatically (`test_atomic_transaction_rollback_on_persistence_error`).
- Scoring logic defensively validates against out-of-bounds option indices, missing options, and soft-deleted questions (`backend/tests/unit/test_quiz_scoring.py` — 11 Basis Path tests).

---

## 5. Concurrency & Thread Safety

### 5.1 Real Concurrency Audit & Identified Race Conditions
FastAPI executes request endpoints asynchronously, dispatching blocking operations to an internal threadpool. Under concurrent student usage, two real race conditions were audited and addressed:
1. **Concurrent Quiz Submissions**: Multiple students submitting attempts on the same quiz simultaneously.
2. **Concurrent Course Enrollments**: A student issuing rapid duplicate enrollment requests or multiple threads registering the same student concurrently.

### 5.2 Thread-Safety Approach & Synchronization
- **Scoped Database Sessions**: Every HTTP request receives an independent SQLAlchemy session via FastAPI's `Depends(get_db)`. Sessions are never shared across concurrent request threads, preventing cross-thread state corruption.
- **Idempotent Enrollment Synchronization**: `ProgressRepository.enroll_student` handles duplicate concurrent insertions by catching database `IntegrityError` exceptions, rolling back cleanly, and re-querying existing enrollment state, ensuring duplicate requests succeed idempotently without crashing.
- **SQLite Concurrency & Lock Mitigation**: Configured `timeout: 30.0` in engine `connect_args` (`backend/app/db/session.py`) and WAL mode compatibility, eliminating transient `database is locked` operational errors under write contention.

### 5.3 Automated Concurrency Test Evidence
The concurrency test suite in `backend/tests/integration/test_concurrency.py` executes 5 rigorous multithreaded scenarios using `concurrent.futures.ThreadPoolExecutor`:
- `test_concurrent_quiz_submissions_independent_students`: 5 parallel threads submit attempts simultaneously; verifies all 5 attempts persist with correct scores and isolated records.
- `test_concurrent_enrollment_attempts_are_idempotent`: 10 parallel threads attempt simultaneous enrollment; verifies zero duplicate records and zero unhandled errors.
- `test_concurrent_question_stats_updates_consistency`: 8 parallel threads submit answers to the same question; verifies atomic counter increments without lost updates.
- `test_mixed_concurrent_workload_database_integrity`: 12 parallel threads execute simultaneous reads, writes, enrollments, and quiz attempts with zero lock timeouts.

---

## 6. SOLID Principles & Code Quality

| Principle | Architectural Application in AdaptLearn | Real Codebase Evidence |
| :--- | :--- | :--- |
| **Single Responsibility (SRP)** | Every class has one reason to change. Mathematical calculation, policy categorization, recommendation ranking, and database persistence are segregated into separate classes. | `MasteryCalculator` calculates scores; `MasteryPolicy` maps scores to levels; `RecommendationStrategy` ranks topics; `AdaptiveRepository` handles persistence. |
| **Open/Closed (OCP)** | Classes are open for extension but closed for modification. New recommendation algorithms or repository backends are added via inheritance or implementation without altering existing consumers. | `RecommendationStrategyCreator` allows introducing new strategy variants without changing `AdaptiveService`. |
| **Liskov Substitution (LSP)** | Derived strategy and creator classes can substitute their base abstractions without altering program correctness. | `RuleBasedRecommendationStrategy` and `PrerequisiteFirstRecommendationStrategy` implement `RecommendationStrategy.recommend()` interchangeably. |
| **Interface Segregation (ISP)** | Clients depend only on the interfaces they require. Specialized endpoints call narrow service methods. | API endpoints interact with focused methods (`recalculate_mastery`, `get_recommendations`) rather than broad god-interfaces. |
| **Dependency Inversion (DIP)** | High-level modules do not depend on low-level modules; both depend on abstractions. | `AdaptiveService` receives repository instances via constructor injection, decoupling service logic from SQLAlchemy models. |

### Code Quality & Static Analysis Verification
- **Ruff (Linter & Formatter)**: `ruff check backend` passes with **0 errors, 0 warnings**.
- **MyPy (Static Typing)**: Passes with **0 type issues** across `backend/app/`.
- **AST Architecture Scanner**: Passes **11 architectural invariant tests** in `test_layers.py`.

---

## 7. Version Control Discipline & Team Contributions

### 7.1 Git Branching Strategy & History
- Primary development branch: `integration/m2-mustajaab` (integrated quality baseline).
- Upstream baseline: `main` (commit `c03d184`).
- Clean, semantic commit messages: `feat(...)`, `test(...)`, `fix(...)`, `docs(...)`.
- Zero force-pushes; all changes staged with verified test validation.
- Continuous Integration: GitHub Actions workflow (`.github/workflows/ci.yml`) runs automated linting and the complete pytest suite on every pull request.

### 7.2 Team Member Contributions & Rubric Defense Guide

#### Toqeer Ahmed (Lead Architect & SQA Lead)
- **Primary Ownership**: Module 3 (Adaptive Learning Engine), Module 5 (Progress Analytics & Dashboard), Architecture Isolation, Alembic Migrations, Structured Logging, Concurrency Testing Suite, IEEE SQA Suite.
- **Defense Topics**:
  - Pure engine boundary isolation and why AST testing is essential (NFR-05).
  - Mathematical formulation of weighted mastery recalculation over recent $N$ attempts (FR-16).
  - Implementation and testing of GoF Factory Method and Strategy patterns (CR-01).
  - Concurrency safety with SQLite lock handling and session lifecycles.

#### Mustajaab Ul Fida Qadri (Backend Engineer)
- **Primary Ownership**: Module 2 (Quiz & Assessment Engine), Question Bank Repository, Cyclomatic Complexity & White-Box Basis Path Scoring.
- **Defense Topics**:
  - White-box cyclomatic complexity analysis ($V(G) = 9$) and 11 basis path test scenarios in `test_quiz_scoring.py`.
  - Soft-delete semantics for answered questions vs hard-delete for unreferenced questions (FR-09).
  - Student-safe quiz projection stripping correct options and answer keys (FR-11).
  - Quiz creation question validation across courses and active statuses (FND-05).

#### Hiba Zulfiqar (Full-Stack Engineer)
- **Primary Ownership**: Module 1 (User & Course Management), Module 4 (Personalized Learning Paths), Frontend Views.
- **Defense Topics**:
  - Course and topic hierarchy management, sequential ordering, and prerequisite DAG constraints (FR-05..FR-07).
  - Student enrollment visibility and multi-tenant isolation guarding student privacy (FND-13 / NFR-06).
  - Frontend integration with React Context and REST API clients.

---

## 8. Architectural Deviations from Milestone 1

1. **Database Persistence Strategy**:
   - *M1 Concept*: Direct external PostgreSQL server connection.
   - *M2 Reality*: Version-controlled relational SQLite database with full SQLAlchemy 2.0 ORM models and Alembic versioned migrations (`backend/alembic/`). Ensures 100% data persistence across restarts without external container dependencies.
2. **Session Authentication Standard**:
   - *M1 Concept*: Informal development token strings.
   - *M2 Reality*: Production-grade signed JWT authentication with bcrypt password hashing, paired with database-validated development tokens (`token-<id>-<role>`) strictly guarded against unknown users (FND-02).
3. **Design Pattern Elevation**:
   - *M1 Concept*: Direct strategy instantiation.
   - *M2 Reality*: Implemented full GoF Factory Method pattern (`RecommendationStrategyFactory` / `RecommendationStrategyCreator`) satisfying SE423 creational pattern requirements.

---

## 9. Testing Summary & Commands

All automated tests execute cleanly in standard Python 3.10 virtual environments:

```powershell
# Execute the full test suite
backend\venv\Scripts\pytest backend\tests -q

# Execute static analysis
ruff check backend
```

### Execution Metrics
- **Total Automated Tests**: **260 tests**
- **Passed**: **260 tests (100% pass rate)**
- **Failed**: 0
- **Duration**: ~112 seconds
- **Test Modules**: 25 modules across architecture, security, persistence, unit, integration, logging, migrations, and concurrency.

---

## 10. Known Technical Limitations & Future Work

1. **Fagan Batch 2 Rework**: Findings FND-06 (student personalization in recommendations), FND-07 (soft-deleted question score denominator), FND-08 (topic question count check), FND-09 (topic order index auto-increment), FND-10 (inactive prerequisite handling), FND-11 (omitted questions in attempt history), FND-12 (patch question sync), and FND-35 (`/auth/me` user creation) are formally documented and scheduled for Batch 2 rework.
2. **Frontend Assessment Live Taking**: Frontend `AssessmentView.jsx` currently displays assessment preview and mock submission; full integration with live `/api/v1/quizzes/{id}/attempts` is planned post-M2.
3. **Production PostgreSQL Deployment**: Migration infrastructure supports PostgreSQL, but local automated testing utilizes SQLite with WAL mode. Containerized PostgreSQL staging remains scheduled for final deployment.
