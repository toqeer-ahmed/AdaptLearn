# AdaptLearn: Milestone 2 Master Plan & Repository Reconciliation Audit

> **Audit Date**: November 21, 2026  
> **Audited Commit**: `efeba33` (`chore: establish project documentation and CI`)  
> **Target Repository**: [https://github.com/toqeer-ahmed/AdaptLearn](https://github.com/toqeer-ahmed/AdaptLearn)  
> **Master Plan Source**: `AdaptLearn Milestone 2 Master Plan.md`  
> **Auditor Role**: Senior Software Architect & SQA Auditor

---

## 1. Executive Summary

This audit performs a systematic gap and reconciliation analysis between the newly provided **AdaptLearn Milestone 2 Master Plan** and the **actual existing repository state**.

The current repository is **not empty**. It contains a fully functional, verified monorepo scaffold with React 19, FastAPI, comprehensive SQA templates, CI workflows, and passing automated tests. This audit establishes what has already been accomplished, identifies specific missing elements, evaluates proposed architectural adaptations, and categorizes technical decisions requiring team or instructor confirmation before execution.

---

## 2. Current Repository State

- **Active Branch**: `main` (synchronized with `origin/main` at commit `efeba33`)
- **Git Tree**: Clean (zero untracked or modified application files)
- **Frontend State**:
  - React 19 (`19.3.1`) + Vite (`8.3.8`) with vanilla JavaScript (ESM/JSX)
  - Clean production build verified (`dist/` generated in 269ms with zero errors)
  - Interactive landing page with live backend health check trigger
  - Linter: Oxlint (`.oxlintrc.json`) configured
- **Backend State**:
  - FastAPI (`0.162.5`), Uvicorn (`0.54.0`), Pydantic v2 (`2.14.4`), Pydantic Settings (`2.15.0`)
  - Entry point `app/main.py` with CORS middleware, standardized JSON error handlers, and `/health` endpoints
  - Modular package structure initialized: `app/core/`, `app/api/v1/`, `app/schemas/`, `app/models/`, `app/repositories/`, `app/services/`
  - Automated tests in `backend/tests/test_health.py` passing 3/3 tests locally and in remote CI
- **Continuous Integration (CI)**:
  - GitHub Actions workflow active at `.github/workflows/ci.yml`
  - Remote run `#44830050469` on commit `efeba33` verified green for both `backend-test` (Python 3.10) and `frontend-build` (Node 20)
- **Documentation & Collaboration**:
  - `README.md`, `CONTRIBUTING.md`, `docs/PROJECT_BASELINE.md`, and `docs/architecture_overview.md`
  - GitHub collaboration templates: PR template and Issue templates (`bug_report.md`, `feature_request.md`, `task.md`)
  - 8 reusable SQA templates under `docs/sqa/`
- **M1 Documents Available**:
  - In repository root: `Team.pdf` (preserved course team document)
  - In local environment (`Downloads/`): `AdaptLearn Milestone 1 Report.pdf`, `AdaptLearn Milestone 1 - Part 1 Problem and Requirements.docx`, `AdaptLearn_Milestone_1_Condensed.docx`
  - In `docs/milestone1/`: Directory not yet created in the Git tree

---

## 3. Phase 0 / S Tasks Reconciliation Matrix

Status values strictly limited to: **COMPLETE**, **PARTIAL**, **MISSING**, **BLOCKED**.

| Task ID | Master Plan Requirement | Actual Files & Evidence in Repo | Status | Identified Gaps | Recommended Next Action |
| :---: | :--- | :--- | :---: | :--- | :--- |
| **S-01** | Commit M1 PDF, README (overview, stack, layout), `.gitignore`, folder placeholders. Add Hiba and Mustajaab as collaborators. State in README that M1 docs were committed after submission. | `README.md`, `.gitignore`, `backend/app/`, `Team.pdf`. M1 PDF found in `Downloads/`. | **PARTIAL** | 1. `docs/milestone1/` folder not yet created.<br>2. M1 report PDF not yet placed into `docs/milestone1/`.<br>3. README note regarding post-submission M1 commit missing.<br>4. GitHub collaborator status requires web confirmation. | Create `docs/milestone1/`, copy M1 PDF there, update `README.md` with post-submission note, and verify collaborator access on GitHub. |
| **S-02** | FastAPI app with `GET /health`, `pyproject.toml` (deps, ruff, pytest, coverage), `docker-compose.yml` for PostgreSQL, `.env.example`, one health test (test-first). | `backend/app/main.py`, `backend/tests/test_health.py`, `.env.example`, `backend/.env.example`, `backend/requirements.txt`. | **PARTIAL** | 1. `docker-compose.yml` missing.<br>2. `backend/pyproject.toml` missing (dependencies currently managed via `requirements.txt`).<br>3. Test located at `tests/test_health.py` rather than `tests/api/test_health.py`. | Add `docker-compose.yml` for PostgreSQL; add `pyproject.toml` with Ruff, Pytest, and Coverage configurations; organize test directory into subpackages (`api/`, `unit/`, etc.). |
| **S-03** | `ci.yml` (ruff, pytest with PostgreSQL service and `--cov`, upload coverage, frontend lint and build); PR and issue templates; labels; branch protection (PR required, 1 approval, squash disabled). | `.github/workflows/ci.yml`, `.github/pull_request_template.md`, `.github/ISSUE_TEMPLATE/` (`bug_report.md`, `feature_request.md`, `task.md`). | **PARTIAL** | 1. CI does not yet include a PostgreSQL service container or Ruff lint step.<br>2. Coverage reporting (`--cov`) not yet configured.<br>3. GitHub branch protection rules and label creation require administrative action on github.com. | Enhance `ci.yml` with PostgreSQL service container and coverage step once database dependencies are added; configure GitHub repository labels and branch protection settings. |
| **S-04** | `docs/decisions.md` (D1–D7, CR-01, CR-02), `docs/api.md`, `AGENTS.md`, `docs/ai-usage-log.md` with 6 columns, `docs/sqa/rtm.md` and `risk-register.md` copied from M1 as v1. | `docs/sqa/requirements_traceability_matrix.md`, `docs/sqa/risk_register.md` (templates exist). | **MISSING** | 1. `docs/decisions.md` does not exist.<br>2. `docs/api.md` does not exist.<br>3. `AGENTS.md` does not exist.<br>4. `docs/ai-usage-log.md` does not exist.<br>5. M1-specific requirements not yet populated into SQA templates. | Create `docs/decisions.md`, `docs/api.md`, `AGENTS.md`, and `docs/ai-usage-log.md`; populate `docs/sqa/rtm.md` using the submitted M1 deliverable. |
| **S-05** | Vite React app, single API client attaching token, router, ESLint. | `frontend/package.json`, `frontend/vite.config.js`, `frontend/src/App.jsx`, `frontend/.oxlintrc.json`. | **PARTIAL** | 1. Single API client (`src/api/client.js`) with auth interceptor missing.<br>2. Client-side router (`react-router-dom`) not installed.<br>3. Uses Oxlint instead of ESLint. | Install `react-router-dom`, create `src/api/client.js` with token handling, and decide whether to retain Oxlint or add standard ESLint configuration. |

---

## 4. Architectural Conflict Analysis

The proposed Master Plan was cross-examined against the existing repository components. **No destructive rewrites are required.** The existing scaffold is cleanly extensible to support the plan:

### 4.1 FastAPI Application Structure
- **Master Plan**: Introduces `app/engine/` (isolated adaptive domain logic), `app/domain/` (`models.py`, `schemas.py`), `app/jobs/` (background concurrency), and flat `app/api/*.py`.
- **Existing Repository**: Contains `app/models/`, `app/schemas/`, `app/services/`, and `app/api/v1/`.
- **Verdict**: **No conflict.** The planned `engine/` layer (strictly decoupled from FastAPI and SQLAlchemy to satisfy NFR-05) is an excellent architectural refinement. The existing `models/` and `schemas/` directories can either be retained or nested under `domain/` without breaking any live feature code.

### 4.2 React / Vite Frontend Structure
- **Master Plan**: Proposes `src/api/client.js`, `src/pages/`, `src/components/`, and `react-router-dom`.
- **Existing Repository**: Contains starter single-page `src/App.jsx` with health check UI and vanilla CSS design system.
- **Verdict**: **No conflict.** The current `App.jsx` serves as the initial landing view. Introducing `react-router-dom` and route pages (`Login`, `Courses`, `QuizPage`, `Dashboard`) is completely additive.

### 4.3 PostgreSQL & Persistence Strategy
- **Master Plan**: Requires synchronous SQLAlchemy 2.0 with `psycopg`, `docker-compose.yml` for local execution and tests, and Alembic migrations.
- **Existing Repository**: Backend is currently stateless. Database configuration placeholders already exist in `.env.example`.
- **Verdict**: **No conflict.** Introducing PostgreSQL via Docker Compose and SQLAlchemy 2.0 fulfills the planned target architecture documented in `docs/architecture_overview.md`.

### 4.4 CI Workflow & Tooling
- **Master Plan**: Demands Ruff, Pytest with PostgreSQL service container, coverage uploads, and frontend lint/build.
- **Existing Repository**: Working `.github/workflows/ci.yml` running Pytest and Vite build in parallel.
- **Verdict**: **No conflict.** The existing CI workflow acts as a validated base. Adding the PostgreSQL service container and coverage flags will be done when database tests are introduced.

### 4.5 SQA Documentation Structure
- **Master Plan**: Specifies `rtm.md`, `risk-register.md`, `vv-plan.md`, `sqap/` under `docs/sqa/`.
- **Existing Repository**: Contains 8 formal templates with descriptive names (`requirements_traceability_matrix.md`, `risk_register.md`, `verification_validation_plan.md`, etc.).
- **Verdict**: **No conflict.** The repository's templates already cover all required contents. We will cross-reference or provide concise alias links to match the master plan's short naming convention.

---

## 5. Decisions & Change Requests Audit (D1–D7, CR-01, CR-02)

| ID | Decision / Change Proposal | Master Plan Summary | Current Status in Repo | Classification | Required Team / Instructor Action |
| :---: | :--- | :--- | :---: | :---: | :--- |
| **D1** | Model Separation | ORM models double as domain classes; engine uses plain dataclasses without FastAPI/SQLAlchemy imports (NFR-05). | Directory placeholders exist; no classes implemented yet. | **Proposed but unapproved** | Requires technical consensus across M1 (Hiba), M2 (Mustajaab), and M3 (Toqeer). |
| **D2** | Quiz-Question Relationship | One question belongs to exactly one quiz (1-to-many, not many-to-many). | Not yet implemented in database models. | **Proposed but unapproved** | Directly impacts M2 (Mustajaab). Mustajaab must confirm this simplified relationship before schema definition. |
| **D3** | Question Authoring Constraints | Questions require $\ge 2$ options and exactly one `correct_option_index`. | Not yet implemented. | **Proposed but unapproved** | Affects M2 question validation. Must be agreed upon by Mustajaab. |
| **D4** | Topic Recommendation Ordering | Weak topics first, then developing, mastered never. Unassessed topics appear only as unmet prerequisites or under FR-19. | Documented conceptually in `docs/architecture_overview.md`. | **Proposed but unapproved** | Affects M3 (Toqeer) and M4 (Hiba). Pedagogically sound; requires formal sign-off between Toqeer and Hiba. |
| **D5** | Field Length & Password Bounds | Passwords 8–72 characters (bcrypt limit), names 1–100, emails $\le 254$. | Not yet codified in schemas. | **Proposed but unapproved** | Affects M1 (Hiba) authentication schemas. Standard industry practice; requires Hiba's confirmation. |
| **D6** | Database Driver & Engine | Synchronous SQLAlchemy 2.0 with `psycopg`; tests run against real PostgreSQL. | PostgreSQL connection string templated in `.env.example`. | **Proposed but unapproved** | Impacts local environment requirements (all members must run Docker/PostgreSQL). Needs team consensus. |
| **D7** | Commit History Preservation | Merge commits only; squash merging disabled to preserve visible TDD red-green-refactor history. | Not yet configured in GitHub repository settings. | **Proposed but unapproved** | Must be configured by the repository owner in GitHub repository Settings $\rightarrow$ General. |
| **CR-01** | Factory Method Pattern & Second Strategy | Reverses M1 §7.3 rejection of Factory/Observer to satisfy SE423 rubric requiring $\ge 3$ patterns (including $\ge 1$ creational). Adds `StaleFirstStrategy`. | Architecture overview notes patterns are pending implementation. | **Requires instructor / team confirmation** | Formal change request needed to reverse M1 design decision and satisfy rubric grading criteria. |
| **CR-02** | Background Concurrency Task | Introduces `ThreadPoolExecutor` and `report_jobs` table for asynchronous report exports. | SQA change request log template exists. | **Requires instructor / team confirmation** | Formal change request needed to add concurrency feature satisfying SE423 concurrency rubric. |

---

## 6. SQA Risk Assessment

1. **Risk of Overwriting Working Foundations**:  
   *Risk Level*: **High**  
   *Observation*: The repository already has a functioning CI pipeline, tested health endpoints, and validated Vite build. Re-scaffolding from scratch would destroy verified progress.  
   *Mitigation*: Adopt an additive approach—preserve working files and incrementally introduce missing items.
2. **Database Dependency Divergence (D6)**:  
   *Risk Level*: **High**  
   *Observation*: Switching test suites strictly to live PostgreSQL requires Docker to be running on all team development machines and inside GitHub Actions.  
   *Mitigation*: Validate `docker-compose.yml` locally and add a PostgreSQL service container into `.github/workflows/ci.yml` before writing database-dependent unit tests.
3. **Unilateral Decisions on Teammates' Modules (D2, D3, D5)**:  
   *Risk Level*: **Medium**  
   *Observation*: Deciding schemas for M1 (Hiba) or M2 (Mustajaab) without their documented review causes merge conflicts and project friction.  
   *Mitigation*: Record D1–D7 in `docs/decisions.md` as proposed change requests and hold a team alignment call to approve them.

---

## 7. Recommended Task Order for Phase 0 Completion

To cleanly reconcile the repository with the Master Plan without breaking existing functionality, execute the remaining Phase 0 work in this exact order:

1. **Step 1: Ingest M1 Baseline Documents (Complete S-01)**
   - Create `docs/milestone1/`.
   - Copy `AdaptLearn Milestone 1 Report.pdf` into `docs/milestone1/`.
   - Update `README.md` to note that M1 documentation was ingested into the repository following milestone submission.
2. **Step 2: Formalize Technical Decisions & Change Requests (Complete S-04)**
   - Create `docs/decisions.md` documenting D1 through D7, CR-01, and CR-02 with explicit rationales and impact analyses.
   - Create `AGENTS.md` containing operational boundaries for autonomous assistants.
   - Create `docs/ai-usage-log.md` with the required six-column audit table.
   - Copy confirmed M1 requirement definitions into `docs/sqa/requirements_traceability_matrix.md`.
3. **Step 3: Containerization & Tooling Configuration (Complete S-02)**
   - Add `docker-compose.yml` defining PostgreSQL 15/16 on port 5432 with health check.
   - Introduce `backend/pyproject.toml` with Ruff, Pytest, and Coverage configurations, while preserving `requirements.txt` for compatibility.
4. **Step 4: Enhance CI Workflow & Repository Rules (Complete S-03)**
   - Update `.github/workflows/ci.yml` to include the PostgreSQL service container and Ruff linting step.
   - Verify GitHub branch protection rules (require PR, 1 approval, disable squash merging).
5. **Step 5: Frontend Routing & API Client Foundation (Complete S-05)**
   - Install `react-router-dom` in `frontend/`.
   - Create `frontend/src/api/client.js` with base URL configuration and JWT token attachment.

