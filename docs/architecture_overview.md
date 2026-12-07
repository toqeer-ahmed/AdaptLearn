# AdaptLearn Architecture Overview

> **Status**: Verified Milestone 2 Release Candidate Architecture<br>
> **Last Updated**: November 21, 2026<br>
> **Repository**: [https://github.com/toqeer-ahmed/AdaptLearn](https://github.com/toqeer-ahmed/AdaptLearn)<br>
> **Baseline Commit**: `efeba33` (Working Tree Verification Snapshot)

---

## 1. System Vision & Context

AdaptLearn is an adaptive education platform created for Software Quality Assurance (SE431) and Software Design & Architecture (SE423). The platform personalizes student learning paths, administers automated assessments, dynamically adjusts content difficulty based on demonstrated mastery, and delivers progress analytics to students and instructors.

---

## 2. Implemented Architecture vs. Planned Target

### 2.1 Currently Implemented Architecture (Milestone 2 Release Candidate)
- **Decoupled Monorepo Structure**: Separate `frontend/` (React/Vite) and `backend/` (FastAPI) applications communicating over standardized RESTful JSON APIs.
- **Frontend Architecture**:
  - Interactive multi-view React 19 application with responsive custom CSS (supporting viewports down to 360px per NFR-13).
  - 6 functional views: `StudentDashboard`, `InstructorAnalytics`, `AdaptiveSettings`, `AssessmentView`, `AuthView`, and `SystemHealth`.
  - Reusable API client (`src/api/client.js`) with Bearer token injection and standardized error normalization.
  - Persona Switcher Context (`src/context/AuthContext.jsx`) enabling instant switching between student, instructor, and unauthorized roles.
  - Linted cleanly via Oxlint (0 warnings, 0 errors).
- **Backend Architecture**:
  - Layered architecture: `API Routers -> Services -> Repositories -> Storage; Services -> Engine`.
  - **Pure Engine Isolation (NFR-05)**: The adaptive learning engine (`backend/app/engine/`) contains **zero** imports of web frameworks (`FastAPI`), ORMs (`SQLAlchemy`), or data validation libraries (`Pydantic`). Pure Python dataclasses, pure functions, and domain exceptions only.
  - **Module 3 (Adaptive Learning Engine)**: Implemented with `MasteryCalculator`, `MasteryPolicy`, and Strategy-pattern `RecommendationStrategy`.
  - **Module 5 (Progress Analytics & Dashboard)**: Implemented with `ProgressService` and `AnalyticsService`.
  - **Data Access Layer**: `AdaptiveRepository` and `ProgressRepository` provide in-memory repository test doubles decoupling business logic from live databases.
  - **Authentication & RBAC (NFR-04, NFR-05, NFR-06)**: Bearer token validation and multi-tenant authorization guarding student privacy and instructor course ownership.
  - Centralized Pydantic configuration (`app/core/config.py`) and JSON exception handlers (`app/core/errors.py`).
- **Testing & Verification**:
  - **87 automated tests passing** (11 architecture tests, 50 unit tests, 23 integration tests, 3 core health tests).
  - AST architecture scanner verifying engine boundary isolation.
  - Static analysis clean: 0 Ruff errors, 0 MyPy issues.

### 2.2 Planned Target Architecture (Post-M2 Roadmap)
- Transition from in-memory repository doubles to persistent PostgreSQL tables using SQLAlchemy 2.0 ORM models (`app/models/`) and Alembic migrations (NFR-21).
- Ingestion of teammate modules: Module 1 (Hiba - User & Course Management) and Module 2 (Mustajaab - Quiz & Assessment Engine) once merged to `main`.
- Formal adoption of Change Requests CR-01 (Observer Pattern) and CR-02 (Background Report Job Concurrency) upon team sign-off.

```
┌────────────────────────────────────────────────────────────────────────┐
│                   IMPLEMENTED SYSTEM TOPOLOGY (M2 RC1)                 │
│                                                                        │
│   ┌───────────────────────────┐         REST / JSON                    │
│   │   React 19 Frontend       │ <─────────────────────────────┐        │
│   │   (Vite, JS, Context API) │                               │        │
│   │   - Student Dashboard     │                               │        │
│   │   - Instructor Analytics  │ ──────────────────────────┐   │        │
│   │   - Adaptive Settings     │    HTTP + Bearer Token    │   │        │
│   │   - Assessment Preview    │                           ▼   │        │
│   │   - Persona Switcher      │              ┌──────────────────────┐  │
│   └───────────────────────────┘              │  FastAPI Backend     │  │
│                                              │  (app/main.py)       │  │
│                                              └──────────┬───────────┘  │
│                                                         │              │
│                                 ┌───────────────────────┴──────────┐   │
│                                 ▼                                  ▼   │
│                   ┌───────────────────────────┐      ┌───────────────┐ │
│                   │ API Routers (app/api/v1/) │      │ Core & Auth   │ │
│                   │ - adaptive.py             │      │ - auth.py     │ │
│                   │ - progress.py             │      │ - errors.py   │ │
│                   │ - analytics.py            │      │ - config.py   │ │
│                   │ - health.py               │      └───────────────┘ │
│                   └─────────────┬─────────────┘                        │
│                                 ▼                                      │
│                   ┌───────────────────────────┐                        │
│                   │ Services (app/services/)  │                        │
│                   │ - adaptive_service.py     │                        │
│                   │ - progress_service.py     │                        │
│                   │ - analytics_service.py    │                        │
│                   └──────┬─────────────┬──────┘                        │
│                          │             │                               │
│            Pure Domain   │             │ Domain Data                   │
│            Calls         ▼             ▼ Access                        │
│   ┌───────────────────────────┐   ┌───────────────────────────┐        │
│   │ Pure Python Engine        │   │ Repositories              │        │
│   │ (app/engine/) [NFR-05]    │   │ (app/repositories/)       │        │
│   │ - mastery_calculator.py   │   │ - adaptive_repository.py  │        │
│   │ - mastery_policy.py       │   │ - progress_repository.py  │        │
│   │ - recommendation_strategy │   │   [Decoupled In-Memory    │        │
│   │   (Strategy Pattern)      │   │    Repository Doubles]    │        │
│   └───────────────────────────┘   └─────────────┬─────────────┘        │
│                                                 ▼                      │
│                                   ┌───────────────────────────┐        │
│                                   │ PostgreSQL Database       │        │
│                                   │ [STATUS: PLANNED FOR M3]  │        │
│                                   └───────────────────────────┘        │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 3. Technology Stack Breakdown

| Layer | Component | Implemented Version | Target Specification | Status |
| :--- | :--- | :--- | :--- | :---: |
| **Frontend** | Framework & Bundler | React `19.3.1`, Vite `8.3.8` | React SPA with client-side views | **Verified** |
| | Language & Styling | JavaScript (ESM, JSX), Vanilla CSS3 | Modular, responsive design down to 360px | **Verified** |
| | State & Network | Context API, Reusable `client.js` | Bearer token interceptor, error parsing | **Verified** |
| | Linter | Oxlint (`v1.94.0`) | Fast JSX linting; 0 errors, 0 warnings | **Verified** |
| **Backend** | Web Framework | FastAPI `0.162.5` | RESTful API with version prefix `/api/v1` | **Verified** |
| | Server | Uvicorn `0.54.0` | ASGI development and production server | **Verified** |
| | Validation | Pydantic v2 (`2.14.4`), Settings (`2.15.0`)| Strict request/response DTO schemas | **Verified** |
| | Error Handling | Centralized JSON handlers (`app/core/errors.py`)| Predictable error format `{success, error}` | **Verified** |
| | Linter & Formatter | Ruff (`v0.16.3`) | PEP 8 style, import sorting, bugbear guards | **Verified** |
| | Type Checking | MyPy (`v2.3.0`) | Strict static type annotations across app | **Verified** |
| **Computational Engine**| Architecture | Pure Python Standard Library | Zero framework imports (NFR-05) | **Verified** |
| | Algorithms | Difficulty-weighted sliding window | Deterministic mastery & recommendations | **Verified** |
| **Persistence** | Database Engine | In-memory decoupled repository doubles | PostgreSQL 15+ (Relational) | **Planned** |
| | ORM / Models | Abstract repository domain records | SQLAlchemy 2.0 ORM models | **Planned** |
| | Migrations | Package markers initialized | Alembic versioned migrations | **Planned** |
| **Testing** | Test Framework | Pytest `9.2.0`, HTTPX `0.28.1` | 87 automated tests (100% pass rate) | **Verified** |

---

## 4. Architectural Layering & Responsibilities

The backend enforces strict separation of concerns across four discrete layers:

```
backend/app/
├── api/             --> [Layer 1: Web Routers / HTTP Presentation]
├── core/            --> [Cross-Cutting: Auth, Config, Standard Errors]
├── schemas/         --> [Data Transfer: Pydantic Validation Schemas]
├── services/        --> [Layer 2: Business Rules & Workflow Orchestration]
├── repositories/    --> [Layer 3: Data Access & Persistence Abstraction]
├── engine/          --> [Domain Core: Pure Python Adaptive Engine (NFR-05)]
└── models/          --> [Layer 4: Relational Domain Models - Planned]
```

### Layer 1: API / Presentation Layer (`app/api/`)
- Solely handles HTTP routing, query/path parameter parsing, and status code assignment.
- Enforces authentication and authorization dependencies (`require_role`, `get_current_user`).
- Never executes database queries or business calculations directly.

### Layer 2: Business Logic / Services (`app/services/`)
- Orchestrates domain workflows: `AdaptiveService`, `ProgressService`, `AnalyticsService`.
- Coordinates calls between repositories and the pure engine.
- Assembles consolidated view models (e.g., student progress dashboards, instructor roster matrices).

### Layer 3: Repository Layer (`app/repositories/`)
- Encapsulates storage interactions behind typed repository methods.
- Exposes typed domain dataclasses (`AttemptRecord`, `QuestionStatsRecord`).
- Decouples business logic from SQL and database drivers, allowing 100% isolated unit and integration testing.

### Pure Domain Core: Adaptive Learning Engine (`app/engine/`)
- **Strictly Isolated (NFR-05)**: Zero imports of FastAPI, SQLAlchemy, or Pydantic.
- `MasteryPolicy`: Evaluates score thresholds (`Weak`, `Developing`, `Proficient`, `Not Assessed`).
- `MasteryCalculator`: Evaluates difficulty-weighted sliding window ($N$ responses).
- `RecommendationStrategy`: Pluggable strategy ranking candidates prioritizing unmet prerequisites.

---

## 5. Module Ownership & Cross-Module Interfaces

```mermaid
flowchart TD
    subgraph M1["Module 1: User & Course Management (Hiba)"]
        AUTH["Auth & Sessions (FR-01, FR-02)"]
        CRS["Course & Topic Management (FR-04..FR-07)"]
    end

    subgraph M2["Module 2: Quiz & Assessment Engine (Mustajaab)"]
        QZ["Quiz & Question Authoring (FR-08..FR-10)"]
        SUB["Attempt Submission & Grading (FR-11..FR-14)"]
    end

    subgraph M3["Module 3: Adaptive Learning Engine (Toqeer)"]
        CALC["MasteryCalculator (FR-16)"]
        POL["MasteryPolicy (FR-17)"]
        PARAM["Adaptive Settings (FR-20)"]
    end

    subgraph M4["Module 4: Personalized Learning Paths (Hiba)"]
        STRAT["RecommendationStrategy (FR-18, FR-19)"]
        PATH["Prerequisite Graph Sequencing"]
    end

    subgraph M5["Module 5: Progress Analytics & Dashboard (Toqeer)"]
        DASH["Student Progress Dashboard (FR-21)"]
        HIST["Attempt History (FR-15)"]
        ANL["Instructor Progress Analytics (FR-22..FR-24)"]
    end

    AUTH -.->|"Bearer Token"| DASH
    AUTH -.->|"Bearer Token"| ANL
    CRS -.->|"Topics & Prerequisites"| STRAT
    SUB -->|"Attempt Responses"| CALC
    CALC -->|"Topic Mastery Scores"| DASH
    CALC -->|"Topic Mastery Scores"| ANL
    STRAT -->|"Ordered Recommendations"| DASH
    SUB -->|"Attempt Records"| HIST
```

---

## 6. Request-Response Flow (Example: Assessment to Analytics Pipeline)

```mermaid
sequenceDiagram
    autonumber
    actor Student
    participant API as FastAPI Router (progress.py / adaptive.py)
    participant Auth as Auth Dependency (auth.py)
    participant Serv as AdaptiveService / ProgressService
    participant Eng as MasteryCalculator (Engine / NFR-05)
    participant Repo as ProgressRepository & AdaptiveRepository
    actor Instructor

    Student->>API: POST /courses/101/recalculate-mastery (Answers payload)
    API->>Serv: recalculate_attempt_mastery(request)
    Serv->>Repo: append_student_response(...)
    Serv->>Eng: calculate_mastery(responses)
    Eng-->>Serv: TopicMasteryResult (score, level)
    Serv-->>API: Updated Topic Masteries
    API-->>Student: HTTP 200 OK

    Student->>API: GET /courses/101/progress (with Bearer Token)
    API->>Auth: get_current_user (Validates token)
    API->>Serv: get_student_progress(student_id, course_id)
    Serv->>Repo: get_student_topic_responses(...)
    Serv->>Eng: RecommendationStrategy.recommend(...)
    Eng-->>Serv: Ordered Recommendations + Pedagogical Rationales
    Serv-->>API: Consolidated Dashboard Payload
    API-->>Student: HTTP 200 OK (Completion %, Topics, Recs, History)

    Instructor->>API: GET /courses/101/analytics/mastery-distribution
    API->>Auth: require_role("Instructor") & Verify Course Ownership
    API->>Serv: get_mastery_distribution(course_id)
    Serv->>Repo: get_course_enrolled_students(...)
    Serv-->>API: Student Counts per Level per Topic (FR-23)
    API-->>Instructor: HTTP 200 OK
```

---

## 7. Rubric Design Patterns & SOLID Compliance

1. **Strategy Pattern (Behavioral)**: `RecommendationStrategy` interface with concrete `RuleBasedRecommendationStrategy`. Tested for dynamic runtime interchangeability.
2. **Repository Pattern (Structural)**: Abstract repository doubles isolating domain logic from physical storage engines.
3. **Dependency Injection**: Used across all API controllers to inject repositories and domain services via FastAPI dependencies.
4. **SOLID Principles**:
   - **SRP**: Single responsibility per class across engine, services, and repositories.
   - **OCP**: Recommendation algorithms extensible via pluggable registry.
   - **LSP**: Strategy implementations adhere to common polymorphic contract.
   - **ISP**: Clean domain dataclasses without fat ORM coupling.
   - **DIP**: High-level services depend on abstract repository interfaces.
