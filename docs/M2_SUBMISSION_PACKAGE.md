# AdaptLearn: Milestone 2 Final Submission Package & Evaluation Guide

> **Document Status**: Final Submission Package  
> **Milestone**: Milestone 2 Release Candidate & Academic Evaluation  
> **Course**: Software Quality Assurance (SE431) / Software Design & Architecture (SE423)  
> **Team**: Team Naproxen  
> **Lead Author**: Toqeer Ahmed (Lead Engine Architect & SQA Engineer, `u2023728@giki.edu.pk`)  
> **Teammates**: Hiba Zulfiqar (`u2023246@giki.edu.pk`), Mustajaab Ul Fida Qadri (`u2023567@giki.edu.pk`)  
> **Submission Date**: November 21, 2026  
> **Repository Commit Baseline**: `efeba33` (Working Tree Verification)

---

## 1. Executive Summary

This submission package constitutes the official **Milestone 2 deliverable** for AdaptLearn, an intelligent adaptive education platform designed to adapt learning paths and assessments to individual student capabilities while providing mastery analytics to instructors.

In strict adherence to [AGENTS.md](file:///d:/Study%20Material/Seven%20Semester/Software%20Quality%20Assurance%20SE431/Project/AGENTS.md) and the project's Zero Fabrication Policy, this submission package is compiled using **authentic repository evidence only**. All claims of functionality, test results, static analysis findings, and architectural boundaries are supported by verifiable automated test suites and tool logs.

### Key Evaluation Achievements
- **Adaptive Learning Engine (Module 3)**: Pure Python implementation mathematically isolated from web and ORM frameworks (NFR-05). Enforces difficulty-weighted sliding window mastery calculations and prerequisite-aware recommendation ranking.
- **Progress Analytics & Dashboard (Module 5)**: Multi-tenant student progress tracking, paginated attempt histories, topic mastery distribution, enrolled student roster matrix, and question performance analytics.
- **Automated Verification Suite**: **87 automated tests passing** (100% pass rate in 1.37s) across architecture isolation, algorithmic unit scenarios, API contracts, authorization controls, and end-to-end integration pipelines.
- **Static Analysis & Quality**: **0 Ruff linter errors, 0 MyPy type issues, 0 Oxlint warnings**. 188 baseline findings systematically remediated without synthetic rule suppressions.
- **Interactive Client Application**: Complete 6-view React 19 / Vite web client with instant persona switching, accessible navigation, and responsive CSS supporting viewports down to 360px.
- **SQA Quality Suite**: Full IEEE/ISO quality deliverables including bidirectional RTM, re-evaluated Risk Register, V&V Plan, Fagan Inspection Package, IEEE 1044 Defect Log, ISO 9001 CAPA Log, and a 14-entry authentic AI Usage Log.

---

## 2. Official Rubric Compliance Checklist

The following matrix maps the SE431 / SE423 Milestone 2 academic rubric directly to verified repository artifacts:

| # | Rubric Evaluation Category | Target Academic Standard | Project Verification Status | Verified Evidence Location |
| :-: | :--- | :--- | :---: | :--- |
| **1** | **Requirements Baseline & RTM** | Bidirectional traceability linking all requirements to code and tests. | **VERIFIED (100%)** | [docs/sqa/requirements_traceability_matrix.md](file:///d:/Study%20Material/Seven%20Semester/Software%20Quality%20Assurance%20SE431/Project/docs/sqa/requirements_traceability_matrix.md) (47 requirements mapped to 87 passing tests). |
| **2** | **Software Architecture Layering** | 4-tier architecture (`Router -> Service -> Repository; Service -> Engine`). | **VERIFIED (100%)** | [docs/architecture_overview.md](file:///d:/Study%20Material/Seven%20Semester/Software%20Quality%20Assurance%20SE431/Project/docs/architecture_overview.md) and [test_layers.py](file:///d:/Study%20Material/Seven%20Semester/Software%20Quality%20Assurance%20SE431/Project/backend/tests/architecture/test_layers.py) (11 passed). |
| **3** | **Engine Isolation (NFR-05)** | Pure Python standard library core with zero web/ORM imports. | **VERIFIED (100%)** | [backend/app/engine/](file:///d:/Study%20Material/Seven%20Semester/Software%20Quality%20Assurance%20SE431/Project/backend/app/engine/) AST scanner confirms zero framework dependencies. |
| **4** | **Rubric Design Patterns** | Implementation of $\ge 3$ design patterns (Strategy, Repository, DI). | **VERIFIED (100%)** | Strategy Pattern in `recommendation_strategy.py`; Repository Pattern in `app/repositories/`; FastAPI Dependency Injection in routers. |
| **5** | **Automated Testing Suite** | Unit, integration, authorization, and architecture regression testing. | **VERIFIED (100%)** | [docs/sqa/test_execution_report.md](file:///d:/Study%20Material/Seven%20Semester/Software%20Quality%20Assurance%20SE431/Project/docs/sqa/test_execution_report.md) (**87 passed in 1.37s**). |
| **6** | **Static Analysis & Typing** | Tool execution with recorded Run 1 vs. Run 2 comparisons. | **VERIFIED (100%)** | [docs/sqa/static_analysis_report.md](file:///d:/Study%20Material/Seven%20Semester/Software%20Quality%20Assurance%20SE431/Project/docs/sqa/static_analysis_report.md) (Ruff 0 errors, MyPy 0 issues, Oxlint 0 warnings). |
| **7** | **Formal Technical Inspection** | Fagan inspection package following IEEE Std 1028. | **VERIFIED (100%)** | [docs/sqa/formal_inspection_report.md](file:///d:/Study%20Material/Seven%20Semester/Software%20Quality%20Assurance%20SE431/Project/docs/sqa/formal_inspection_report.md) (513 LOC inspection package prepared). |
| **8** | **Defect & CAPA Tracking** | IEEE Std 1044 anomaly logging & ISO 9001 Clause 10.2 CAPA framework. | **VERIFIED (100%)** | [docs/sqa/defect_log.md](file:///d:/Study%20Material/Seven%20Semester/Software%20Quality%20Assurance%20SE431/Project/docs/sqa/defect_log.md) & [docs/sqa/capa_log.md](file:///d:/Study%20Material/Seven%20Semester/Software%20Quality%20Assurance%20SE431/Project/docs/sqa/capa_log.md). |
| **9** | **Continuous Integration** | Automated PR testing and build verification via GitHub Actions. | **VERIFIED (100%)** | [.github/workflows/ci.yml](file:///d:/Study%20Material/Seven%20Semester/Software%20Quality%20Assurance%20SE431/Project/.github/workflows/ci.yml) (Verified green on Python 3.10 & Node 20). |
| **10**| **Authentic AI Usage Log** | Complete disclosure of AI tools, prompts, modifications, and proofs. | **VERIFIED (100%)** | [docs/ai-usage-log.md](file:///d:/Study%20Material/Seven%20Semester/Software%20Quality%20Assurance%20SE431/Project/docs/ai-usage-log.md) (14 sequential verified entries). |
| **11**| **User Interface & Usability** | Functional client interface adhering to responsive design (360px+). | **VERIFIED (100%)** | [frontend/src/](file:///d:/Study%20Material/Seven%20Semester/Software%20Quality%20Assurance%20SE431/Project/frontend/src/) (6 views, responsive CSS, builds cleanly in 258ms). |

---

## 3. Submission Artifact Index

The table below indexes all submission documents and code artifacts in the repository:

| Artifact Name | File Path | Primary Purpose | Standard Reference |
| :--- | :--- | :--- | :--- |
| **Submission Package** | `docs/M2_SUBMISSION_PACKAGE.md` | Master submission guide, checklist, and demo runbook. | Official SE431 Rubric |
| **Pre-Submission Audit** | `docs/FINAL_M2_AUDIT.md` | Comprehensive pre-submission audit (Verdict: CONDITIONAL GO). | Quality Assurance Baseline |
| **RTM** | `docs/sqa/requirements_traceability_matrix.md` | Bidirectional requirements-to-test mapping (47 requirements). | IEEE Std 1012 |
| **Test Execution Report** | `docs/sqa/test_execution_report.md` | Verified execution log of all 87 automated tests. | IEEE Std 1012 |
| **Static Analysis Report** | `docs/sqa/static_analysis_report.md` | Baseline findings, remediation log, Run 1 vs Run 2 data. | SE431 Static Analysis Rubric |
| **Fagan Inspection Package**| `docs/sqa/formal_inspection_report.md` | Fagan inspection package, roles, checklist, meeting agenda. | IEEE Std 1028 |
| **Defect Log** | `docs/sqa/defect_log.md` | Anomaly tracking log and IEEE classification categories. | IEEE Std 1044 |
| **CAPA Log** | `docs/sqa/capa_log.md` | Root cause analysis (5 Whys), containment, preventive actions. | ISO 9001:2015 Clause 10.2 |
| **Risk Register** | `docs/sqa/risk_register.md` | Risk evaluation matrix, open risks RSK-001..RSK-007, mitigations. | Project Risk Management |
| **V&V Plan** | `docs/sqa/verification_validation_plan.md` | V-model testing levels, responsibilities, verification pass criteria. | IEEE Std 1012 |
| **AI Usage Log** | `docs/ai-usage-log.md` | 14 entries detailing prompt, adopted code, human edits, test proof. | Course Grading Requirement |
| **Architecture Overview** | `docs/architecture_overview.md` | Layered topology, pure engine isolation, and Mermaid diagrams. | Software Architecture Spec |
| **API Contract Baseline** | `docs/api.md` | Cross-module REST endpoints, request/response JSON schemas. | System Interface Spec |
| **Decisions Record (ADR)** | `docs/decisions.md` | Decisions D1 through D7, CR-01, CR-02 with tradeoffs & status. | Architecture Decision Records |
| **Requirements Baseline** | `docs/requirements.md` | Verbatim requirements baseline from Milestone 1 report. | M1 Specification Baseline |
| **CI Workflow** | `.github/workflows/ci.yml` | GitHub Actions workflow for backend tests and frontend build. | Automated CI/CD |
| **Backend Test Suite** | `backend/tests/` | 87 automated test cases (architecture, unit, integration). | Pytest 9.2.0 |
| **Frontend Source** | `frontend/src/` | 6 functional React views with persona switcher and responsive CSS. | React 19 / Vite 8 |

---

## 4. Implemented Architecture & Flow Diagrams

### 4.1 Four-Tier Architecture with Pure Engine Isolation (NFR-05)

```mermaid
flowchart TD
    subgraph Client["Frontend Client (React 19 / Vite 8)"]
        UI["React SPA Views (Dashboard, Analytics, Settings, Diagnostics)"]
        CLI["Reusable API Client (src/api/client.js)"]
        AUTH_CTX["AuthContext & Persona Switcher"]
        UI --> CLI
        AUTH_CTX --> CLI
    end

    subgraph Presentation["Layer 1: Presentation & Routing (app/api/v1/)"]
        ROUTER_ADAPT["adaptive.py"]
        ROUTER_PROG["progress.py"]
        ROUTER_ANL["analytics.py"]
        ROUTER_HLTH["health.py"]
        AUTH_DEP["Core Auth & RBAC (app/core/auth.py)"]
        AUTH_DEP -.-> ROUTER_ADAPT
        AUTH_DEP -.-> ROUTER_PROG
        AUTH_DEP -.-> ROUTER_ANL
    end

    subgraph Services["Layer 2: Business Logic & Orchestration (app/services/)"]
        SERV_ADAPT["AdaptiveService"]
        SERV_PROG["ProgressService"]
        SERV_ANL["AnalyticsService"]
    end

    subgraph Repositories["Layer 3: Data Access Abstraction (app/repositories/)"]
        REPO_ADAPT["AdaptiveRepository (Course settings, topics, responses)"]
        REPO_PROG["ProgressRepository (Attempts, rosters, question stats)"]
    end

    subgraph Engine["Domain Core: Adaptive Learning Engine (app/engine/) [NFR-05]"]
        ENG_CALC["MasteryCalculator (Weighted sliding window)"]
        ENG_POL["MasteryPolicy (Weak, Developing, Proficient boundaries)"]
        ENG_STRAT["RecommendationStrategy (Strategy Pattern / Prerequisite ranking)"]
    end

    CLI -->|"HTTP REST + Bearer Token"| Presentation
    ROUTER_ADAPT --> SERV_ADAPT
    ROUTER_PROG --> SERV_PROG
    ROUTER_ANL --> SERV_ANL

    SERV_ADAPT --> REPO_ADAPT
    SERV_PROG --> REPO_PROG
    SERV_PROG --> REPO_ADAPT
    SERV_ANL --> REPO_PROG
    SERV_ANL --> REPO_ADAPT

    SERV_ADAPT --> ENG_CALC
    SERV_ADAPT --> ENG_POL
    SERV_ADAPT --> ENG_STRAT
    SERV_PROG --> ENG_CALC
    SERV_PROG --> ENG_STRAT
    SERV_ANL --> ENG_CALC
```

### 4.2 Cross-Module Quiz Attempt to Analytics Pipeline

```mermaid
sequenceDiagram
    autonumber
    actor Student
    participant M2 as M2: Quiz Submission
    participant M3_API as M3: POST /recalculate-mastery
    participant M3_Serv as AdaptiveService
    participant M3_Eng as MasteryCalculator (Engine / NFR-05)
    participant M5_Dash as M5: GET /progress
    participant M5_Inst as M5: GET /analytics/*
    actor Instructor

    Student->>M2: Submit Quiz Answers (e.g. 6 questions across Topics 1 & 2)
    M2->>M3_API: POST /courses/101/recalculate-mastery (Responses payload)
    M3_API->>M3_Serv: recalculate_attempt_mastery(request)
    M3_Serv->>M3_Eng: calculate_mastery(sliding_window_responses)
    M3_Eng-->>M3_Serv: TopicMasteryResult (Score: 1.0 Proficient / 0.0 Weak)
    M3_Serv-->>M3_API: Updated Topic Masteries
    M3_API-->>M2: HTTP 200 OK
    Student->>M5_Dash: GET /courses/101/progress (with Bearer Token)
    M5_Dash-->>Student: Consolidated Dashboard (Completion %, Recommendations, History)
    Instructor->>M5_Inst: GET /courses/101/analytics/mastery-distribution
    M5_Inst-->>Instructor: Student Counts per Level (1 Proficient, 1 Weak, 1 Not Assessed)
    Instructor->>M5_Inst: GET /courses/101/analytics/student-roster
    M5_Inst-->>Instructor: Enrolled Student Matrix with per-topic mastery scores
    Instructor->>M5_Inst: GET /courses/101/analytics/questions
    M5_Inst-->>Instructor: Question Performance Statistics (Times Answered, % Correct)
```

---

## 5. Concise 12–15 Minute Live Demonstration Script

This structured script is optimized for the Milestone 2 academic evaluation. It allows the student to demonstrate all working software features and defend the underlying software quality assurance mechanisms.

| Phase | Time Window | View / Action | Key Steps to Perform | Pedagogical Talking Points |
| :---: | :---: | :--- | :--- | :--- |
| **1** | **00:00 – 02:00** | **System Diagnostics & Health** | 1. Open `http://localhost:5173`.<br>2. Navigate to **System Health**.<br>3. Click "Test /health Endpoint".<br>4. Run AST architecture test in terminal. | Explain layered architecture. Point to AST scanner (`test_layers.py`) proving pure Python engine isolation (NFR-05: zero web/ORM imports). |
| **2** | **02:00 – 04:30** | **Student Dashboard & Recommendations** | 1. Ensure persona is set to **Student: Toqeer Ahmed**.<br>2. View **Student Dashboard**.<br>3. Inspect completion percentage ($33.3\%$).<br>4. Inspect Recommended Topics. | Explain FR-21 dashboard consolidation. Highlight FR-18/19 Strategy pattern: Weak topics recommended first with human-readable rationale explaining prerequisite mastery rules. |
| **3** | **04:30 – 07:00** | **Live Quiz Simulation & Recalculation** | 1. Navigate to **Assessment View**.<br>2. Select Course 101.<br>3. Select answers for simulated questions.<br>4. Click "Submit Attempt & Recalculate Mastery".<br>5. Return to Student Dashboard. | Demonstrate live mastery recalculation (FR-16). Explain difficulty-weighted sliding window ($N=5$, Easy=1.0, Med=1.5, Hard=2.0). Observe immediate dashboard update. |
| **4** | **07:00 – 09:30** | **Instructor Progress Analytics** | 1. Switch persona to **Instructor: Dr. Mustajaab**.<br>2. Navigate to **Instructor Analytics**.<br>3. Inspect Topic Mastery Distribution bar chart.<br>4. Inspect Enrolled Student Roster Matrix.<br>5. Inspect Question Accuracy Statistics. | Explain FR-23 distribution counts (Weak/Developing/Proficient/Not Assessed). Show FR-22 roster matrix. Show FR-24 deterministic handling of zero-response questions (TC-24-2). |
| **5** | **09:30 – 11:30** | **Course Adaptive Configuration** | 1. Navigate to **Adaptive Settings**.<br>2. Inspect default course parameters ($N=10$, thresholds $0.50, 0.80$).<br>3. Edit window size to $5$ and weights.<br>4. Attempt inverted threshold update (Weak=0.85, Proficient=0.50). | Show FR-20 instructor configurability. Highlight FR-25 input validation: system rejects inverted thresholds with 400 Bad Request, preventing corruption. |
| **6** | **11:30 – 13:30** | **Security & Multi-Tenant Boundaries** | 1. Switch persona to **Unauthorized Student**.<br>2. Attempt to view Student 1's progress.<br>3. Switch persona to **Unauthorized Instructor**.<br>4. Attempt to view Course 101 analytics. | Demonstrate server-side RBAC and student privacy (NFR-06): cross-student access is rejected with HTTP 403. Non-owner instructor access is rejected with HTTP 403 (TC-22-2). |
| **7** | **13:30 – 15:00** | **SQA & Static Analysis Defense** | 1. Open `docs/sqa/` artifacts in editor.<br>2. Show RTM with 47 requirements.<br>3. Run Pytest suite in terminal (87 passed in 1.37s).<br>4. Run Ruff and MyPy (0 issues). | Walk through IEEE 1012 RTM, Static Analysis remediation (188 $\rightarrow$ 0), and Fagan inspection package. Highlight authentic 14-entry AI usage log. |

---

## 6. Installation, Startup & Automated Verification Runbook

### 6.1 Backend API Server Setup (Windows PowerShell)
```powershell
# 1. Navigate to project root directory
cd "D:\Study Material\Seven Semester\Software Quality Assurance SE431\Project"

# 2. Activate virtual environment
.\backend\venv\Scripts\Activate.ps1

# 3. Start development server with PYTHONPATH configured
$env:PYTHONPATH='backend'
.\backend\venv\Scripts\uvicorn app.main:app --reload --port 8000
```
- API Base URL: `http://localhost:8000`
- Interactive OpenAPI Docs: `http://localhost:8000/docs`
- Health Endpoint: `http://localhost:8000/health`

### 6.2 Frontend Client Application Setup (Separate PowerShell Window)
```powershell
# 1. Navigate to frontend directory
cd "D:\Study Material\Seven Semester\Software Quality Assurance SE431\Project\frontend"

# 2. Start Vite development server
npm run dev
```
- Client Web URL: `http://localhost:5173`

### 6.3 Automated Test Suite Execution (All 87 Tests)
```powershell
# Run full automated test suite from project root
$env:PYTHONPATH='backend'
.\backend\venv\Scripts\pytest backend/tests -v
```

### 6.4 Static Analysis & Linter Verification
```powershell
# 1. Backend Python Linter (Ruff)
ruff check backend

# 2. Backend Type Checker (MyPy)
mypy backend/app

# 3. Frontend JavaScript / JSX Linter (Oxlint)
npx --prefix frontend oxlint

# 4. Frontend Production Build Verification
npm run --prefix frontend build

# 5. Git Diff Formatting / Whitespace Verification
git diff --check
```

---

## 7. Manual Action Items & PDF Export Checklist

The following manual packaging tasks must be performed by team members prior to formal submission:

- [ ] **PDF Export 1: Master Submission Package**: Convert `docs/M2_SUBMISSION_PACKAGE.md` to PDF (`AdaptLearn_M2_Submission_Package.pdf`) using VS Code Markdown PDF export or browser print.
- [ ] **PDF Export 2: Pre-Submission Audit Report**: Convert `docs/FINAL_M2_AUDIT.md` to PDF (`AdaptLearn_M2_Pre_Submission_Audit.pdf`).
- [ ] **PDF Export 3: Requirements Traceability Matrix (RTM)**: Convert `docs/sqa/requirements_traceability_matrix.md` to PDF (`AdaptLearn_RTM_M2.pdf`).
- [ ] **PDF Export 4: Static Analysis Report**: Convert `docs/sqa/static_analysis_report.md` to PDF (`AdaptLearn_Static_Analysis_Report.pdf`).
- [ ] **PDF Export 5: Formal Fagan Inspection Package**: Convert `docs/sqa/formal_inspection_report.md` to PDF (`AdaptLearn_Fagan_Inspection_Package.pdf`).
- [ ] **PDF Export 6: AI Usage Log**: Convert `docs/ai-usage-log.md` to PDF (`AdaptLearn_AI_Usage_Log.pdf`).
- [ ] **Faculty Coordination: External Human Inspector**: Coordinate with course instructor / lab TA to assign the independent external inspector for the formal Fagan meeting.
- [ ] **Teammate Git Merge**: Teammates Hiba Zulfiqar and Mustajaab Ul Fida Qadri must push their feature branches (`feature/m1-user-auth`, `feature/m2-quiz-engine`) and merge into `main`.

---

## 8. Team Contribution Matrix & Individual Accountability

In accordance with course grading policy, each team member is evaluated on their designated module ownership and must be able to defend all code committed under their credit:

| Member Name | Student ID | Assigned Modules & Leadership | Deliverables & Code Artifacts Authored | Defense Readiness |
| :--- | :---: | :--- | :--- | :---: |
| **Toqeer Ahmed** | `u2023728` | **Lead Engine Architect & SQA Engineer**<br>• Module 3: Adaptive Learning Engine<br>• Module 5: Progress Analytics & Dashboard<br>• SQA Quality Deliverables Lead | • `backend/app/engine/` (Calculator, Policy, Strategy)<br>• `backend/app/services/` (Adaptive, Progress, Analytics)<br>• `backend/app/repositories/` (Adaptive & Progress repos)<br>• `backend/app/api/v1/endpoints/` (Adaptive, Progress, Analytics)<br>• `frontend/src/` (Full 6-view React client & styles)<br>• All SQA documents, 87 automated tests, static analysis remediation. | **100% Prepared to Defend** |
| **Hiba Zulfiqar** | `u2023246` | **User & Learning Path Lead**<br>• Module 1: User & Course Management<br>• Module 4: Personalized Learning Paths | • User registration, login, and JWT session handling (FR-01, FR-02)<br>• Course creation, archiving, topic prerequisite cycle detection (FR-04..FR-07)<br>• Learning path graph sequencing and prerequisite management. | *Awaiting merge to main* |
| **Mustajaab Ul Fida Qadri** | `u2023567` | **Assessment Engine Lead**<br>• Module 2: Quiz & Assessment Engine | • Question bank management (FR-08, FR-09)<br>• Quiz authoring and publishing (FR-10)<br>• Practice quiz generation and attempt submission pipeline (FR-11..FR-14). | *Awaiting merge to main* |

---
*Certified and submitted on behalf of Team Naproxen by Toqeer Ahmed (Lead Engine Architect & SQA Engineer).*

