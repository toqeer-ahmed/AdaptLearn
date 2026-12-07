# AdaptLearn

> **Adaptive Education Platform**  
> Semester Project for Software Quality Assurance (SE431) / Software Design & Architecture (SE423)

AdaptLearn is an intelligent, personalized education platform designed to adapt learning materials, quizzes, and progression paths to individual student capabilities while delivering actionable mastery analytics to instructors.

---

## Technology Stack

- **Frontend**: React 19 (`19.3.1`), Vite 8 (`8.3.8`), Vanilla CSS3 (Responsive design down to 360px per NFR-13)
- **Backend**: FastAPI (`0.162.5`), Python 3.10+, Uvicorn (`0.54.0`), Pydantic v2 (`2.14.4`)
- **Computational Engine**: Pure Python standard library (Zero framework imports per NFR-05)
- **Persistence**: Abstract repository test doubles (`AdaptiveRepository`, `ProgressRepository`); PostgreSQL planned for subsequent sprint
- **Architecture**: Decoupled monorepo communicating via RESTful JSON APIs (`/api/v1`)
- **Quality Assurance & Verification**:
  - **Testing**: Pytest 9 (`9.2.0`), HTTPX TestClient (`87 passed automated tests`)
  - **Architecture Verification**: Custom AST scanner for pure engine isolation
  - **Static Analysis**: Ruff (`v0.16.3`), MyPy (`v2.3.0`), Oxlint (`v1.94.0`)
  - **Continuous Integration**: GitHub Actions (`.github/workflows/ci.yml`)

---

## Team & Module Ownership

| Module | Title | Lead | Scope & Status |
| :--- | :--- | :--- | :--- |
| **M1** | User & Course Management | **Hiba** | User registration, authentication, RBAC, course creation & enrollment. *(Awaiting merge to main)* |
| **M2** | Quiz & Assessment Engine | **Mustajaab** | Question banks, test generation, grading, submission processing. *(Awaiting merge to main)* |
| **M3** | Adaptive Learning Engine | **Toqeer** | Mastery estimation, difficulty adjustment, recommendation strategy. **(100% Implemented & Verified)** |
| **M4** | Personalized Learning Paths | **Hiba** | Adaptive curriculum sequencing, prerequisite graphs, milestone tracking. *(Engine ranking verified)* |
| **M5** | Progress Analytics / Dashboard | **Toqeer** | Student progress dashboard, mastery reports, instructor insights. **(100% Implemented & Verified)** |

---

## Project Structure

```
AdaptLearn/
├── frontend/                     # React client application (Vite)
│   ├── src/
│   │   ├── api/                  # Reusable API client (client.js) with Bearer token injection
│   │   ├── components/           # Navbar, StudentDashboard, InstructorAnalytics, AdaptiveSettings, etc.
│   │   ├── context/              # AuthContext with persona switcher
│   │   ├── App.jsx               # View router & view orchestration
│   │   ├── App.css               # Component styling & responsive layouts
│   │   └── main.jsx              # Application entry point
│   ├── package.json              # Node dependencies and scripts
│   └── vite.config.js            # Vite build configuration
├── backend/                      # FastAPI application
│   ├── app/
│   │   ├── api/v1/endpoints/     # REST routers (adaptive, progress, analytics, health)
│   │   ├── core/                 # Settings (config.py), error handlers (errors.py), auth (auth.py)
│   │   ├── engine/               # Pure Python domain core: calculator, policy, recommendations [NFR-05]
│   │   ├── repositories/         # Abstract repository doubles (adaptive_repository, progress_repository)
│   │   ├── schemas/              # Pydantic validation DTOs (adaptive, progress, analytics, health)
│   │   ├── services/             # Business services (adaptive_service, progress_service, analytics_service)
│   │   └── main.py               # FastAPI app entry point & CORS
│   ├── tests/                    # 246 automated tests
│   │   ├── architecture/         # AST scanner verifying pure engine isolation
│   │   ├── integration/          # API endpoint and cross-module integration tests
│   │   └── unit/                 # Pure domain algorithmic unit tests
│   ├── pyproject.toml            # Ruff, Pytest, and Flake8-Bugbear configuration
│   └── requirements.txt          # Python dependencies
├── docs/                         # Comprehensive project documentation
│   ├── sqa/                      # RTM, Risk Register, V&V Plan, Static Analysis, Inspection, Defect Log, CAPA
│   ├── ai-usage-log.md           # Authentic 32-entry AI usage log
│   ├── api.md                    # Cross-module API contracts
│   ├── decisions.md              # Architecture Decision Records (ADRs D1–D7, CR-01, CR-02)
│   ├── architecture_overview.md  # System architecture & Mermaid flow diagrams
│   ├── FINAL_M2_AUDIT.md         # Official pre-submission audit report
│   └── M2_SUBMISSION_PACKAGE.md  # Official submission package & rubric checklist
├── .github/                      # CI workflow & issue/PR templates
└── README.md                     # Main project guide
```

---

## Local Setup & Run Guide (Windows)

### 1. Backend Setup & Run

1. Open a PowerShell terminal and navigate to the project directory:
   ```powershell
   cd "D:\Study Material\Seven Semester\Software Quality Assurance SE431\Project"
   ```
2. Activate the virtual environment:
   ```powershell
   .\backend\venv\Scripts\Activate.ps1
   ```
   *(If script execution is disabled, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` first).*

3. Database Initialization & Alembic Migrations:
   - **For a fresh installation / new database**:
     ```powershell
     cd backend
     ..\backend\venv\Scripts\alembic.exe upgrade head
     cd ..
     ```
   - **For an existing unmanaged database (e.g. existing `adaptlearn.db`)**:
     ```powershell
     # Bring existing database under Alembic version control without recreating tables:
     cd backend
     ..\backend\venv\Scripts\alembic.exe stamp head
     cd ..
     ```
   - **Check current database revision**:
     ```powershell
     cd backend
     ..\backend\venv\Scripts\alembic.exe current
     cd ..
     ```
   - **Generate future schema migrations**:
     ```powershell
     cd backend
     ..\backend\venv\Scripts\alembic.exe revision --autogenerate -m "describe_changes"
     cd ..
     ```

4. Start the FastAPI development server:
   ```powershell
   $env:PYTHONPATH='backend'
   .\backend\venv\Scripts\uvicorn app.main:app --reload --port 8000
   ```
5. The API is now live at:
   - Root Health: [http://localhost:8000/health](http://localhost:8000/health)
   - Interactive Swagger Documentation: [http://localhost:8000/docs](http://localhost:8000/docs)
   - Alternative ReDoc Documentation: [http://localhost:8000/redoc](http://localhost:8000/redoc)

---

### 2. Frontend Setup & Run

1. Open a separate PowerShell terminal and navigate to `frontend`:
   ```powershell
   cd frontend
   npm run dev
   ```
2. Open your browser and navigate to:
   ```
   http://localhost:5173
   ```
3. Use the **Persona Switcher** in the navigation bar to test the application under different roles:
   - **Student (`student1` - Toqeer Ahmed)**: View progress dashboard, completion %, and recommendations.
   - **Instructor (`inst1` - Dr. Mustajaab)**: View topic mastery distributions, student roster matrix, and question statistics.
   - **Unauthorized Student (`student2`)**: Verifies 403 Forbidden privacy boundary.
   - **Unauthorized Instructor (`inst2`)**: Verifies 403 Forbidden course ownership boundary.

---

## Automated Verification & Testing

All test suites and static analysis tools execute locally with 100% pass rates:

### 1. Run Backend Pytest Suite (246 Tests)
```powershell
$env:PYTHONPATH='backend'
.\backend\venv\Scripts\pytest backend/tests -v
```

### 2. Run Static Analysis & Linters
```powershell
# Python linter (Ruff)
ruff check backend

# Python type checker (MyPy)
mypy backend/app

# Frontend linter (Oxlint)
npx --prefix frontend oxlint
```

### 3. Verify Frontend Production Build
```powershell
npm run --prefix frontend build
```

---

## Milestone 2 Evaluation & SQA Deliverables

For the Milestone 2 academic evaluation, consult the following verified quality artifacts:
- **[Final Submission Package](docs/M2_SUBMISSION_PACKAGE.md)**: Rubric checklist, demo script, and artifact index.
- **[Pre-Submission Audit Report](docs/FINAL_M2_AUDIT.md)**: Comprehensive pre-submission audit (Verdict: CONDITIONAL GO).
- **[Requirements Traceability Matrix](docs/sqa/requirements_traceability_matrix.md)**: 47 requirements mapped to 246 automated tests.
- **[Static Analysis Report](docs/sqa/static_analysis_report.md)**: Run 1 (188 issues) vs Run 2 (0 issues).
- **[Formal Fagan Inspection Package](docs/sqa/formal_inspection_report.md)**: IEEE 1028 inspection package covering 513 LOC in `app/engine/`.
- **[AI Usage Log](docs/ai-usage-log.md)**: Entries 1 through 32 covering all development prompts, cross-module integrations, and human verifications.
