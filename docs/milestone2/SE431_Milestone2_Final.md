# AdaptLearn — SE431 Milestone 2 Final Report
## Software Quality Assurance

- **Course:** Software Quality Assurance (SE431)
- **Project:** AdaptLearn — Adaptive Learning and Assessment Platform
- **Repository:** https://github.com/toqeer-ahmed/AdaptLearn
- **Verified Branch Baseline:** `integration/m2-mustajaab` (HEAD `ca4887c` + uncommitted Milestone 2 hardening)
- **Submission Date:** December 7, 2026
- **Lead SQA Engineer:** Toqeer Ahmed
- **Contributing Engineers:** Mustajaab Ul Fida Qadri, Hiba Zulfiqar

---

## 1. SQA Objectives, Scope, and Quality Approach

This report documents the Software Quality Assurance (SQA) baseline for AdaptLearn Milestone 2, aligned with IEEE Std 1012 (V&V), IEEE Std 1044 (Defect Classification), and IEEE Std 1028 (Reviews & Audits). Every claim is categorized by verification provenance:
- **Verified by running a command:** `pytest backend\tests -q` (260 passed, 11 warnings in 137.07s), `ruff check backend` (All checks passed!), `npx --prefix frontend oxlint` (0 warnings, 0 errors).
- **Verified by inspecting source code:** Direct inspection of `backend/app/`, `backend/alembic/`, and `docs/sqa/`.
- **Reported in existing documentation:** `mypy backend/app` (0 issues) and coverage metrics (`>=80%` overall, `100%` engine) recorded in `docs/sqa/static_analysis_report.md` and `docs/sqa/requirements_traceability_matrix.md`, not re-run in this session.
- **Not verified / Pending:** NFR-01/02 load benchmarks, NFR-12/13 cross-browser usability tests, and formal live Fagan inspection meeting.

---

## 2. Desk-Based Inspection Review & Findings Reconciliation

### 2.1 Honest Disclosure on Inspection Process
> **Important Transparency Statement:**
> On November 22, 2026, an AI-prepared inspection report by **Sawaiz** evaluated commit `c03d184` and reported **40 findings** (13 Major S1, 24 Minor S2, 3 Trivial S3). The subsequent review conducted by **Toqeer Ahmed** was an **author-led, desk-based inspection audit and findings reconciliation** (`docs/sqa/fagan_findings_reconciliation.md`).
> **No formal Fagan inspection meeting was conducted, and no independent external inspector participated, voted, or signed off.** Prepared templates under `docs/sqa/inspection/` are procedural artifacts only and are not presented as evidence of a completed IEEE 1028 committee meeting.

### 2.2 Reconciliation Summary (All 40 Findings Audited)
- **Confirmed Valid Defects:** **34 findings**
- **Already Fixed on `integration/m2-mustajaab`:** **3 findings** (`FND-22`, `FND-32`, `FND-38`)
- **Partially Confirmed / Needs Clean-up:** **1 finding** (`FND-23`)
- **Requires Requirement / Faculty Clarification:** **2 findings** (`FND-04`, `FND-16`)
- **Rejected / Not Reproducible:** **0 findings**

### 2.3 Complete 40-Finding Disposition Table

| ID | Sev | Area | Summary | Reconciliation Status | Current Disposition |
| :--- | :---: | :--- | :--- | :--- | :--- |
| **FND-01** | S1 | SEC | Adaptive endpoints lack auth & ownership checks | Confirmed | **Fixed & Verified** (Batch 1, `test_batch1_security.py`) |
| **FND-02** | S1 | SEC | Dev tokens accept unknown IDs; default JWT secret | Confirmed | **Fixed & Verified** (Batch 1, `test_batch1_security.py`) |
| **FND-03** | S1 | SEC | `UserRepository` seeds demo users unconditionally | Confirmed | **Fixed & Verified** (Batch 1, `test_batch1_security.py`) |
| **FND-04** | S1 | SEC | Open registration allows `role: instructor` | Requires Clarification | **Accepted Risk (`SEC-RSK-001`)** per FR-01; verified intact |
| **FND-05** | S1 | SEC | `create_quiz` omits question course/active checks | Confirmed | **Fixed & Verified** (Batch 1, `test_batch1_security.py`) |
| **FND-06** | S2 | LOG | `get_recommendations` ignores `student_id` | Confirmed | **Open — Scheduled for Batch 2** |
| **FND-07** | S2 | DAT | Quiz score denominator counts soft-deleted questions | Confirmed | **Open — Scheduled for Batch 2** |
| **FND-08** | S2 | LOG | `has_quiz_questions` queries wrong table | Confirmed | **Open — Scheduled for Batch 2** |
| **FND-09** | S2 | BND | `TopicCreate.order_index` defaults to 0 (500 error) | Confirmed | **Open — Scheduled for Batch 2** |
| **FND-10** | S2 | LOG | Inactive prerequisite handling mismatch (M3 vs M4) | Confirmed | **Open — Scheduled for Batch 4** |
| **FND-11** | S2 | LOG | Omitted questions & idempotency key ignored | Confirmed | **Open — Scheduled for Batch 2** |
| **FND-12** | S2 | BND | `QuestionUpdate` validator desynchronizes options/index | Confirmed | **Open — Scheduled for Batch 2** |
| **FND-13** | S1 | SEC | `get_student_enrollments` leaks foreign enrollments | Confirmed | **Fixed & Verified** (Batch 1, `test_batch1_security.py`) |
| **FND-14** | S2 | SEC | `GET /courses?is_archived=true` unauthenticated | Confirmed | **Open — Scheduled for Batch 4** |
| **FND-15** | S2 | SEC | `GET /topics/{id}` bypasses archived/enrollment check | Confirmed | **Open — Scheduled for Batch 4** |
| **FND-16** | S2 | LOG | `enroll_student` bypasses `course_code` if omitted | Requires Clarification | **Deferred — Requires Clarification** |
| **FND-17** | S2 | LOG | Email uniqueness & `max(id)+1` race in registration | Confirmed | **Open — Scheduled for Batch 3** |
| **FND-18** | S2 | LOG | `get_course_by_code` uses `ilike` (`_` wildcard) | Confirmed | **Open — Scheduled for Batch 4** |
| **FND-19** | S2 | SEC | Raw 500 text / 422 password echo in validation | Confirmed | **Open — Scheduled for Batch 4** |
| **FND-20** | S2 | SEC | Login skips bcrypt on unknown email (timing side-channel) | Confirmed | **Open — Scheduled for Batch 4** |
| **FND-21** | S2 | LOG | Practice quizzes saved as public `is_published=True` | Confirmed | **Open — Scheduled for Batch 4** |
| **FND-22** | S2 | INT | `client.js` `question_count` body vs query param | Already Fixed | **Already Fixed** on `integration/m2-mustajaab` |
| **FND-23** | S2 | SEC | `client.js` fallback dev token string | Partially Confirmed | **Requires Verification / Cleanup** before prod |
| **FND-24** | S2 | DOC | Rationale text hardcodes `"score < 0.50"` | Confirmed | **Open — Scheduled for Batch 4** |
| **FND-25** | S2 | DAT | Window size default mismatch (5 vs 10) | Confirmed | **Open — Scheduled for Batch 4** |
| **FND-26** | S2 | DAT | Attempt review reads live `QuestionModel` | Confirmed | **Open — Scheduled for Batch 4** |
| **FND-27** | S2 | DAT | Question stats read-modify-write race | Confirmed | **Open — Scheduled for Batch 4** |
| **FND-28** | S2 | ARC | Legacy `course_topics` / `course_owners` tables | Confirmed | **Open — Scheduled for Batch 3** |
| **FND-29** | S2 | ARC | Routers inject repositories directly | Confirmed | **Open — Scheduled for Batch 3** |
| **FND-30** | S2 | ARC | N+1 query patterns in course/quiz/analytics | Confirmed | **Open — Scheduled for Batch 3** |
| **FND-31** | S2 | DAT | SQLite `PRAGMA foreign_keys = ON` not enabled | Confirmed | **Open — Scheduled for Batch 3** |
| **FND-32** | S2 | ARC | Missing Alembic migrations (`create_all()` only) | Already Fixed | **Already Fixed** (`backend/alembic/`, 8 tests) |
| **FND-33** | S2 | DAT | Integration tests bind to `./adaptlearn.db` | Confirmed | **Open — Scheduled for Batch 3** |
| **FND-34** | S2 | LOG | Roster hardcodes `f"Student {s_id}"` | Confirmed | **Open — Scheduled for Batch 4** |
| **FND-35** | S1 | SEC | `/auth/me` creates synthetic user for missing ID | Confirmed | **Open — Scheduled for Batch 1/2** |
| **FND-36** | S2 | ARC | CI lacks ruff/oxlint/cov; unpinned `requirements.txt` | Confirmed | **Open — Scheduled for Batch 4** |
| **FND-37** | S2 | ARC | High cyclomatic complexity (`C901 > 10`) | Confirmed | **Open — Scheduled for Batch 4** |
| **FND-38** | S3 | DOC | Stale counts / untracked `docs/requirements.md` | Already Fixed | **Partially Fixed** (reconciled in SQA docs) |
| **FND-39** | S3 | DOC | Deprecated `HTTP_422_UNPROCESSABLE_ENTITY` | Confirmed | **Open — Scheduled for Batch 4** |
| **FND-40** | S3 | DOC | Unused schemas & magic fallback defaults | Confirmed | **Open — Scheduled for Batch 4** |

---

## 3. Static Analysis & Code-Quality Evidence

| Tool | Version | Command Executed | Current Result | Provenance |
| :--- | :--- | :--- | :--- | :--- |
| **Ruff** | `0.16.3` | `ruff check backend` | **0 errors, 0 warnings** (`All checks passed!`) | **Verified by running** |
| **Oxlint** | `1.94.0` | `npx --prefix frontend oxlint` | **0 warnings, 0 errors** (16 files, 176ms) | **Verified by running** |
| **AST Scanner** | Python AST | `pytest backend\tests\architecture\test_layers.py -q` | **11/11 passed** (0 prohibited imports in `app/engine/`) | **Verified by running** |
| **MyPy** | `2.3.0` | `mypy backend/app` | **0 issues** (1 baseline `return-value` fixed) | **Reported in `static_analysis_report.md`** |

*Baseline vs. Post-Remediation (from `docs/sqa/static_analysis_report.md`):* 188 baseline Ruff/MyPy findings (including 19 `B008`, 135 `UP006/035/045`, 26 `I001`, 3 `PIE790`, 3 `RUF022`, 1 `SIM102`, 1 MyPy) were resolved to 0.

---

## 4. Verification & Validation (V&V) Strategy & Test Execution

### 4.1 Verification vs. Validation
- **Verification (Building the system right):** AST layer isolation (`test_layers.py`), unit tests for `MasteryCalculator` (16) and `MasteryPolicy` (12), white-box basis path testing for `QuizService.submit_quiz_attempt` ($V(G)=9$, 11 tests in `test_quiz_scoring.py`), Pydantic boundary tests (`test_quiz_schemas.py`, 18 tests), Alembic migration tests (8), logging/redaction tests (12), and `ThreadPoolExecutor` concurrency tests (5).
- **Validation (Building the right system):** Pedagogical scenario tests TC-18-1..TC-18-6 (`test_recommendation_strategy.py`), end-to-end quiz-to-mastery-to-dashboard lifecycle (`test_cross_module_integration.py`), and Batch 1 security integration tests (`test_batch1_security.py`, 14 tests).

### 4.2 Observed Test Execution Result
- **Command:** `backend\venv\Scripts\pytest backend\tests -q`
- **Outcome:** **260 passed, 11 warnings in 137.07s (0:02:17)** across 25 test modules.

---

## 5. Requirements Traceability Matrix (RTM) Summary

From `docs/sqa/requirements_traceability_matrix.md` (47 total baseline requirements: 25 FR, 21 NFR, 1 Core):
- **Verified (39 / 83.0%):**
  - **21 FRs:** FR-01..03, FR-08..25
  - **17 NFRs:** NFR-03..11, NFR-14..21
  - **1 Core:** REQ-SYS-001 (`/health`)
- **Not Implemented (4 / 8.5%):** FR-04, FR-05, FR-06, FR-07 (Module 1 course/topic management awaiting final teammate merge to `main`).
- **Not Verified (4 / 8.5%):** NFR-01, NFR-02 (load/latency benchmarks in production container), NFR-12, NFR-13 (cross-browser peer usability evaluation).

---

## 6. Risk Management & Defect / CAPA Tracking

### 6.1 Risk Register Summary (`docs/sqa/risk_register.md`)
10 risks are tracked (`RSK-001` through `RSK-010`). Nine are **Mitigated** (including SQLite lock contention `RSK-008`, Alembic baseline `RSK-009`, and check-then-insert races `RSK-010`). `RSK-004` (scope creep) remains **Open** and monitored. Additionally, `SEC-RSK-001` (`FND-04` open instructor self-registration) is tracked as an **Accepted Risk** for the academic prototype.

### 6.2 Defect & CAPA Summary (`docs/sqa/defect_log.md`)
- **Total Logged in Defect Log:** 17 defects (12 baseline + 5 Fagan Batch 1).
- **Resolved & Verified:** 14 (`DEF-AUTH-001..003`, `DEF-DATA-001`, `DEF-ARCH-001`, `DEF-DOC-001`, `DEF-CI-001`, `DEF-CONC-001..003`, `DEF-FND-001`, `DEF-FND-002`, `DEF-FND-003`, `DEF-FND-005`, `DEF-FND-013`).
- **Accepted Risk:** 1 (`DEF-FND-004` / `SEC-RSK-001`).
- **Open Baseline Defects:** 2 (`DEF-MOD-001` M1 merge pending, `DEF-FE-001` frontend assessment preview mode).
- **Pending Inspection Rework:** Batch 2–4 defects (`FND-06`..`FND-12`, `FND-14`..`FND-21`, `FND-24`..`FND-31`, `FND-33`..`FND-37`, `FND-39`, `FND-40`) remain open and scheduled for subsequent sprints.

---

## 7. Quality Limitations & Conclusions

AdaptLearn demonstrates strong backend engineering quality with 260/260 passing tests, clean Ruff/Oxlint static analysis, verified concurrency safety, and Batch 1 security remediation. However, the system is **not production-ready**: Module 1 requires final merge synchronization, Batch 2–4 inspection defects remain open, formal load/usability tests (NFR-01, 02, 12, 13) are unexecuted, and no formal IEEE 1028 inspection meeting has been held.
