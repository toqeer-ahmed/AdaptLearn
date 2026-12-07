# AdaptLearn Software Quality Assurance Plan (SQAP)

> **Standard**: IEEE Std 730-2014 (clause structure)
> **Course**: SE431 Software Quality Assurance, Milestone 3
> **Project**: AdaptLearn, repository https://github.com/toqeer-ahmed/AdaptLearn
> **Date of evidence**: 7 December 2026
> **Version**: 1.0 (Milestone 3 submission, 7 Dec 2026). Items marked **Open** are known gaps, disclosed rather than hidden.
> **Approval**: Approved by Toqeer Ahmed (team lead and SQA lead) on 7 Dec 2026, for the final build on `main`. No separate GitHub review approvals were recorded, because branch protection does not require them (section 7).

---

## 1. Purpose and Scope

### 1.1 Purpose
This plan defines how the team verifies and validates AdaptLearn against its requirements baseline (`docs/requirements.md`: FR-01 to FR-25, NFR-01 to NFR-21) and its architecture (`docs/architecture_overview.md`), and how defects are detected, recorded and corrected. It evolves the SQAP outline in Section 8 of the Milestone 1 report, which stated that no code existed and no quality activity had been performed. Appendix A maps every M1 subsection to this plan.

### 1.2 System described
AdaptLearn is an adaptive education platform. The backend is FastAPI 0.162.5 on Python 3.10+, using SQLAlchemy 2 with SQLite and Alembic migrations. The frontend is React 19 with Vite 8. The adaptive engine (`backend/app/engine/`) is pure Python.

| Module | Scope | Owner |
| :--- | :--- | :--- |
| M1 | User and course management, authentication, RBAC | Hiba Zulfiqar |
| M2 | Question bank, quizzes, submission and grading | Mustajaab Ul Fida Qadri |
| M3 | Mastery calculation, mastery policy, adaptive settings | Toqeer Ahmed |
| M4 | Recommendation strategy, prerequisite-aware learning paths | Hiba Zulfiqar |
| M5 | Student progress dashboard, instructor analytics | Toqeer Ahmed |

### 1.3 In scope
All five modules, the frontend, the Alembic schema, the automated tests, the CI workflow, and the SQA records in `docs/sqa/`. The integrated baseline is `main` after PR #1 to PR #5. PR #5 integrated the M2 hardening branch with `main` and added the Alembic migration `64efac80ab14`. Verified results after PR #5: 429 tests passed, 94% line coverage over `backend/app`, and both CI jobs passed. Final verified results on `2bea4a9` (after PRs #7 to #10): 489 tests passed, 95% line coverage (2,984 statements). The final baseline is `main` after PRs #1 to #11.

### 1.4 Out of scope
Production deployment; PostgreSQL operation (the design allows it, but it is not tested, see 6.3); external AI services (none are used, NFR-11); external identity providers.

---

## 2. Definitions and Acronyms

| Term | Meaning |
| :--- | :--- |
| SQA / V&V | Software quality assurance / verification and validation |
| FR / NFR | Functional / non-functional requirement (`docs/requirements.md`) |
| RTM | Requirements traceability matrix |
| CAPA | Corrective and preventive action |
| CR | Change request (`docs/decisions.md`, `docs/sqa/change_request_log.md`) |
| PR / CI | Pull request / continuous integration (GitHub Actions) |
| S1 to S4 | Defect severity: Critical, Major, Moderate, Minor (IEEE Std 1044 scheme in `docs/sqa/defect_log.md`) |
| GQM | Goal-Question-Metric measurement approach |
| EP / BVA | Equivalence partitioning / boundary value analysis |
| V(G) | McCabe cyclomatic complexity (limit 10, Ruff C90) |
| AST | Abstract syntax tree (used by the architecture test) |

---

## 3. Reference Documents

Links are relative to `docs/sqa/`.

| Document | Path | Role in QA |
| :--- | :--- | :--- |
| Requirements baseline | [requirements.md](../requirements.md) | Oracle for every verification activity; source of FR and NFR IDs |
| Architecture overview | [architecture_overview.md](../architecture_overview.md) | Layer rules tested by the AST architecture suite |
| Decisions (ADR) | [decisions.md](../decisions.md) | Status of D1 to D7, CR-01, CR-02; Proposed items remain open |
| V&V plan | [verification_validation_plan.md](verification_validation_plan.md) | Test levels, entry and exit criteria. Its test counts (246) predate PR #5 and are superseded here |
| RTM | [requirements_traceability_matrix.md](requirements_traceability_matrix.md) | Requirement to code to test links. Refreshed for the merged M3 system by Hiba Zulfiqar (owner) |
| Risk register | [risk_register.md](risk_register.md) | Product and project risks (Section 4.2). Refreshed in PR #11 (21 risks, RSK-001 to RSK-021) |
| Defect log | [defect_log.md](defect_log.md) | IEEE 1044 defect records, owners, CAPA references |
| CAPA log | [capa_log.md](capa_log.md) | Corrective action framework; currently holds no records |
| Static analysis report | [static_analysis_report.md](static_analysis_report.md) | Ruff, Oxlint and MyPy evidence from the M2 snapshot |
| Fagan reconciliation | [fagan_findings_reconciliation.md](fagan_findings_reconciliation.md) | Desk-based verification of 40 external findings |
| Inspection records | [inspection/](inspection/) | Procedural specification for inspection; no live meeting held |
| Change request log | [change_request_log.md](change_request_log.md) | Approval tracking for CR-01 and CR-02 |
| Test execution report | [test_execution_report.md](test_execution_report.md) | Test run record, being finalised by the test coordinator |
| GQM programme | [GQM.md](GQM.md) | One goal, three questions and ten metrics with real M2→M3 data |
| CI workflow | [ci.yml](../../.github/workflows/ci.yml) | Automated quality gates |
| PR template | [pull_request_template.md](../../.github/pull_request_template.md) | Reviewer and author checklists |
| Contributing guide | [CONTRIBUTING.md](../../CONTRIBUTING.md) | Branching, Conventional Commits, review rule |
| Backend configuration | [pyproject.toml](../../backend/pyproject.toml) | Ruff rule set and McCabe limit |
| AI usage log | [ai-usage-log.md](../ai-usage-log.md) | Record of AI-assisted work per member |
| Engineering rules | [AGENTS.md](../../AGENTS.md) | Zero-fabrication policy, layer boundaries, TDD rule |

---

## 4. SQA Plan Overview

### 4.1 Organisation and independence

| Member | SQA responsibilities | Authored modules | Reviews (cross-review pairs) |
| :--- | :--- | :--- | :--- |
| Toqeer Ahmed | SQA lead; CI maintainer; desk reconciliation of Fagan findings; static analysis | M3, M5 | Reviews M4 (proposed; to be confirmed by team) |
| Mustajaab Ul Fida Qadri | Test coordinator; defect list; test execution report | M2 | Reviews M1 and M5 (V&V plan Section 6) |
| Hiba Zulfiqar | Configuration management lead (M1 report); RTM and risk register refresh | M1, M4 | Reviews M2 and M3 (V&V plan Section 6) |

Every module therefore has a reviewer who did not write it. **Limited independence:** the SQA lead also authors M3 and M5 and performed the desk reconciliation of the external Fagan findings. The team mitigates this by requiring a non-author PR review, by verifying every finding against code and tests, and by inviting an external inspector. The external inspector is TBD (to be filled from final run); assignment is by faculty.

### 4.2 Software product risk
The full register is in [risk_register.md](risk_register.md). The current top product risks, as the team understands them, are:

1. **Open S1 defect DEF-FND-035**: `/auth/me` creates a synthetic profile for an unknown user ID (NFR-04, NFR-06). Status Open.
2. **Open S2 defects affecting grading**: DEF-FND-007 (the score denominator counts soft-deleted questions and deflates student scores, FR-13), DEF-FND-011 (unanswered questions omitted from adaptive history, FR-13), DEF-FND-012 (question patch desynchronises options and answer index, FR-08). DEF-FND-006 (recommendations ignored the student, FR-18) was fixed in `fdbdb31` and is closed.
3. **Static typing debt**: MyPy reports 81 errors on the M3 re-run (MyPy 2.4.1, SQLAlchemy 2.1), not the 0 reported in M2. See 6.3.
4. **SQLite write contention** (RSK-008): mitigated by a 30-second busy timeout and a 12-thread test.
5. **Unverified performance and usability** (NFR-01, NFR-02, NFR-12, NFR-13): no load or browser test has run.
6. **Scope creep** (RSK-004) and unapproved CR-02 (RSK-005).

### 4.3 Tools

| Tool | Version | Purpose | Gate |
| :--- | :--- | :--- | :--- |
| Pytest | 9.2.0 | Backend unit, integration, architecture tests | CI backend job |
| pytest-cov | 7.1.0 (local M3 run); latest in CI | Line coverage over `backend/app` | `--cov-fail-under=60` in CI |
| Ruff | 0.16.3 (M2 report) | Lint, import order, bugbear, McCabe C90 (max 10) | `ruff check .` in CI |
| MyPy | 2.3.0 (M2), 2.4.1 (M3 re-run) | Static typing | Local only, not a CI gate |
| Oxlint | 1.94.0 | JavaScript and JSX lint | `npx oxlint src` in CI |
| node:test via `npm test` | Node 20 (CI) | Frontend unit tests | CI frontend job |
| Vite build | 8.3.8 | Production build check | CI frontend job |
| HTTPX / FastAPI TestClient | HTTPX 0.28.1 | API integration tests | Inside pytest |
| Alembic | 1.20.1 | Migration upgrade, downgrade and parity tests | Inside pytest |
| GitHub Actions | ubuntu-latest | Runs the gates on every push and PR to `main` | Merge rule (6.3) |
| Locust, Playwright | Not used | Planned load and end-to-end tests | None (planned) |

### 4.4 Standards, practices and conventions

- **Style**: Ruff with PEP 8 rules, isort, bugbear, pyupgrade, simplify, RUF and C90 (max complexity 10), per `backend/pyproject.toml`. The frontend uses Oxlint. The M1 outline's reference to ESLint is superseded.
- **Commits**: Conventional Commits (`feat:`, `fix:`, `test:`, `docs:`, `chore:`, `refactor:`), per CONTRIBUTING Section 3.
- **Branches**: `feature/`, `fix/`, `docs/` and `test/` prefixes, per CONTRIBUTING Section 2.
- **Merge policy**: a feature branch becomes a PR to `main`, CI must pass, and the PR is merged with a merge commit so the TDD red-green-refactor history is kept. The repository currently allows merge, squash and rebase merges (checked with the GitHub API, 7 Dec 2026). Using merge commits is therefore a team rule, followed for PRs #5 and #6, rather than a GitHub setting.
- **Architecture**: routers call services only; services call repositories and the engine; repositories are the only code that touches models and sessions. The engine must not import FastAPI, SQLAlchemy or Pydantic (NFR-05). The AST suite in `backend/tests/architecture/test_layers.py` enforces this.
- **TDD**: failing test first (RED), minimum code (GREEN), then refactor without behaviour change, for domain logic (AGENTS.md Rule 4).

**ISO/IEC 25010 characteristics mapped to requirements:**

| Characteristic | Requirements |
| :--- | :--- |
| Functional suitability | FR-01 to FR-25, NFR-11 |
| Performance efficiency | NFR-01, NFR-02 (not yet verified) |
| Reliability | NFR-08, NFR-10, NFR-14 |
| Security | NFR-03, NFR-04, NFR-05, NFR-06, NFR-07 |
| Maintainability | NFR-15, NFR-16, NFR-17, NFR-21 |
| Usability and compatibility | NFR-12, NFR-13 (not yet verified) |
| Portability | Decision D6 (dialect-neutral SQLAlchemy); no NFR |

### 4.5 Effort, resources and schedule
Person-hours were not recorded and are not estimated here. M3 was submitted on 7 Dec 2026. Milestones fall in weeks 6 (M1), 10 (M2) and 13 (M3).

| Milestone | Week | SQA activities |
| :--- | :---: | :--- |
| M1 | 6 | Requirements baseline transferred from the M1 report; SQAP outline (M1 report Section 8) |
| M2 | 10 | V&V plan; RTM; static analysis run (commit 5e56bf5); Fagan inspection of commit c03d184 by an external reviewer; CAPA framework; decisions D1 to D7 |
| M3 | 13 | PR #5 integration with CI gates; architecture suite; refactorings R1 to R4; MyPy re-run; GQM; this SQAP |

---

## 5. SQA Activities, Outcomes and Tasks

### 5.1 Product assurance

**5.1.1 Plan conformance.** The SQA lead checks this plan against the milestone checklist in 5.1.3 and records any deviation in Section 6.3.

**5.1.2 Product conformance.**

- **Reviews.** Every PR uses the template in `.github/pull_request_template.md`. The reviewer confirms the requirement ID, tests, Ruff status and absence of business logic in routers or repositories (CONTRIBUTING Section 5). The external Fagan report covered commit c03d184 with 40 findings: 34 confirmed, 3 already fixed or partly confirmed on the integration branch (FND-22, FND-32, FND-38), 1 partially confirmed (FND-23), 2 requiring requirement clarification (FND-04, FND-16), and 0 rejected. The reconciliation was desk-based. **No formal inspection meeting was held** (see [inspection/](inspection/)). Remediation runs in four batches. Batch 1 (security) has five of six items resolved; FND-35 was fixed and verified in M3 (`f60c1d4`).
- **Static analysis.** Ruff and Oxlint reported 0 errors in the M2 report. The M3 MyPy re-run reports 81 errors, which is treated as an open finding (6.3).
- **Testing levels.** The levels below are described in the V&V plan, which must be read with the test count in this plan.
  - Unit tests in `backend/tests/unit/`. Black-box EP and BVA for mastery thresholds at 0.49, 0.50, 0.79 and 0.80, and the minimum of 3 responses (FR-17). White-box basis path testing of quiz scoring, V(G) = 9 (`test_quiz_scoring.py`).
  - Architecture tests (AST scanner) in `backend/tests/architecture/`.
  - Integration tests for API routers and the M2 to M3 to M5 pipeline in `backend/tests/integration/`.
  - Concurrency tests with a ThreadPoolExecutor (`test_concurrency.py`). Failure injection: a persistence error must roll back the whole attempt (NFR-08).
  - Migration tests (upgrade, downgrade, parity) and logging redaction tests.
  - Frontend unit tests (`npm test`) and production build.
  - Coverage: 95% line coverage over `backend/app` (2,994 statements) on `fdbdb31`, after the FND-006 fix (PR #14), measured by pytest-cov. It was 95% (2,984 statements) on `2bea4a9` and 94% after PR #5.
- **Validation.** Peer usability walkthrough (NFR-12) and cross-browser viewport tests (NFR-13) are planned and not yet executed.

**5.1.3 Product acceptability and submission-readiness checklist.**

| Criterion | Threshold | Current evidence | Status |
| :--- | :--- | :--- | :--- |
| Ruff lint | 0 errors (NFR-16) | CI backend job, PR #5 | Met |
| Test suite | 0 failures | 493 passed, 0 failed (`fdbdb31`, after the FND-006 fix; 489 on `2bea4a9`; 429 after PR #5) | Met |
| Line coverage | at least 80% (NFR-17) | 95% (2,994 statements, `fdbdb31`) | Met |
| CI coverage gate | at least 60% | `--cov-fail-under=60` enforced | Met |
| Open S1 defects | 0 | FND-35 fixed and verified in M3 (`TestFND35AuthMeMissingUser`, commits `b0138ae`→`f60c1d4`). DEF-MOD-001 (M1 merge pending) resolved by PR #5 | Met |
| Open S2 defects | 0 | 8 open in `defect_log.md` (all S2; DEF-FND-006 closed in `fdbdb31`) | Not met |
| MyPy | Team target 0 (not an NFR) | 81 errors | Not met. Justified deferral: most errors come from legacy `Column()` model declarations, which mypy types as `Column[str]` and not `str`. The fix is migrating models to SQLAlchemy 2 `Mapped[...]` annotations (planned post-M3) |
| External findings | 40 of 40 dispositioned | 40 reconciled (desk-based); batches 2 to 4 not complete | Partly met |
| Load test | NFR-01, NFR-02 verified | Not executed | **Open**: no load-test harness was built |
| Usability and viewport | NFR-12, NFR-13 verified | Not executed | **Open**: no formal usability or cross-browser session was run |
| RTM | Every Must FR and NFR linked to passing test | Refreshed in PR #11 (Hiba Zulfiqar): 47 rows, 42 Verified, 1 Partially Verified (NFR-06), 4 Not Verified (NFR-01, 02, 12, 13); every test ID checked | See RTM summary |
| CAPA records | One record per S1 and S2 | 0 records, although defect log cites CAPA IDs | Addressed in M3: CAPA records are consolidated in [M3_final_audit.md](M3_final_audit.md) |

**5.1.4 Measurement.** Measurement goals and questions are defined in [GQM.md](GQM.md), which defines one goal, three questions and the metrics collected. Current measures are test count, line coverage, static analysis counts, open defects by severity, CI result per PR, and CAPA count.

### 5.2 Process assurance

**5.2.1 Life-cycle conformance.** Evidence is the PR history (PRs #1 to #11), CI runs on each PR, and review comments. The baselines are commit c03d184 for the external review and c34d02e for the M3 integration. Since 7 Dec 2026 `main` has a **branch-protection rule** (set through the GitHub API) that requires both CI checks, "Backend Tests (FastAPI & Pytest)" and "Frontend Build (React & Vite)", to pass before a PR can merge. The rule does not require a review approval and is not enforced for administrators, so review remains a team rule (see §6.3).

**5.2.2 Environments.**
- Local development: Windows (PowerShell, `PYTHONPATH=backend` required) and macOS.
- CI: `ubuntu-latest`, Python 3.10, Node 20, with `npm ci` for the frontend.
- Database: SQLite (`adaptlearn.db`, 30-second busy timeout). PostgreSQL is the planned target and is not tested.

**5.2.3 Process measurement.** CI pass or fail per PR, PR review turnaround, defects by severity and status, and CAPA counts. These feed the GQM programme (5.1.4).

**5.2.4 Staff skills and AI usage.** Each member must explain the code and tests credited to them. Every AI-assisted task is recorded in [ai-usage-log.md](../ai-usage-log.md) with the tool, prompt summary, adopted output, modifications and verification. The log records the tool as Google Antigravity (Gemini 3.8 Flash). The requirement comes from §9 (Academic Integrity & AI Use) of the SE423/SE431 Joint Project Guidelines. The external Fagan report was verified against the code and was not accepted as written.

---

## 6. Additional Considerations

**6.1 Requirements and contract review.** The RTM links requirements to code and tests. Changes go through the change request log (approval, impact analysis, RTM update). Status: CR-01 (Factory Method) is implemented, verified, and signed off by the team lead (Toqeer Ahmed, 7 Dec 2026). CR-02 (background report jobs) and decisions D4 and D7 are Proposed.

**6.2 Quality measurement.** See 5.1.4 and 5.2.3.

**6.3 Waivers and deviations.**

| Item | Deviation | Rationale | Status |
| :--- | :--- | :--- | :--- |
| Database | SQLite used instead of PostgreSQL; NFR-01, NFR-08 and NFR-09 tested on SQLite only | D6: no Docker dependency for markers and team machines | Accepted; no PostgreSQL run was performed (**Open**) |
| Inspection | No formal Fagan meeting; desk-based disposition and peer reconciliation | Schedule constraints (see inspection record); no attendance, votes or signatures recorded | Disclosed; the 40 findings came from a reviewer outside the team, but no formal meeting took place (**Open**) |
| Static typing | MyPy 81 errors (M3 re-run) against 0 in the M2 report | Legacy `Column()` declarations typed as `Column[T]` by mypy; the M2 run used different mypy/SQLAlchemy versions | Open; deferred to a post-M3 migration to `Mapped[...]` annotations |
| Complexity | Temporary C901 per-file ignores for `quiz_service.py` and `learning_path_service.py` (now removed) | R3 (`submit_quiz_attempt`, 17 → 1, PR #9) and R4 (`get_learning_path`, 19 → 2, PR #8) by their owners; R2 (`get_current_user` 16 → 6) is also done, see `docs/sqa/refactoring/REFACTORING_LOG.md` | **Closed**: ignores removed after R3 and R4 in `2bea4a9`; 0 functions over McCabe 10 |
| Branch protection | Required CI checks are enforced on `main`, but no review approval is required and administrators are not bound | 3-person team; the lead must be able to merge the M3 integration PRs | Accepted; review is a team rule (PR template) |
| Coverage | CI gate 60%, below NFR-17 target of 80% | Gate set early in M3 | Target met by measurement (95%) |
| Registration | Client may choose role (FND-04) | FR-01 baseline; accepted risk SEC-RSK-001 | Accepted |
| Documentation | Defect log header (2 active defects), V&V plan (246 tests) and RTM status columns predate later work | Stale summaries | Refreshed in M3: test execution report (Mustajaab), RTM and risk register (Hiba) |

**6.4 Regression and repetition.** Every defect fix adds a regression test. The full suite runs on each PR. Concurrency tests are repeated. Migrations are tested for downgrade and re-upgrade.

**6.5 Risks to performing SQA.** The team has three members who also own modules, so reviews compete with development time. Mitigation: the cross-review pairs in 4.1, the PR checklist, and the CI gates, which run without manual effort.

**6.6 Communication.** Defects and feature requests are GitHub issues (`defect` label). Changes to shared core files (`backend/app/core/`, `main.py`, database configuration) are announced in the team chat before merge (CONTRIBUTING Section 9).

**6.7 Process improvement (CAPA loop).** A defect in `defect_log.md` moves to `capa_log.md` for root-cause analysis (5 Whys), containment, corrective and preventive action, and verification. The CAPA log currently has 0 records, but the defect log cites CAPA IDs such as CAPA-FND-001. M3 reconciles them in [M3_final_audit.md](M3_final_audit.md), which lists every CAPA as closed or retained with justification.

**6.8 Software security assurance.**
- Batch 1 fixes: adaptive endpoints require authentication and course ownership (DEF-FND-001); dev tokens must refer to an existing user (DEF-FND-002); default accounts are seeded only in development (DEF-FND-003); quiz creation rejects foreign questions (DEF-FND-005); instructors cannot inspect enrolments of other courses (DEF-FND-013). FND-35 was fixed and verified in M3 (`f60c1d4`).
- Passwords: salted bcrypt, 8 to 72 characters (D5, NFR-03). Tokens: signed JWT with 60-minute expiry (NFR-04).
- Secrets: `.env` is excluded by `.gitignore` and settings load through Pydantic `BaseSettings` (NFR-07, NFR-20).

---

## 7. SQA Records

| Record | Location | Owner | Retention |
| :--- | :--- | :--- | :--- |
| Test execution report | `docs/sqa/test_execution_report.md` | Mustajaab Ul Fida Qadri | Repository lifetime (versioned in Git) |
| Coverage report | CI artifact `coverage-report` (`coverage.xml`) | Toqeer Ahmed | GitHub default artifact retention (90 days) |
| CI run logs | GitHub Actions | Toqeer Ahmed | GitHub default log retention (90 days) |
| PR history and reviews | GitHub PRs #1 to #11 | Author and reviewer | Repository lifetime |
| Defect log | `docs/sqa/defect_log.md` | Mustajaab Ul Fida Qadri | Repository lifetime |
| CAPA log | `docs/sqa/capa_log.md` | Toqeer Ahmed | Repository lifetime |
| Inspection records | `docs/sqa/inspection/` | Toqeer Ahmed (recorder) | Repository lifetime |
| Risk register | `docs/sqa/risk_register.md` | Hiba Zulfiqar | Repository lifetime |
| RTM | `docs/sqa/requirements_traceability_matrix.md` | Hiba Zulfiqar | Repository lifetime |
| Change request log | `docs/sqa/change_request_log.md` | Toqeer Ahmed | Repository lifetime |
| Static analysis report | `docs/sqa/static_analysis_report.md` | Toqeer Ahmed | Repository lifetime |
| AI usage log | `docs/ai-usage-log.md` | Each member, for own entries | Repository lifetime |
| GQM programme | `docs/sqa/GQM.md` | Toqeer Ahmed | Repository lifetime (versioned in Git) |

---

## Appendix A. Traceability from the M1 SQAP Outline

| M1 Section 8 subsection | Content in M1 | Where it is in this plan |
| :--- | :--- | :--- |
| 8.1 Purpose and scope | Purpose, backend, frontend, schema, tests, docs | Section 1 |
| 8.2 Quality objectives | Must coverage, green main, PR review, coverage, S1 and S2 closed | Sections 4.4, 5.1.3, 5.2.1 |
| 8.3 Roles and responsibilities | Author, reviewer, CM, test coordinator, documentation lead | Section 4.1 |
| 8.4 Standards and conventions | PEP 8 via Ruff, naming, identifiers, commits, docstrings | Section 4.4 (ESLint reference corrected to Oxlint) |
| 8.5 V&V activities | Table of planned activities | Sections 5.1.2 and 4.3 |
| 8.6 Reviews and inspections | PR review and milestone walkthroughs | Sections 5.1.2 and 6.3 (no formal meeting held) |
| 8.7 Testing strategy | Three test levels | Section 5.1.2 (expanded to the implemented levels) |
| 8.8 Defect recording | GitHub issues, severities S1 to S4 | Sections 6.6 and 7 (defect log, IEEE 1044 scheme) |
| 8.9 Configuration management | Version control, branching, CI | Sections 4.4, 5.2.1 and 4.3 |
| 8.10 Quality records | List of records | Section 7 |
| 8.11 Submission readiness | Readiness checklist | Section 5.1.3 |
