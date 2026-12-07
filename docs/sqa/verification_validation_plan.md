# Verification and Validation (V&V) Plan

> **Document Status**: Active / Reconciled Quality Baseline (Post M2 Integration, Logging, Alembic & Concurrency)<br>
> **Project**: AdaptLearn<br>
> **Course**: Software Quality Assurance (SE431)<br>
> **Standard Reference**: IEEE Std 1012 (Standard for System, Software, and Hardware Verification and Validation)<br>
> **Current Evidence Baseline**: 246 Automated Backend Tests Executed & Passed

---

## 1. Objectives & Quality Philosophy

The primary objective of the AdaptLearn Verification and Validation (V&V) Plan is to establish a rigorous, repeatable quality assurance regime spanning all project milestones.

- **Verification ("Are we building the product right?")**: Ensures that each software artifact (requirements baseline, architectural layers, domain algorithms, API schemas, and test suites) strictly adheres to upstream specifications, architectural isolation rules (NFR-05), and coding standards.
- **Validation ("Are we building the right product?")**: Confirms that the integrated application fulfills educational needs, satisfies student learning progression and instructor analytics workflows, and satisfies the SE431 course evaluation criteria.

---

## 2. System Architecture & Scope

AdaptLearn follows a strict layered architecture with an isolated core domain:

```
[ HTTP Clients / Frontend UI ]
              │
              ▼
    [ API Routers (FastAPI) ]            <-- app/api/v1/endpoints/
              │
              ▼
   [ Application Services ]              <-- app/services/
        │              │
        ▼              ▼
[ Repositories ]   [ Adaptive Engine ]    <-- app/engine/ (Pure Python, Zero Frameworks)
        │
        ▼
   [ Database ]                          <-- SQLAlchemy / PostgreSQL
```

### Module Scope & Implementation Status

| Module | Scope & Core Responsibility | Owner | Current Implementation Status | Test Coverage Reference |
| :--- | :--- | :---: | :---: | :--- |
| **Core Infrastructure** | Configuration, health check, CORS, logging, Alembic migrations. | Core Lead | **Completed & Verified** | `test_health.py` (3 tests), `test_logging.py` (12 tests), `test_migrations.py` (8 tests) |
| **Module 1 (M1)** | User registration, authentication, RBAC, password security. | Hiba / Core | **Auth Completed & Verified**; Course/Topic CRUD pending M1 merge | `test_auth.py` (18 tests), `test_security_auth.py` (30 tests) |
| **Module 2 (M2)** | Question bank, dynamic quizzes, grading, attempt submission. | Mustajaab | **Completed & Verified** (Merged on integration branch) | `test_quiz_repository.py` (9 tests), `test_quiz_schemas.py` (18 tests), `test_quiz_service.py` (14 tests), `test_quiz_scoring.py` (11 tests), `test_quiz_api.py` (4 tests) |
| **Module 3 (M3)** | Mastery calculation, policy classification, parameter settings. | Toqeer | **Completed & Verified** | Unit & Integration suites (44 tests) |
| **Module 4 (M4)** | Recommendation strategy, prerequisite constraints, rationales. | Toqeer / Hiba | **Completed & Verified** | Unit & Integration suites (18 tests including Factory Method) |
| **Module 5 (M5)** | Student dashboard, progress history, instructor analytics. | Toqeer | **Completed & Verified** | Unit & Integration suites (21 tests) |

---

## 3. Verification Levels & Structure

Testing is organized into distinct levels to isolate algorithmic defects, architectural violations, and integration regressions:

### Level 1: Pure Domain Unit Testing
- **Location**: `backend/tests/unit/`
- **Target**: Pure Python algorithms and isolated service business logic without external dependencies.
- **Executed Suites**:
  - `test_mastery_policy.py` (12 tests): Boundary values for Weak ($<0.50$), Developing ($[0.50, 0.79]$), Proficient ($\ge 0.80$), and Not Assessed ($< \text{min\_responses}$).
  - `test_mastery_calculator.py` (16 tests): Difficulty-weighted calculation ($\text{Easy}=1.0, \text{Medium}=1.5, \text{Hard}=2.0$), sliding window ($N=5$), parameter configurability (FR-20), and deterministic output.
  - `test_recommendation_strategy.py` (18 tests): Strategy pattern and GoF Factory Method pattern, Weak before Developing prioritization, prerequisite satisfaction checking, and deterministic alphabetical tie-breaking.
  - `test_progress_service.py` (5 tests): Course completion percentage aggregation, empty attempt handling, and paginated history retrieval.
  - `test_analytics_service.py` (4 tests): Student roster matrix generation, topic mastery distribution aggregation, and zero-attempt question performance handling.
  - `test_quiz_repository.py` (9 tests): Question soft-delete, active question filtering, and quiz-question join table persistence.
  - `test_quiz_schemas.py` (18 tests): Input boundary validation, question count constraints, and student-safe response projection.
  - `test_quiz_service.py` (14 tests): Practice quiz assembly, RBAC enrollment/ownership checks, and attempt result retrieval.
  - `test_quiz_scoring.py` (11 tests): White-box basis path testing ($V(G)=9$) of automated grading and atomic transaction rollback.
  - `test_auth.py` (18 tests): Preset token formats, role-based access control, and Bearer token parsing.
  - `test_security_auth.py` (30 tests): Salted bcrypt password hashing, JWT cryptographic signing, token expiration, and registration/login endpoints.
  - `test_persistence.py` (9 tests): SQLite relational schema survival across repository recreation and process restarts.

### Level 2: Architectural & Static Verification
- **Location**: `backend/tests/architecture/`
- **Target**: Structural conformance, layer boundary enforcement, and framework isolation.
- **Executed Suites**:
  - `test_layers.py` (11 tests): Automated Abstract Syntax Tree (AST) scanner dynamically discovering all modules in `backend/app/engine/`. Verifies NFR-05 by asserting zero imports of `fastapi`, `starlette`, `sqlalchemy`, `pydantic`, `requests`, `httpx`, or outer-layer application packages (`app.api`, `app.services`, `app.repositories`). Includes scanner reliability tests ensuring comments and docstrings are ignored.
  - **Static Analysis**: Ruff linting and formatting configured via `ruff.toml` enforcing PEP 8 standards (NFR-16). Clean across all backend modules (0 errors).

### Level 3: API Integration & Cross-Module Pipeline Testing
- **Location**: `backend/tests/integration/`
- **Target**: FastAPI route handling, Pydantic schema validation, HTTP status codes, role-based access control, and multi-tenant data privacy.
- **Executed Suites**:
  - `test_adaptive_api.py` (7 tests): `GET/PUT /courses/{id}/adaptive-settings`, `GET /courses/{id}/recommendations`, `POST /courses/{id}/recalculate-mastery`.
  - `test_progress_api.py` (6 tests): `GET /courses/{id}/progress`, `GET /courses/{id}/attempts`, unauthorized access rejection (401), cross-student privacy enforcement (403), instructor viewing permissions.
  - `test_instructor_analytics_api.py` (6 tests): `GET /courses/{id}/analytics/mastery-distribution`, `GET /courses/{id}/analytics/student-roster`, `GET /courses/{id}/analytics/questions`, student role forbidden rejection (403), non-owner instructor rejection (403).
  - `test_quiz_api.py` (4 tests): Full quiz authoring, publishing, student taking, and scoring lifecycle.
  - `test_m2_m3_integration.py` (8 tests): End-to-end M2 Quiz Attempt $\rightarrow$ M3 Adaptive Mastery Recalculation $\rightarrow$ M5 Progress Dashboard pipeline.
  - `test_cross_module_integration.py` (5 tests): Multi-user security, instructor course boundaries, and cross-module consistency.
  - `test_frontend_contracts.py` (7 tests): Live backend API contracts for frontend AuthView and AssessmentView workflows.

### Level 4: Core System Health Testing
- **Location**: `backend/tests/test_health.py`
- **Target**: Application initialization, root endpoint, and health check readiness (3 tests).

### Level 5: Database Migration & Schema Parity Testing
- **Location**: `backend/tests/unit/test_migrations.py`
- **Target**: Alembic 1.20.1 migration infrastructure, Base metadata parity, upgrade idempotency, downgrade cycle, and safe adoption stamping (8 tests).

### Level 6: Concurrency & Multithreaded Race-Condition Testing
- **Location**: `backend/tests/integration/test_concurrency.py`
- **Target**: ThreadPoolExecutor multithreaded stress testing for quiz submissions, simultaneous attempts, uninitialized question stats, idempotent enrollments, and mixed workload SQLite integrity (5 tests, verified across 5 repeated runs with 0% flakiness).

### Level 7: Structured Logging & Sensitive Data Redaction Testing
- **Location**: `backend/tests/unit/test_logging.py`
- **Target**: SE423 Defensive Programming logging infrastructure, log level configuration, SensitiveDataFilter credential redaction (passwords, JWT Bearer tokens), and exception handler logging (12 tests).

---

## 4. Completed vs. Planned Verification Status

### A. Completed Verification (Evidence Baseline)
All 246 automated test cases pass cleanly with zero failures and zero regressions:

```text
================= 246 passed, 11 warnings in 104.16s =================
```

| Verification Area | Test Suite Location | Tests Count | Status | Associated Requirements |
| :--- | :--- | :---: | :---: | :--- |
| **Architecture Isolation** | `backend/tests/architecture/test_layers.py` | 11 | **Passed** | NFR-05, NFR-11, NFR-15 (Pure engine) |
| **Adaptive API Integration** | `backend/tests/integration/test_adaptive_api.py` | 7 | **Passed** | FR-16, FR-18, FR-20, FR-25 |
| **Concurrency & Race Conditions** | `backend/tests/integration/test_concurrency.py` | 5 | **Passed** | NFR-08, NFR-14, FR-13, FR-21, FR-24 |
| **Cross-Module Integration** | `backend/tests/integration/test_cross_module_integration.py` | 5 | **Passed** | Multi-module end-to-end pipeline |
| **Frontend API Contracts** | `backend/tests/integration/test_frontend_contracts.py` | 7 | **Passed** | FR-01, FR-02, FR-11, FR-13, NFR-04 |
| **Instructor Analytics API** | `backend/tests/integration/test_instructor_analytics_api.py` | 6 | **Passed** | FR-03, FR-22, FR-23, FR-24, NFR-05 |
| **M2 $\to$ M3/M5 Pipeline** | `backend/tests/integration/test_m2_m3_integration.py` | 8 | **Passed** | FR-08..FR-14, FR-16, FR-21..FR-24 |
| **Progress API Integration** | `backend/tests/integration/test_progress_api.py` | 6 | **Passed** | FR-15, FR-21, NFR-04, NFR-06 |
| **Quiz API Lifecycle** | `backend/tests/integration/test_quiz_api.py` | 4 | **Passed** | FR-08, FR-10, FR-11, FR-13, FR-14 |
| **System Core Health** | `backend/tests/test_health.py` | 3 | **Passed** | REQ-SYS-001 |
| **Analytics Service** | `backend/tests/unit/test_analytics_service.py` | 4 | **Passed** | FR-22, FR-23, FR-24 |
| **Authentication Contract** | `backend/tests/unit/test_auth.py` | 18 | **Passed** | NFR-04, NFR-14 (Preset tokens) |
| **Structured Logging** | `backend/tests/unit/test_logging.py` | 12 | **Passed** | NFR-14, NFR-16, SE423 Defensive Logging |
| **Mastery Calculator** | `backend/tests/unit/test_mastery_calculator.py` | 16 | **Passed** | FR-16, FR-20, NFR-10 |
| **Mastery Policy** | `backend/tests/unit/test_mastery_policy.py` | 12 | **Passed** | FR-17, NFR-10 |
| **Alembic Migrations** | `backend/tests/unit/test_migrations.py` | 8 | **Passed** | NFR-07, NFR-08, NFR-21 |
| **Relational Persistence** | `backend/tests/unit/test_persistence.py` | 9 | **Passed** | NFR-08, NFR-09, DEF-DATA-001 (Restart survival) |
| **Progress Service** | `backend/tests/unit/test_progress_service.py` | 5 | **Passed** | FR-15, FR-21 |
| **Quiz Repository** | `backend/tests/unit/test_quiz_repository.py` | 9 | **Passed** | FR-08, FR-09, FR-10, FR-12, NFR-09 |
| **Quiz Schemas** | `backend/tests/unit/test_quiz_schemas.py` | 18 | **Passed** | FR-08, FR-11, FR-25, NFR-05 |
| **Quiz Scoring Basis Paths** | `backend/tests/unit/test_quiz_scoring.py` | 11 | **Passed** | FR-13, FR-14, NFR-08, NFR-10 (McCabe Cyclomatic) |
| **Quiz Service** | `backend/tests/unit/test_quiz_service.py` | 14 | **Passed** | FR-08..FR-14, NFR-05, NFR-08 |
| **Recommendation Strategy** | `backend/tests/unit/test_recommendation_strategy.py` | 18 | **Passed** | FR-18, FR-19, NFR-10, CR-01 (Factory Method) |
| **Security & Auth Cryptography** | `backend/tests/unit/test_security_auth.py` | 30 | **Passed** | FR-01, FR-02, NFR-03, NFR-04 (Signed JWT, Bcrypt) |
| **Total Automated Tests** | — | **246** | **100% Pass** | Full Regression Baseline |

### B. Planned Verification (Future Milestones)

| Planned Activity | Target Requirement | Mechanism & Tooling | Precondition / Blocker |
| :--- | :--- | :--- | :--- |
| **End-to-End User Journey Tests** | FR-01 through FR-24 | Playwright / Simulated User Flows | Requires full frontend and final M1 module integration |
| **Production PostgreSQL Load Testing** | NFR-01, NFR-08 | Locust load test harness (50 concurrent users) on PostgreSQL | Requires container deployment and production DB instance |
| **Cross-Browser & Responsive Validation**| NFR-13 | Automated viewport testing down to 360px | Requires frontend UI delivery |
| **Peer Usability Walkthrough** | NFR-12 | Structured usability evaluation protocol | Requires frontend UI delivery |

---

## 5. Test Execution Instructions

### Windows (PowerShell)
To prevent `ModuleNotFoundError: No module named 'app'`, set `PYTHONPATH` before invoking pytest:

```powershell
# From project root:
$env:PYTHONPATH='backend'; .\backend\venv\Scripts\pytest backend/tests -v

# Run with line coverage report:
$env:PYTHONPATH='backend'; .\backend\venv\Scripts\pytest backend/tests --cov=backend/app --cov-report=term-missing
```

### Linux / macOS (Bash)
```bash
# From project root:
PYTHONPATH=backend ./backend/venv/bin/pytest backend/tests -v
```

---

## 6. Roles & Responsibilities

| Team Member | Verification & Validation Responsibilities |
| :--- | :--- |
| **Hiba Zulfiqar** | Author and verify Module 1 (Auth, User/Course Management) and Module 4 (Prerequisite Graphs); peer-review M2 and M3 pull requests. |
| **Mustajaab Ul Fida Qadri** | Author and verify Module 2 (Question Bank, Quizzes, Attempt Grading); peer-review M1 and M5 pull requests. |
| **Toqeer Ahmed** | Author and verify Module 3 (Adaptive Learning Engine) and Module 5 (Progress & Analytics); maintain AST architecture tests, CI/CD pipelines, and SQA quality documentation. |

---

## 7. Entry and Exit Criteria

### Entry Criteria for Pull Requests
1. Code passes Ruff static analysis checks (`ruff check .`) with zero errors.
2. Code builds cleanly without syntax errors or circular import dependencies.
3. Automated AST architecture test suite passes verifying pure engine isolation.

### Exit Criteria for Milestone Releases
1. 100% of implemented unit, integration, and architecture tests executed and passing.
2. Zero Critical (S1) or Major (S2) unresolved defects in the Defect Log.
3. All implemented functional and non-functional requirements linked in the RTM with verifiable test proof.
4. Formal technical inspection completed and signed off.
