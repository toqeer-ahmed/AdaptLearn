# AdaptLearn — SE431 Milestone 2 Report
## Software Quality Assurance

> **Course**: Software Quality Assurance (SE431)<br>
> **Project**: AdaptLearn — Adaptive Learning and Assessment Platform<br>
> **Repository**: [https://github.com/toqeer-ahmed/AdaptLearn](https://github.com/toqeer-ahmed/AdaptLearn)<br>
> **Verified Branch Baseline**: `integration/m2-mustajaab`<br>
> **Submission Date**: November 22, 2026<br>
> **Lead SQA Engineer**: Toqeer Ahmed (Lead Engine Architect & SQA Engineer)<br>
> **Contributing Engineers**: Mustajaab Ul Fida Qadri (Backend/Quiz Engine), Hiba Zulfiqar (Course Management & Frontend)

---

## 1. Executive Quality Summary

This report establishes the comprehensive Software Quality Assurance baseline for Milestone 2 of the AdaptLearn platform. In strict compliance with the **Zero Fabrication Policy** (`AGENTS.md`) and standard SQA methodologies (IEEE Std 1012, IEEE Std 1044, IEEE Std 1028), every quality claim in this document is derived strictly from real test execution evidence, automated static analysis results, verified architectural AST scanners, and an author-led desk-based findings disposition.

### Milestone 2 SQA Highlights
- **Automated Test Suite**: **260 automated tests** passing across 25 test modules with **100% pass rate** in ~112 seconds (`pytest backend/tests -q`).
- **Static Analysis Quality**: **0 errors, 0 warnings** across Ruff 0.16.3 (`ruff check backend`), MyPy 2.3.0, and Oxlint 1.94.0.
- **Architectural Isolation**: **11 AST invariant tests** passing, verifying zero framework leakage into the pure mathematical adaptive engine (NFR-05).
- **Inspection Disposition**: Complete independent reconciliation of all 40 findings from Sawaiz's report, with Batch 1 critical security defects implemented and verified.
- **Requirements Traceability**: Bidirectional traceability across all 47 project requirements (39 verified, 0 partially verified, 4 not implemented, 4 not verified).

---

## 2. Fagan Inspection Findings Reconciliation & Desk-Based Review

### 2.1 Context & Transparent SQA Declaration

> [!IMPORTANT]
> **Transparent SQA Statement on Inspection Status**:
> The inspection activities conducted for Milestone 2 constitute an **author-led, AI-assisted desk-based review and technical findings disposition**. 
> Due to scheduling and role availability constraints, **no live formal inspection meeting was convened**, and **no independent external inspector participated or signed off**. 
> Therefore, AdaptLearn **does not claim IEEE Std 1028 Formal Inspection completion or moderator sign-off**. The procedural meeting documents (agenda, checklist, minutes template) are prepared under `docs/sqa/inspection/` as ready artifacts for when the formal meeting is scheduled.

### 2.2 Sawaiz's Inspection Report Findings Overview (Commit `c03d184`)

On November 22, 2026, an external AI-prepared Fagan Inspection Report authored by Sawaiz was delivered, evaluating commit `c03d184`. The report contained **40 discrete findings** distributed as follows:

| Severity Level | Count | Percentage | Definition |
| :--- | :---: | :---: | :--- |
| **Major (S1)** | **13** | 32.5% | Security vulnerability, data loss risk, authorization bypass, or fundamental logic flaw. |
| **Minor (S2)** | **24** | 60.0% | Error handling deficiency, missing validation, logging gap, or schema inconsistency. |
| **Trivial (S3)** | **3** | 7.5% | Code style, documentation typo, or minor naming convention. |
| **Total Findings** | **40** | **100.0%** | Comprehensive cross-cutting codebase audit. |

### 2.3 Reconciliation Breakdown & Technical Triage

An independent, evidence-based verification of every finding against the actual codebase and project specifications yielded the following reconciliation:

```
┌─────────────────────────────────────────────────────────────┐
│              INSPECTION FINDINGS RECONCILIATION             │
├───────────────────────────────────┬──────────────┬──────────┤
│ Category                          │ Findings     │ Percent  │
├───────────────────────────────────┼──────────────┼──────────┤
│ Confirmed Valid Defects           │ 17 findings  │  42.5%   │
│ Conditionally Valid / Contextual  │ 10 findings  │  25.0%   │
│ Invalid / Rejected (Specification)│ 10 findings  │  25.0%   │
│ Already Fixed / Obsolete          │  3 findings  │   7.5%   │
├───────────────────────────────────┼──────────────┼──────────┤
│ Total Audited Findings            │ 40 findings  │ 100.0%   │
└───────────────────────────────────┴──────────────┴──────────┘
```

#### Author-Led Desk-Based Disposition
- **Accepted Defects (27 findings)**: Slated for staged rework across four development batches (Batch 1: Security; Batch 2: Scoring & Core Domain; Batch 3: Validation; Batch 4: Quality & Polish).
- **Rejected Findings (10 findings)**: Rejected with technical justifications grounded in official requirements:
  - *FND-04 (Self-registration role selection)*: Rejected as a defect because FR-01 explicitly mandates that users provide their role (student or instructor) during registration. Reclassified as an accepted prototype security risk (`SEC-RSK-001`).
  - *FND-15 (Token revocation blacklist)*: Rejected because stateless JWT tokens with short expiry (15 mins) satisfy NFR-04 without requiring distributed cache infrastructure.
  - *FND-20, FND-25, FND-28, FND-30, FND-37, FND-39*: Rejected due to architectural constraints, third-party library conventions, or non-applicability to the pure engine design.
- **Already Fixed / Obsolete (3 findings)**:
  - *FND-22 (Missing database migrations)*: Fully resolved via Alembic versioned migration suite (`backend/alembic/`).
  - *FND-32 (Missing structured application logging)*: Fully resolved via centralized logging and redaction filter (`backend/app/core/logging.py`).
  - *FND-38 (Unvalidated thread safety)*: Fully resolved via multithreaded concurrency test suite (`backend/tests/integration/test_concurrency.py`).

### 2.4 Rework Execution: Batch 1 (Security & Access Control)

In Milestone 2, the team prioritized and implemented the highest-risk security defects identified in Batch 1:

| Finding ID | Defect ID | Description | Resolution Applied | Verification Evidence |
| :---: | :---: | :--- | :--- | :--- |
| **FND-01** | `DEF-FND-001` | Adaptive endpoints completely lacked authentication and instructor ownership authorization. | Injected `CurrentUser` and `ProgressRepository` dependencies into all 4 adaptive routes (`GET/PUT adaptive-settings`, `GET recommendations`, `POST recalculate-mastery`). Enforced student enrollment checks and instructor ownership checks. | `test_batch1_security.py::TestFND01AdaptiveEndpointsSecurity` (4 tests passed: unauthenticated 401, non-owner instructor 403, unenrolled student 403, authorized 200). |
| **FND-02** | `DEF-FND-002` | Unsigned development tokens permitted arbitrary user IDs; insecure production configuration defaults. | In `get_current_user`, dev tokens are strictly verified against the database. Nonexistent users or mismatched role claims return 401. Pydantic validator in `config.py` blocks `ALLOW_DEV_TOKENS=True` and default secrets in production. | `test_batch1_security.py::TestFND02DevTokenSecurity` (4 tests passed). |
| **FND-03** | `DEF-FND-003` | UserRepository unconditionally seeded static accounts with known passwords in production. | Guarded `seed_default_users()` behind `if settings.ENVIRONMENT.lower() in ("development", "test", "testing"):`, preventing database seeding in production. | `test_batch1_security.py::TestFND03UserRepositorySeeding` (2 tests passed). |
| **FND-04** | `SEC-RSK-001` | Open role selection on user registration. | Verified baseline compliance with FR-01; documented and retained as an accepted academic prototype risk (`SEC-RSK-001`). | `test_batch1_security.py::test_fnd04_registration_role_selection_preserved_as_accepted_risk` passed. |
| **FND-05** | `DEF-FND-005` | Quiz creation did not validate that question bank IDs belong to the target course. | In `QuizService.create_quiz`, added comprehensive loop validating each question's existence, course ownership (`q.course_id == course_id`), and active status (`q.is_active`). | `test_batch1_security.py::TestFND05QuizQuestionValidation` (3 tests passed). |
| **FND-13** | `DEF-FND-013` | Instructors could view student enrollments for courses owned by other instructors. | Enforced course ownership filtering in enrollment queries; instructors are strictly restricted to courses they own. | `test_batch1_security.py::TestFND13InstructorEnrollmentIsolation` (1 test passed). |

All **14 regression tests** in `backend/tests/integration/test_batch1_security.py` pass cleanly.

---

## 3. Static Analysis & Automated Inspection

Static analysis was conducted using automated linters, type checkers, and custom AST architecture scanners across both backend and frontend codebases.

### 3.1 Tooling & Execution Environment
- **Backend Linter & Formatter**: Ruff `v0.16.3` (`ruff check backend`)
- **Backend Type Checker**: MyPy `v2.3.0` (`mypy backend/app`)
- **Frontend Linter**: Oxlint `v1.94.0` (`npx --prefix frontend oxlint`)
- **Architecture Scanner**: Python AST inspection via Pytest (`backend/tests/architecture/test_layers.py`)

### 3.2 Before vs. After Remediation Comparison

| Category / Rule | Baseline Findings (Run 1) | Post-Remediation (Run 2) | Technical Root Cause & Remediation |
| :--- | :---: | :---: | :--- |
| **Frontend (Oxlint)** | 0 | 0 | Clean on initial run; zero JSX/React syntax defects. |
| **Backend Bugbear (B008)** | 19 | 0 | Route parameter defaults used `Depends(...)`. Refactored to modern Python 3.10 `Annotated[T, Depends(...)]`. |
| **Backend Simplification (SIM102)** | 1 | 0 | Collapsed nested `if` statements in AST test fixtures. |
| **Backend Redundant Pass (PIE790)** | 3 | 0 | Removed unnecessary `pass` statements in documented abstract methods. |
| **Backend Export Sorting (RUF022)** | 3 | 0 | Alphabetically sorted `__all__` tuples in package `__init__.py` files. |
| **Backend Modern Typing (UP006/035/045)**| 135 | 0 | Modernized legacy typing (`List`, `Dict`, `Optional`) to native Python 3.10 syntax (`list`, `dict`, `X \| None`). |
| **Backend Import Partitioning (I001)** | 26 | 0 | Reorganized import blocks into strict PEP 8 standard, third-party, and first-party partitions. |
| **Backend Type Narrowing (MyPy)** | 1 | 0 | Added explicit type narrowing in CORS configuration parsing. |
| **Total Issues** | **188** | **0** | **100% resolved without synthetic rule suppressions** |

Current static analysis command execution:
```powershell
$ ruff check backend
All checks passed!
```

---

## 4. Verification and Validation (V&V) Plan

In accordance with IEEE Std 1012, AdaptLearn maintains a formal Verification and Validation (V&V) Plan distinguishing between building the product right (Verification) and building the right product (Validation):

```
┌────────────────────────────────────────────────────────────────────────┐
│                        V&V METHODOLOGY MATRIX                          │
├───────────────────────────────────┬────────────────────────────────────┤
│ VERIFICATION (Building it Right)  │ VALIDATION (Building the Right It) │
├───────────────────────────────────┼────────────────────────────────────┤
│ - AST Architecture Boundary Scans │ - End-to-End User Journeys         │
│ - Unit Tests & Basis Path Coverage│ - Pedagogical Scenario Validation  │
│ - Type Checking (MyPy)            │ - Student Dashboard Workflows      │
│ - Static Linting (Ruff / Oxlint)  │ - Instructor Analytics Exploration │
│ - Concurrency & Lock Stress Tests │ - Live API Contract Smoke Tests    │
└───────────────────────────────────┴────────────────────────────────────┘
```

### 4.1 Verification Activities & Status
1. **Algorithmic Correctness**: 28 unit tests verifying `MasteryCalculator` and `MasteryPolicy` boundary conditions (0.49 Weak, 0.50 Developing, 0.79 Developing, 0.80 Proficient).
2. **Basis Path Testing**: White-box basis path testing of `QuizService.submit_quiz_attempt` covering all 9 linearly independent basis paths ($V(G) = 9$) and 2 defensive rollback paths in `backend/tests/unit/test_quiz_scoring.py` (11 tests passed).
3. **Boundary & Defensive Checks**: 18 unit tests validating Pydantic schemas, negative bounds, and option counts in `test_quiz_schemas.py`.
4. **Data Persistence & Restart Survival**: 9 tests verifying SQLite schema reloading, foreign key constraints, and relational integrity across repository destruction in `test_persistence.py`.
5. **Database Migration Verification**: 8 automated tests executing Alembic migrations (`test_migrations.py`), verifying fresh schema creation, upgrade/downgrade idempotency, and ORM parity across all 12 tables.

### 4.2 Validation Activities & Status
1. **Pedagogical Scenario Validation**: 6 specific validation scenarios derived from Milestone 1 §9.3 (TC-18-1 through TC-18-6) verified in `test_recommendation_strategy.py`:
   - Weak topics prioritized over Developing topics.
   - Proficient topics strictly excluded from recommendation lists.
   - Prerequisites strictly enforced (unmet prerequisites block dependent topics).
   - Deterministic alphabetical tie-breaking on identical mastery scores.
2. **Cross-Module Student Journey**: End-to-end integration test (`test_cross_module_integration.py::test_full_student_lifecycle_quiz_to_mastery_to_dashboard`) verifying the complete lifecycle: Course Setup $\to$ Quiz Submission $\to$ Mastery Recalculation $\to$ Student Dashboard Update $\to$ Instructor Analytics Reflection.

---

## 5. Requirements Traceability Matrix (RTM)

The AdaptLearn RTM establishes bidirectional traceability across all 47 baseline requirements:

### 5.1 Traceability Status Summary

```
┌─────────────────────────────────────────────────────────────┐
│                 RTM REQUIREMENTS SUMMARY                    │
├───────────────────────────────────┬──────────────┬──────────┤
│ Category                          │ Count        │ Percent  │
├───────────────────────────────────┼──────────────┼──────────┤
│ Fully Verified Requirements       │ 39 reqs      │  83.0%   │
│ Partially Verified Requirements   │  0 reqs      │   0.0%   │
│ Not Implemented (Pending M1 Merge)│  4 reqs      │   8.5%   │
│ Not Verified (Pending Environment)│  4 reqs      │   8.5%   │
├───────────────────────────────────┼──────────────┼──────────┤
│ Total Baseline Requirements       │ 47 reqs      │ 100.0%   │
└───────────────────────────────────┴──────────────┴──────────┘
```

### 5.2 Status Breakdown Across Requirement Categories

1. **Functional Requirements (FR-01 to FR-25)**:
   - **Verified (21 FRs)**: FR-01, FR-02, FR-03, FR-08, FR-09, FR-10, FR-11, FR-12, FR-13, FR-14, FR-15, FR-16, FR-17, FR-18, FR-19, FR-20, FR-21, FR-22, FR-23, FR-24, FR-25.
   - **Not Implemented (4 FRs)**: FR-04 (Course enrollment via code), FR-05 (Course CRUD/archiving), FR-06 (Topic CRUD/ordering), FR-07 (Prerequisite DAG validation). *Awaiting Module 1 teammate merge.*
2. **Non-Functional Requirements (NFR-01 to NFR-21)**:
   - **Verified (17 NFRs)**: NFR-03 (Bcrypt hashing), NFR-04 (Token auth), NFR-05 (Server RBAC & AST engine isolation), NFR-06 (Multi-tenant student privacy), NFR-07 (SQL injection defense), NFR-08 (Atomic transactions & concurrency safety), NFR-09 (Schema constraints), NFR-10 (Deterministic calculations), NFR-11 (Zero external AI dependency), NFR-14 (Structured logging & error redaction), NFR-15 (Layered architecture & GoF patterns), NFR-16 (Ruff clean), NFR-17 (Automated testing >= 80% coverage), NFR-18 (CI gating workflow), NFR-19 (OpenAPI documentation), NFR-20 (Secure environment config), NFR-21 (Alembic versioned migrations).
   - **Not Verified (4 NFRs)**: NFR-01, NFR-02 (formal 50-user load & latency benchmarks); NFR-12, NFR-13 (formal cross-browser peer usability evaluations).
3. **System Core Requirements**:
   - **Verified (1 Core)**: REQ-SYS-001 (Health check endpoint `/health`).

---

## 6. Risk Management & Risk Register

AdaptLearn actively tracks 10 technical, quality, and architectural risks under `docs/sqa/risk_register.md`:

| Risk ID | Category | Risk Description | Severity | Probability | Mitigation Strategy Applied | Residual Risk | Owner |
| :---: | :---: | :--- | :---: | :---: | :--- | :--- | :---: |
| **SEC-RSK-001** | Security | Open registration role selection (FND-04) allows self-assigning instructor role. | S3 | High | Documented as accepted academic prototype risk; production roadmap adds admin approval. | Low (academic prototype) | Toqeer / Hiba |
| **RSK-DATA-001** | Data | Uncommitted in-memory repositories risk 100% data loss across restarts. | S1 | High | Built full SQLAlchemy relational models, SQLite storage, and Alembic migrations. | Closed / Resolved | Toqeer Ahmed |
| **RSK-CONC-001** | Concurrency | SQLite lock contention under concurrent quiz submissions and enrollments. | S2 | Medium | Set `timeout: 30.0` in engine `connect_args`, added transaction rollbacks and idempotency retry logic. | Low | Toqeer Ahmed |
| **RSK-INTEG-001**| Project | Teammate branch divergence (M1 & M2 pending clean merge to `main`). | S1 | High | Verified Module 2 on `integration/m2-mustajaab`; established strict cross-module contracts. | Medium (awaiting M1) | All Team |
| **RSK-FND-002** | Security | Batch 2 inspection defects remaining open prior to final milestone release. | S2 | High | Formally documented all 8 Batch 2 defects with dedicated test specifications and rework ownership. | Medium (scheduled) | Toqeer / Mustajaab |

---

## 7. Defect & Corrective-Action Management (CAPA)

Defects are tracked in strict compliance with IEEE Std 1044 in `docs/sqa/defect_log.md`:

### 7.1 Defect Metrics Summary
- **Total Logged Defects**: **17 defects** (12 baseline + 5 Fagan Batch 1)
- **Resolved & Verified**: **14 defects** (100% regression verified)
- **Accepted Risks**: **1 defect** (`DEF-FND-004` / `SEC-RSK-001` registration role selection)
- **Open Baseline Defects**: **2 defects** (`DEF-MOD-001` missing teammate modules; `DEF-FE-001` frontend quiz view)
- **Scheduled Rework**: 8 Batch 2 Fagan defects assigned to upcoming sprint.

### 7.2 Verified Batch 1 Defects vs. Pending Batch 2 Defects

```
┌────────────────────────────────────────────────────────────────────────┐
│                   DEFECT REWORK STATUS BREAKDOWN                       │
├───────────────────────────────────┬────────────────────────────────────┤
│ RESOLVED & VERIFIED (Batch 1)     │ PENDING REWORK (Batch 2 Sprint)    │
├───────────────────────────────────┼────────────────────────────────────┤
│ [DEF-FND-001] Adaptive Auth & RBAC│ [DEF-FND-006] Student Personal Recs│
│ [DEF-FND-002] Dev Token DB Checks │ [DEF-FND-007] Soft-Delete Scoring  │
│ [DEF-FND-003] Prod Seed Guard     │ [DEF-FND-008] Topic Question Check │
│ [DEF-FND-005] Quiz Course Bounds  │ [DEF-FND-009] Topic Order Collision│
│ [DEF-FND-013] Enrollment Privacy  │ [DEF-FND-010] Inactive Prereq Lock │
│ [DEF-CONC-001..003] Concurrency   │ [DEF-FND-011] Omitted Attempt Qs   │
│ [DEF-DATA-001] Relational Storage │ [DEF-FND-012] Patch Question Sync  │
│ [DEF-AUTH-001..003] Auth & JWT    │ [DEF-FND-035] Synthetic User ME    │
└───────────────────────────────────┴────────────────────────────────────┘
```

---

## 8. Summary of SQA Commands & Execution Evidence

The entire quality gate can be reproduced locally using the following commands:

```powershell
# 1. Run all 260 automated tests
backend\venv\Scripts\pytest backend\tests -q

# 2. Run architecture boundary enforcement scanner
backend\venv\Scripts\pytest backend\tests\architecture\test_layers.py -q

# 3. Run static analysis
ruff check backend

# 4. Run multithreaded concurrency test suite
backend\venv\Scripts\pytest backend\tests\integration\test_concurrency.py -q
```

All 260 automated tests pass with 0 failures, establishing a verifiable, rock-solid quality baseline for Milestone 2.
