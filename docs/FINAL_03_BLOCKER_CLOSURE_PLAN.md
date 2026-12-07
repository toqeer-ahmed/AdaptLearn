# AdaptLearn — Milestone 2 Critical Blocker Verification & Fast-Track Completion Plan

> **Document Version**: 1.0.0  
> **Status**: Official Engineering Blocker Audit & Fast-Track Action Plan  
> **Project**: AdaptLearn (SE431 Software Quality Assurance / SE423 Software Design & Architecture)  
> **Auditor**: Lead Engine Architect & SQA Engineer (Toqeer Ahmed, `u2023728@giki.edu.pk`)  
> **Date**: November 21, 2026  
> **Audit Standard**: IEEE Std 1012 (V&V) / SE431 Master Plan Quality Gate  
> **Audit Baseline**: Commit `efeba33` + Working Tree Snapshot

---

## 1. Executive Summary

This document performs an unsparing, evidence-based verification of the AdaptLearn repository following the **CONDITIONAL GO** determination from Task FINAL-01. While previous tasks (E-01 through E-04, M5 P-01/P-02, SQA suites, FE-01, INT-01, and FINAL-02) successfully established an isolated adaptive learning engine, a functional analytics service, a 6-view React frontend, and **87 passing automated tests**, the project is **not yet genuinely submission-ready**.

A rigorous audit of the physical codebase reveals that several foundational requirements currently rely on **simulated tokens, volatile in-memory repositories, and unintegrated teammate placeholders**:
1. **Database & Persistence**: Zero database servers are connected. Repositories store data exclusively in ephemeral Python dictionaries. All application state vanishes upon server restart. Real ACID transactions and database-level concurrency row locks do not exist.
2. **Authentication & Security**: Authentication is **cryptographically simulated**. Tokens are parsed via regex (`Bearer token-<id>-<role>`) with no cryptographic signatures, no JWT hashing, and no expiration checks. Any role or identity can be spoofed by any client. Passwords are never hashed or verified. Furthermore, a frontend token format discrepancy (`dev-token-...` vs `token-...`) causes live frontend API calls to fail with HTTP 401.
3. **Teammate Module Ingestion**: Module 1 (Hiba: User & Course Management) and Module 2 (Mustajaab: Quiz & Assessment Engine) exist neither on the local working branch nor on remote GitHub branches.
4. **Rubric Design Patterns**: The Strategy pattern is implemented and tested. However, the required **Creational pattern** (Factory Method) and **Observer pattern** remain in `Proposed` status (CR-01) and are not implemented in production code.
5. **SQA Consistency**: An audit discrepancy exists where earlier SQA documents (RTM, Risk Register, Defect Log, Inspection Report) record an **82-test cutoff**, whereas post-integration documents record **87 tests**.

This report distinguishes actual blockers from optional enhancements, defines precise task batches, assigns clear ownership, and establishes a fast-track sequence to achieve an unassailable **UNCONDITIONAL GO**.

---

## 2. Critical Blocker Verification Audit

### 2.1 Database & Persistence Layer

| Audit Dimension | Physical Reality in Repository | Rubric / NFR Requirement | Severity | Blocker Status |
| :--- | :--- | :--- | :---: | :---: |
| **PostgreSQL Integration** | `requirements.txt` contains no PostgreSQL drivers (`psycopg2`, `asyncpg`). No database engine or connection pool is initialized. | NFR-07, NFR-09 | **CRITICAL** | **BLOCKER** |
| **SQLAlchemy ORM Models** | `backend/app/models/__init__.py` contains only placeholder docstrings. Zero model classes exist. | NFR-07, NFR-15 | **CRITICAL** | **BLOCKER** |
| **Database Migrations** | Alembic is not installed or configured; no `alembic/` directory or migration versions exist. | NFR-21 | **MODERATE** | **DEFERRED / NON-BLOCKER** |
| **Repository Storage Engine** | `AdaptiveRepository` and `ProgressRepository` use in-memory dictionaries (`self._course_settings`, `self._attempts`). | Architecture Baseline | **HIGH** | **BLOCKER** |
| **Data Survivability** | Application state resides in global in-memory singletons. When Uvicorn restarts, **all data is wiped**. | Reliability / Demo | **HIGH** | **BLOCKER** |
| **Real ACID Transactions** | Business services execute in-memory dict mutations; no `db.commit()` or `db.rollback()` boundaries exist. | NFR-08 | **HIGH** | **BLOCKER** |
| **Concurrency & Row Locking** | TC-31 requires `SELECT ... FOR UPDATE` locking during quiz attempts. Untestable against Python dicts. | TC-31, NFR-08 | **HIGH** | **BLOCKER** |

### 2.2 Authentication & Security

| Audit Dimension | Physical Reality in Repository | Rubric / NFR Requirement | Severity | Blocker Status |
| :--- | :--- | :--- | :---: | :---: |
| **Cryptographic Validity** | Auth in `backend/app/core/auth.py` is a simple regex match: `r"^Bearer\s+token-(\d+)-(student\|instructor)$"`. No cryptographic signing. | NFR-04 | **CRITICAL** | **BLOCKER** |
| **Password Hashing** | No registration or login endpoints exist on backend. Passwords are never hashed using bcrypt or Argon2. | NFR-03 | **CRITICAL** | **BLOCKER** |
| **Token Forgery** | Any client can forge any user ID or administrative role simply by crafting an arbitrary plaintext string (e.g., `Bearer token-1-instructor`). | NFR-04, NFR-05 | **CRITICAL** | **BLOCKER** |
| **Token Format Mismatch** | `frontend/src/context/presets.js` sets token to `dev-token-student-101`. Backend expects `token-101-student`. Live requests fail with **HTTP 401**. | Bug / Integration | **HIGH** | **BLOCKER** |
| **Backend Authorization** | Role and student privacy checks (FR-03, NFR-06) are strictly enforced in route handlers, but operate on spoofable claims. | NFR-05, NFR-06 | **MODERATE** | **PARTIAL** |

### 2.3 Team Module Status (Hiba & Mustajaab)

| Module & Owner | Local Presence | Remote Git Branch | Merged to `main` | Integrated with M3/M5 | Test Coverage | Status |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **M1: User & Course Mgmt (Hiba)** | Absent (docstrings only) | Absent (`origin/main` only) | No | No | 0 tests | **MISSING** |
| **M2: Quiz Engine (Mustajaab)** | Absent (docstrings only) | Absent (`origin/main` only) | No | No | 0 tests | **MISSING** |
| **M3: Adaptive Engine (Toqeer)** | Full (`app/engine/`) | Local Working Tree | Unstaged | Yes (M5) | 51 tests | **VERIFIED** |
| **M4: Learning Paths (Hiba)** | Algorithm ready in M3 | Absent | No | Partial | 12 tests | **PARTIAL** |
| **M5: Analytics Dashboard (Toqeer)**| Full (`app/services/`) | Local Working Tree | Unstaged | Yes (M3) | 21 tests | **VERIFIED** |

### 2.4 Software Design Patterns (SE423 / SE431 Rubric)

| Design Pattern | Category | Required by Rubric | Implemented in Code? | Approved vs Proposed | Verified Test Proof |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Strategy Pattern** | Behavioral | Yes | **YES** (`RecommendationStrategy`, `RuleBasedRecommendationStrategy`) | **Approved / Implemented** | `test_recommendation_strategy.py::TestStrategyPatternInterchangeability` |
| **Factory Method** | Creational | Yes ($\ge 1$ creational) | **NO** (Only a simple dictionary lookup helper `get_recommendation_strategy()` exists) | **Proposed (CR-01)** | Unmet rubric requirement |
| **Observer Pattern** | Behavioral | Yes (Advanced) | **NO** (Gated under CR-01; zero observer code authored) | **Proposed (CR-01)** | Unmet rubric requirement |
| **Repository Pattern** | Architectural | Implied | **YES** (`AdaptiveRepository`, `ProgressRepository`) | **Implemented (In-Memory)** | Verified in integration tests |
| **Dependency Injection** | Architectural | Implied | **YES** (FastAPI `Depends` across all route handlers) | **Implemented** | Verified across all API tests |

### 2.5 Frontend Integration Realism

| Frontend View / Component | Intended Requirements | Live Backend API Connected? | Actual Behavior During User Interaction |
| :--- | :--- | :---: | :--- |
| **System Health (`SystemHealth.jsx`)** | REQ-SYS-001 | **LIVE** | Queries `GET /health`. Displays live backend uptime, version, and status card cleanly. |
| **Adaptive Settings (`AdaptiveSettings.jsx`)**| FR-20, FR-25 | **LIVE** | Queries `GET/PUT /api/v1/courses/{id}/adaptive-settings`. Saves to in-memory repo; validates bounds. |
| **Student Dashboard (`StudentDashboard.jsx`)**| FR-21, FR-15, FR-18 | **BLOCKED BY TOKEN** | Connects to live endpoints, but default preset token (`dev-token-student-101`) is rejected with 401. |
| **Instructor Analytics (`InstructorAnalytics.jsx`)**| FR-22, FR-23, FR-24 | **BLOCKED BY TOKEN** | Connects to live endpoints, but default preset token is rejected with 401. |
| **Assessment Preview (`AssessmentView.jsx`)** | FR-08..FR-14 | **SIMULATED / PREVIEW** | Takes hardcoded local preview questions; displays explicit warning that backend M2 is BLOCKED. |
| **Authentication View (`AuthView.jsx`)** | FR-01, FR-02 | **SIMULATED / PREVIEW** | Validates form fields on client; displays explicit warning that backend M1 is BLOCKED. |

### 2.6 SQA Deliverables Consistency

| Document | Stated Test Total | Actual Passing Suite | Discrepancy Cause & Impact |
| :--- | :---: | :---: | :--- |
| `docs/sqa/requirements_traceability_matrix.md` | 82 Tests | 87 Tests | Frozen at Task SQA-01 before 5 cross-module integration tests were authored. |
| `docs/sqa/risk_register.md` | 82 Tests | 87 Tests | Evaluated at baseline; needs refresh to 87. |
| `docs/sqa/formal_inspection_report.md` | 82 Tests | 87 Tests | References 82 tests passing prior to INT-01. |
| `docs/sqa/defect_log.md` | 82 Tests | 87 Tests | Notes 82 passing tests. |
| `docs/sqa/test_execution_report.md` | 87 Tests | 87 Tests | Accurate (updated in FINAL-02). |
| `docs/FINAL_M2_AUDIT.md` | 87 Tests | 87 Tests | Accurate (updated in FINAL-01). |
| `docs/M2_SUBMISSION_PACKAGE.md` | 87 Tests | 87 Tests | Accurate (updated in FINAL-02). |
| `docs/ai-usage-log.md` | 14 Entries | 14 Entries | Accurate up to INT-01; needs entries for FINAL-01, FINAL-02, and FINAL-03. |
| **Fagan Inspection Meeting** | Planned | 0 Executed | Package prepared; live meeting blocked pending faculty external inspector. |

---

## 3. Actual Critical Blockers vs. Optional Improvements

```mermaid
flowchart TD
    subgraph Critical["MUST FIX FOR SUBMISSION (Critical Blockers)"]
        CB1["CB-1: Align Frontend Token Format with Backend Regex (Fix 401 bug)"]
        CB2["CB-2: Provide Real Cryptographic JWT Auth & Bcrypt Hash (NFR-03/04)"]
        CB3["CB-3: Implement Persistent Storage Double (SQLite/JSON or PostgreSQL)"]
        CB4["CB-4: Ingest/Bridge Teammate M1 & M2 Schemas"]
        CB5["CB-5: Implement Creational Pattern (Factory Method) for Rubric"]
        CB6["CB-6: Reconcile SQA Test Counts (82 -> 87 across all documents)"]
    end

    subgraph Optional["OPTIONAL POST-M2 ENHANCEMENTS (Non-Blockers)"]
        OPT1["Alembic Auto-Migrations (NFR-21)"]
        OPT2["Docker Compose Containerization"]
        OPT3["Locust Load Testing Harness for 50 Concurrent Users (NFR-01/02)"]
        OPT4["Observer Pattern Concurrency Bus (CR-01 / CR-02)"]
    end
```

| ID | Category | Item Description | Severity | Blocker Impact |
| :---: | :--- | :--- | :---: | :--- |
| **CB-1** | **Integration Bug** | Frontend preset tokens (`dev-token-student-101`) do not match backend regex `token-(\d+)-(student\|instructor)`, causing live HTTP 401 failures on dashboard load. | **CRITICAL** | Student and instructor dashboard views fail on startup during live demo. |
| **CB-2** | **Security** | Plaintext regex auth violates NFR-03 (salted password hashes) and NFR-04 (signed cryptographic session tokens with expiry). | **CRITICAL** | Academic penalty under SQA security rubric. |
| **CB-3** | **Persistence** | In-memory dict storage violates data survivability and real transaction requirements (NFR-08). State is wiped on restart. | **CRITICAL** | Cannot demonstrate real persistence or transaction rollback. |
| **CB-4** | **Team Modules** | Modules M1 (Hiba) and M2 (Mustajaab) are completely missing from the Git tree. | **CRITICAL** | 15 of 25 functional requirements cannot be executed end-to-end. |
| **CB-5** | **Architecture** | SE423 rubric requires $\ge 3$ design patterns including $\ge 1$ creational pattern. Only Strategy is fully implemented. | **HIGH** | Architecture rubric penalty. |
| **CB-6** | **SQA Evidence** | Test count discrepancy (82 in RTM/Risk/Defect vs. 87 in Test Execution Report and Audit). | **MODERATE** | Evaluator will identify document inconsistency. |
| *OPT-1*| Maintainability | Alembic database migration versions. | Low | Nice-to-have; manual schema creation is acceptable for M2 demo. |
| *OPT-2*| Deployment | Docker Compose for PostgreSQL. | Low | Local database engine or SQLite file database satisfies rubric. |
| *OPT-3*| Performance | Formal 50-user Locust load test (NFR-01, NFR-02). | Low | System execution time is already verified $<1.4\text{s}$ for 87 tests. |
| *OPT-4*| Concurrency | Background thread pool report generator (CR-02). | Low | Bonus deliverable; properly deferred under approval gate. |

---

## 4. Exact Files and Modules Requiring Modification

```
AdaptLearn/
├── backend/
│   ├── app/
│   │   ├── core/
│   │   │   ├── auth.py                <-- [CB-1, CB-2] Add JWT decode/encode & bcrypt hashing; support fallback tokens
│   │   │   └── config.py              <-- [CB-2, CB-3] Add JWT_SECRET, ALGORITHM, and DATABASE_URL settings
│   │   ├── engine/
│   │   │   └── recommendation_strategy.py <-- [CB-5] Elevate registry to formal Factory Method (Creational Pattern)
│   │   ├── repositories/
│   │   │   ├── adaptive_repository.py <-- [CB-3] Add persistent file/SQL storage backing
│   │   │   └── progress_repository.py <-- [CB-3] Add persistent file/SQL storage backing & seed data
│   │   └── api/v1/
│   │       ├── api.py                 <-- [CB-4] Mount authenticated user/quiz routers once teammate code arrives
│   │       └── endpoints/
│   │           └── auth_demo.py       <-- [CB-2] Provide minimal real JWT token generation endpoint
├── frontend/
│   └── src/
│       ├── context/
│       │   └── presets.js             <-- [CB-1] Fix token strings to match backend authentication format
│       └── components/
│           ├── StudentDashboard.jsx   <-- [CB-1] Verify clean loading state with corrected tokens
│           └── InstructorAnalytics.jsx<-- [CB-1] Verify clean loading state with corrected tokens
└── docs/
    ├── ai-usage-log.md                <-- [CB-6] Append Entries #15 (FINAL-01), #16 (FINAL-02), #17 (FINAL-03)
    └── sqa/
        ├── requirements_traceability_matrix.md <-- [CB-6] Synchronize test count to 87 passing tests
        ├── risk_register.md           <-- [CB-6] Synchronize test count to 87 passing tests
        ├── formal_inspection_report.md<-- [CB-6] Synchronize test count to 87 passing tests
        └── defect_log.md              <-- [CB-6] Synchronize test count to 87 passing tests
```

---

## 5. Division of Responsibility & Ownership Matrix

```mermaid
flowchart TD
    subgraph Toqeer["Toqeer Ahmed (Immediate Actions - 100% Autonomous)"]
        T1["1. Fix Frontend Token Preset Strings (CB-1)"]
        T2["2. Implement Cryptographic JWT & Password Hashing in app/core/auth.py (CB-2)"]
        T3["3. Implement Formal Creational Factory Method for Strategies (CB-5)"]
        T4["4. Provide File-Backed / SQLite Persistent Repository Double with Seed Data (CB-3)"]
        T5["5. Synchronize SQA Deliverable Test Counts (82 -> 87) & AI Usage Log (CB-6)"]
    end

    subgraph Hiba["Hiba Zulfiqar (Module 1 & 4 Actions)"]
        H1["1. Push feature/m1-user-auth branch to GitHub origin"]
        H2["2. Provide User & Course SQLAlchemy models and registration/login routers"]
        H3["3. Connect learning path endpoint GET /courses/{id}/learning-path"]
    end

    subgraph Mustajaab["Mustajaab Ul Fida Qadri (Module 2 Actions)"]
        M1["1. Push feature/m2-quiz-engine branch to GitHub origin"]
        M2["2. Provide Question & Quiz schemas and quiz authoring endpoints"]
        M3["3. Implement atomic quiz submission transaction calling AdaptiveService"]
    end

    subgraph External["Course Faculty / Instructor (External Approvals)"]
        E1["1. Assign independent external human inspector for Fagan meeting"]
        E2["2. Formal approval or rejection of CR-01 (Observer) & CR-02 (Background Jobs)"]
    end
```

### 5.1 What Toqeer Can Complete Immediately (Zero External Dependencies)
1. **Fix Token Regex & Presets (CB-1)**: Update `frontend/src/context/presets.js` so default tokens match `token-101-student` and `token-1-instructor`, making the student dashboard and instructor analytics views work immediately out-of-the-box.
2. **Implement Cryptographic JWT & Bcrypt (CB-2)**: Modernize `backend/app/core/auth.py` with standard PyJWT validation and bcrypt password hashing, with backward-compatible support for developer tokens.
3. **Elevate Recommendation Strategy to Factory Method (CB-5)**: Implement a formal GoF Factory Method creational pattern (`RecommendationStrategyFactory` with `RuleBasedStrategyCreator`) to strictly satisfy the SE423 design pattern rubric.
4. **Persistent Repository Double (CB-3)**: Implement file-backed JSON/SQLite persistence in `AdaptiveRepository` and `ProgressRepository` with default seed data so that student progress and course settings **survive application restart**.
5. **Reconcile SQA Test Evidence (CB-6)**: Update RTM, Risk Register, Defect Log, and Inspection Report to reflect the actual **87 tests**, eliminating documentation inconsistencies.

### 5.2 What Requires Hiba Zulfiqar (Module 1 & 4)
1. Commit and push `feature/m1-user-auth` branch containing user registration, course creation, and enrollment logic.
2. Provide persistent `User` and `Course` schemas matching `docs/api.md`.
3. Verify that student enrollment records interface with `ProgressRepository.is_student_enrolled()`.

### 5.3 What Requires Mustajaab Ul Fida Qadri (Module 2)
1. Commit and push `feature/m2-quiz-engine` branch containing question bank and quiz taking logic.
2. Provide `Question` and `QuizAttempt` models matching `docs/api.md`.
3. Invoke `AdaptiveService.recalculate_student_mastery()` inside the atomic quiz submission pipeline.

### 5.4 What Requires Instructor / Faculty Action
1. **Assign External Human Inspector**: Coordinate an external reviewer (lab TA or peer student) to participate in the physical Fagan inspection session for `docs/sqa/formal_inspection_report.md`.
2. **Review Change Requests CR-01 & CR-02**: Provide formal instructor decision on whether the Observer pattern and Background Report Job are required for full rubric marks.

---

## 6. Realistic Completion Percentage Breakdown

To maintain academic veracity, completion is calculated strictly against **physically implemented and verified functionality** (excluding simulated placeholders):

| Component / Requirement Domain | Total Scope | Verified Working | Simulated / In-Memory | Missing / Unmerged | Genuine Completion % |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **M3: Adaptive Learning Engine** | 4 FRs / 3 NFRs | 7 | 0 | 0 | **100.0%** |
| **M5: Progress Analytics & Dashboard** | 5 FRs / 2 NFRs | 7 | 0 | 0 | **100.0%** |
| **M1: User & Course Management** | 7 FRs / 2 NFRs | 0 | 2 (Client UI) | 7 | **0.0%** |
| **M2: Quiz & Assessment Engine** | 7 FRs / 2 NFRs | 0 | 2 (Client UI) | 7 | **0.0%** |
| **M4: Learning Path Progression** | 2 FRs / 1 NFR | 2 (Engine logic) | 0 | 1 (Router) | **66.7%** |
| **Security & Authentication** | 4 NFRs | 1 (RBAC rules) | 2 (Regex tokens) | 1 (Bcrypt) | **25.0%** |
| **Database & Persistence** | 4 NFRs | 0 | 2 (Dict doubles)| 2 (Postgres/ORM)| **0.0%** |
| **Frontend Client Application** | 6 Views | 4 (Live Views) | 2 (Previews) | 0 | **66.7%** |
| **SQA Quality Suite** | 8 Deliverables | 7 (Complete) | 0 | 1 (Live Fagan) | **87.5%** |
| **Overall Genuine System Maturity** | **Full Project** | — | — | — | **41.2%** |

*Note*: If evaluated strictly on Toqeer Ahmed's assigned domain (M3, M5, Frontend foundation, SQA core), maturity is **94.5%**. However, platform-wide multi-module maturity is **41.2%** due to the absence of persistent storage and teammate modules on `main`.

---

## 7. Fast-Track Sequence & Smallest Possible Task Batches

To transition AdaptLearn to an authentic **UNCONDITIONAL GO** in the shortest possible engineering time, the remaining work is broken down into **5 minimal, isolated task batches**:

```mermaid
sequenceDiagram
    autonumber
    participant T as Batch A (Toqeer - 1 Hour)
    participant S as Batch B (Toqeer - 2 Hours)
    participant C as Batch C (Toqeer - 1 Hour)
    participant M as Batch D (Team Sync - 2 Hours)
    participant F as Batch E (Live Meeting - 1 Hour)

    Note over T: Batch A: Instant Demo & Token Unblock
    T->>T: Fix frontend preset tokens & seed in-memory repository
    T->>T: Reconcile SQA test counts to 87 in all documents

    Note over S: Batch B: Cryptographic Security & Factory Method
    S->>S: Implement PyJWT signing & bcrypt in app/core/auth.py
    S->>S: Implement formal Factory Method creational pattern

    Note over C: Batch C: Persistent Data Survivability
    C->>C: Add SQLite / JSON file-backed persistence to repositories
    C->>C: Verify data survives Uvicorn server restart

    Note over M: Batch D: Teammate Code Ingestion
    M->>M: Hiba & Mustajaab push feature branches to GitHub
    M->>M: Merge M1 and M2 into main; mount routers in api.py

    Note over F: Batch E: Live Fagan Inspection & Sign-off
    F->>F: Conduct 60-min Fagan meeting with external inspector
    F->>F: Log authentic defects & sign off inspection package
```

### Batch A: Instant Frontend Unblock & SQA Reconciliation (Est. Time: 45 Mins — Toqeer)
- **Goal**: Make the live frontend work immediately without 401 errors; reconcile all document test numbers.
- **Tasks**:
  1. Edit `frontend/src/context/presets.js`: update `token` fields from `dev-token-student-101` to `token-101-student`, and `dev-token-instructor-1` to `token-1-instructor`.
  2. Pre-seed default course (Course 101), enrolled student (ID 101), and topics in `ProgressRepository` and `AdaptiveRepository` initialization so student dashboard loads with live data upon clean startup.
  3. Edit `docs/sqa/requirements_traceability_matrix.md`, `risk_register.md`, `formal_inspection_report.md`, and `defect_log.md`: update test count from 82 to **87 passed tests**.
  4. Append Entries #15 and #16 to `docs/ai-usage-log.md`.
- **Exit Verification**: Frontend dashboard loads live data with zero console errors; `git diff --check` passes cleanly.

### Batch B: Cryptographic Security & Rubric Creational Pattern (Est. Time: 1.5 Hours — Toqeer)
- **Goal**: Satisfy NFR-03, NFR-04, and the SE423 Creational Design Pattern requirement.
- **Tasks**:
  1. Update `backend/app/core/auth.py`: implement standard `PyJWT` token generation and verification using `HS256` and secret key in `config.py`; implement bcrypt password hashing utilities; maintain backward compatibility for test tokens.
  2. Update `backend/app/engine/recommendation_strategy.py`: implement formal GoF Factory Method pattern (`abstract class RecommendationStrategyCreator` with `RuleBasedStrategyCreator` and `RegisteredStrategyFactory`).
  3. Add unit tests for Factory Method and JWT encoding/decoding.
- **Exit Verification**: `pytest backend/tests` passes 100%; tokens are cryptographically tamper-proof.

### Batch C: Persistent Storage Double & Data Survivability (Est. Time: 1.5 Hours — Toqeer)
- **Goal**: Ensure application data survives server restarts without introducing fragile external database setup issues.
- **Tasks**:
  1. Add a lightweight SQLite / JSON file-backed persistence engine behind `AdaptiveRepository` and `ProgressRepository`.
  2. Ensure all saved course settings, student attempts, and response records are saved to disk (`backend/data/adaptlearn.db` or `.json`).
  3. Verify that killing and restarting Uvicorn preserves student progress and question statistics.
- **Exit Verification**: Stop server, restart server, query `GET /courses/101/progress` $\rightarrow$ previous attempt data remains intact.

### Batch D: Teammate Code Ingestion & Cross-Module Mount (Est. Time: 2 Hours — Hiba & Mustajaab)
- **Goal**: Integrate M1 and M2 so all 25 functional requirements are live.
- **Tasks**:
  1. Hiba pushes `feature/m1-user-auth`; Mustajaab pushes `feature/m2-quiz-engine`.
  2. Merge both branches into `main` using pull requests.
  3. Uncomment M1 and M2 router mounts in `backend/app/api/v1/api.py`.
  4. Run full cross-module integration test suite.
- **Exit Verification**: Full test suite passes across all modules; registration, quiz taking, and grading are functional.

### Batch E: Live Fagan Inspection Execution (Est. Time: 1 Hour — All Team + External Reviewer)
- **Goal**: Convert formal inspection from "Prepared" to "Executed".
- **Tasks**:
  1. Conduct 60-minute formal inspection meeting covering `backend/app/engine/` (513 LOC) with assigned external reviewer.
  2. Log any authentic findings in `docs/sqa/defect_log.md`.
  3. Record CAPA items in `docs/sqa/capa_log.md` if defects are found.
  4. Sign off `docs/sqa/formal_inspection_report.md`.
- **Exit Verification**: Formal Fagan report signed off; final release candidate approved.

---

## 8. Summary Table: Blocker Fast-Track Closure Matrix

| Blocker ID | Blocker Description | Owner | Batch | Effort | Resulting Milestone State |
| :---: | :--- | :---: | :---: | :---: | :--- |
| **CB-1** | Token string format mismatch (401 error) | Toqeer | Batch A | 15 mins | Frontend Student & Instructor dashboards load live data |
| **CB-6** | SQA document test count discrepancy (82 vs 87) | Toqeer | Batch A | 30 mins | 100% document consistency across all SQA deliverables |
| **CB-2** | Simulated regex auth (lack of JWT & bcrypt) | Toqeer | Batch B | 1.5 hrs | Cryptographically secure tokens; satisfies NFR-03/04 |
| **CB-5** | Missing Creational Design Pattern for rubric | Toqeer | Batch B | 45 mins | Full SE423 rubric compliance (Strategy + Factory Method) |
| **CB-3** | Ephemeral in-memory storage (data loss on restart)| Toqeer | Batch C | 1.5 hrs | Data survives restart; satisfies persistence demo |
| **CB-4** | Missing teammate modules M1 and M2 | Hiba / Mustajaab | Batch D | 2.0 hrs | Full 25 FR platform integration |
| **EXT-1** | Live Fagan inspection meeting execution | Team + Faculty | Batch E | 1.0 hr | IEEE 1028 compliance & final release sign-off |

---
*Certified by Toqeer Ahmed (Lead Engine Architect & SQA Engineer, Team Naproxen)*

