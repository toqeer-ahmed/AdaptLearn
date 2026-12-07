# Formal Fagan Technical Inspection — Inspection Checklist

> **Project**: AdaptLearn (SE423 / SE431)  
> **Standard Reference**: IEEE Std 1028 (Standard for Software Reviews and Audits)  
> **Document Status**: Active Inspection Checklist (Preparation Phase)  
> **Target Scope**: All M1–M5 Backend Source Files, Database Models, Schemas, Routers, and Frontend API Client  

---

## 1. Overview & Checklist Instructions

Reviewers must inspect their assigned source code modules prior to the formal inspection meeting using this standardized checklist. The checklist combines AdaptLearn's original pure-engine verification criteria with comprehensive system-wide security, persistence, concurrency, and architecture checks.

Mark each item as:
- **[x] Satisfied**: Fully compliant with verified code evidence.
- **[ ] Defective**: Violation detected; log finding ID and cited line number.
- **[N/A] Not Applicable**: Criterion not relevant to the specific inspected module.

---

## 2. Core Inspection Checklist

### A. Architectural Conformance & Module Boundaries (NFR-05, NFR-15, NFR-21)
- [ ] **A-1 (Pure Engine Isolation)**: Does any module in `app/engine/` import FastAPI, Starlette, SQLAlchemy, or Pydantic? (Zero framework imports allowed per NFR-05).
- [ ] **A-2 (Engine Primitives)**: Are all engine parameters and return types pure Python dataclasses, primitives, or standard library collections (`list`, `dict`, `set`, `tuple`)?
- [ ] **A-3 (Layer Separation)**: Do API routers call **Services only**? (Routers must NOT inject or query repositories directly; see NFR-15 and FND-29).
- [ ] **A-4 (Repository Encapsulation)**: Are repositories the ONLY layer importing SQLAlchemy declarative models and managing SQL sessions?
- [ ] **A-5 (No Domain Logic in Schemas)**: Are Pydantic schemas restricted to serialization and validation, with zero business calculation logic?
- [ ] **A-6 (Single Source of Truth)**: Is each domain concept governed by a single authoritative database table? (No duplicate tables such as `course_owners` vs `courses.instructor_id` or `course_topics` vs `topics`; see FND-28).
- [ ] **A-7 (Database Migrations)**: Are all database schema alterations managed via version-controlled Alembic migrations rather than unmanaged `create_all()`? (NFR-21, FND-32).

---

### B. Authentication, Authorization & Security (NFR-03, NFR-04, NFR-06, Decision D5)
- [ ] **B-1 (Mandatory Endpoint Protection)**: Does every non-public endpoint enforce authentication via `Depends(get_current_user)` or `Depends(require_role(...))`? (See FND-01).
- [ ] **B-2 (Development Token Safety)**: Are unverified dev tokens (`Bearer token-<id>-<role>`) strictly disabled in production (`ALLOW_DEV_TOKENS=False`)? Do dev tokens reject non-existent user IDs? (See FND-02, FND-35).
- [ ] **B-3 (Cryptographic Signing)**: Are production JWT tokens cryptographically signed using HS256, verified for expiration, and validated against an environment-supplied secret?
- [ ] **B-4 (Credential Seeding)**: Are default user accounts with known passwords (`Password123!`) seeded ONLY in development/testing, never unconditionally in production? (See FND-03).
- [ ] **B-5 (Role Privilege Escalation Guard)**: Does registration prevent arbitrary role escalation, or is instructor self-registration controlled via an invitation/admin policy? (See FND-04).
- [ ] **B-6 (Cross-Course Resource Isolation)**: Are question IDs, quiz IDs, and topic IDs validated against the target course ownership before linking or updating? (See FND-05).
- [ ] **B-7 (Student Privacy Isolation)**: Are students strictly forbidden from viewing another student's quiz attempts, enrollment records, or progress dashboards? (HTTP 403 Forbidden per NFR-06; see FND-13).
- [ ] **B-8 (Instructor Privacy Boundary)**: Are instructors strictly forbidden from inspecting student records or enrollments for courses they do not instruct? (NFR-06, FND-13).
- [ ] **B-9 (Timing Side-Channel Protection)**: Does login authentication take constant-time paths regardless of whether the submitted email exists in the database? (See FND-20).
- [ ] **B-10 (Credential & Secret Redaction)**: Are passwords, JWT tokens, and bearer credentials completely redacted from log outputs and HTTP 422/500 error responses? (See FND-19).

---

### C. Input Validation & Boundary Handling (FR-01, FR-08, FR-11, BND/INT Classes)
- [ ] **C-1 (Pydantic Field Constraints)**: Do schemas define explicit length bounds (`min_length`, `max_length`), regex patterns, and numeric ranges (`ge`, `le`) on all fields?
- [ ] **C-2 (Option Index Bounds Check)**: Is `correct_option_index` strictly validated against `0 <= correct_option_index < len(options)` on both creation and partial PATCH updates? (See FND-12).
- [ ] **C-3 (Option Count Range)**: Does the question bank strictly enforce 2 to 5 options per question?
- [ ] **C-4 (Whitespace & Empty Input)**: Do string validators strip leading/trailing whitespace and reject empty or whitespace-only statements, titles, and names?
- [ ] **C-5 (SQL Wildcard Safety)**: Does case-insensitive searching escape SQL wildcard characters (`_` and `%`) or use exact equality to prevent false collisions? (See FND-18).
- [ ] **C-6 (Order Index Auto-Assignment)**: Does `TopicCreate.order_index` allow `None` to enable the repository auto-increment branch without unique constraint collisions? (See FND-09).
- [ ] **C-7 (API Contract Alignment)**: Do frontend API client calls match backend parameter locations (query string vs. JSON body)? (See FND-22).

---

### D. Data Integrity, Concurrency & Database Operations (NFR-08, NFR-09, Decision D6)
- [ ] **D-1 (Transactional Atomicity)**: Are multi-entity writes (attempt summary, answers, question stats, and adaptive responses) executed in a single atomic database transaction with automatic rollback on error? (NFR-08).
- [ ] **D-2 (Foreign Key Enforcement)**: Is SQLite configured to enforce foreign keys on every database connection via `PRAGMA foreign_keys = ON;`? (See FND-31).
- [ ] **D-3 (Soft-Delete Consistency)**: When questions or topics are soft-deleted (`is_active=False`), does quiz scoring consistently exclude them from score denominators and question totals? (See FND-07).
- [ ] **D-4 (Topic Deletion Integrity)**: Is topic deletion blocked if ANY question in the question bank references the topic, regardless of whether it has been attempted? (Decision D2, FND-08).
- [ ] **D-5 (Concurrent Write Safety)**: Are counter updates (`times_answered`, `times_correct`) executed using atomic SQL expressions (`UPDATE ... SET col = col + 1`) rather than Python read-modify-write? (See FND-27).
- [ ] **D-6 (Check-Then-Insert Race Guard)**: Are resource creation routines (user registration, course enrollment, settings initialization) guarded against race conditions via unique constraints and transactional catch-and-retry? (See FND-17, DEF-CONC-001, DEF-CONC-002).
- [ ] **D-7 (Connection Timeout Under Load)**: Is the SQLite connection timeout configured adequately ($\ge 30.0\text{s}$) to prevent `database is locked` operational errors under concurrent bursts? (DEF-CONC-003).
- [ ] **D-8 (N+1 Query Elimination)**: Are parent-child listings and roster queries optimized using SQL joins or batch loading (`in_()`) rather than per-item queries in a loop? (See FND-30).

---

### E. Mathematical & Algorithmic Correctness (FR-16, FR-17, NFR-10)
- [ ] **E-1 (Mastery Calculation Formula)**: In `mastery_calculator.py`, does the calculation strictly compute:
  $$\text{Mastery Score} = \frac{\sum (\text{weight}_i \times \text{correct}_i)}{\sum \text{weight}_i}$$
- [ ] **E-2 (Sliding Window Slicing)**: Does the calculator slice the most recent $N$ responses in temporal sequence ($R[-N:]$)?
- [ ] **E-3 (Window Size Consistency)**: Is the default sliding window size identical between the database schema and engine constant? (Consolidate 5 vs 10; see FND-25).
- [ ] **E-4 (Omitted Questions in Mastery)**: Are unanswered/skipped questions in a submitted quiz recorded as incorrect in adaptive topic history to prevent mastery inflation? (See FND-11).
- [ ] **E-5 (Zero Division Guard)**: Is division-by-zero safely prevented when total possible weight is 0.0 or response history is empty?
- [ ] **E-6 (Boundary Value Classification)**: Does `MasteryPolicy` correctly classify exact boundary thresholds:
  - $< 0.50 \rightarrow \text{Weak}$
  - $0.50 \le \text{score} < 0.80 \rightarrow \text{Developing}$
  - $\ge 0.80 \rightarrow \text{Proficient}$
  - $< \text{min\_responses} \rightarrow \text{"Not Assessed"}$
- [ ] **E-7 (Individualized Recommendations)**: Does `get_recommendations` calculate topic mastery based on the requesting student's actual attempt history, rather than course-level static defaults? (See FND-06).
- [ ] **E-8 (Recommendation Priority Ordering)**: Are `"Weak"` topics ranked before `"Developing"`, `"Proficient"` topics excluded, and prerequisites prioritized? (TC-18-1..3).
- [ ] **E-9 (Inactive Prerequisite Handling)**: When a prerequisite topic is inactive, do M3 and M4 handle it consistently so a topic is not recommended in M3 while permanently locked in M4? (See FND-10).

---

### F. Error Handling & Information Leakage (NFR-07, NFR-14)
- [ ] **F-1 (Generic Internal Error Responses)**: Do HTTP 500 error handlers return sanitized generic error messages rather than raw database or trace exception strings? (See FND-19).
- [ ] **F-2 (Consistent Status Codes)**: Does the application use current Starlette constants (`HTTP_422_UNPROCESSABLE_CONTENT` rather than deprecated `HTTP_422_UNPROCESSABLE_ENTITY`)? (See FND-39).
- [ ] **F-3 (Structured Logging)**: Are runtime errors, access rejections, and transaction rollbacks logged using structured Python logging with contextual correlation IDs? (NFR-14).
- [ ] **F-4 (Controlled Exception Hierarchies)**: Do domain exceptions raised in the engine get mapped cleanly to appropriate HTTP status codes in the service/router layer without unhandled 500 crashes?

---

### G. Test Coverage, Isolation & CI/CD (NFR-16, NFR-17)
- [ ] **G-1 (Test Database Isolation)**: Does the automated integration test suite execute against an isolated temporary SQLite database fixture, preventing corruption or wiping of local developer databases? (See FND-33).
- [ ] **G-2 (TDD Regression Coverage)**: Does every reported defect have a corresponding automated test that fails on the unpatched codebase (RED) and passes post-fix (GREEN)?
- [ ] **G-3 (AST Layer Boundary Tests)**: Does `test_layers.py` verify that `app/engine/` remains 100% isolated from outer framework packages?
- [ ] **G-4 (CI Pipeline Coverage)**: Does `.github/workflows/ci.yml` execute automated linting (`ruff check`), frontend static analysis (`oxlint`), and test coverage reporting alongside Pytest? (See FND-36).
- [ ] **G-5 (Dependency Pinning)**: Are all runtime dependencies in `backend/requirements.txt` pinned to exact semantic versions to prevent environment drift? (See FND-36).

---

### H. Code Quality, Complexity & Hygiene (NFR-16)
- [ ] **H-1 (Cyclomatic Complexity Limit)**: Are functions structured with cyclomatic complexity $V(G) \le 10$ per Ruff rule C901? (Refactor `get_current_user`, `submit_quiz_attempt`, and `generate_learning_path`; see FND-37).
- [ ] **H-2 (Elimination of Dead Code)**: Are unused schema classes (`QuizUpdate`, `QuizAddQuestionsRequest`) and uncalled repository methods either wired to functional endpoints or deleted? (See FND-40).
- [ ] **H-3 (Magic Default Elimination)**: Are magic integer fallbacks (`topic_id or 1`, `instructor_id=1`) replaced with mandatory validated parameters? (See FND-40).
- [ ] **H-4 (Python 3.10+ Type Annotations)**: Are all function signatures annotated with modern typing (`list[T]`, `dict[K, V]`, `T | None`)?
