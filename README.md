# AdaptLearn

> **Adaptive Education Platform**
> Semester project for Software Quality Assurance (SE431) and Software Design & Architecture (SE423)

AdaptLearn is an adaptive education platform. Instructors manage courses, topics with prerequisites, and quizzes. Students take quizzes, and the platform estimates topic mastery from difficulty-weighted answers, recommends topics to study next, and shows progress to students and mastery analytics to instructors. It is a decoupled monorepo: a FastAPI REST backend under `/api/v1` using SQLite, and a React single-page frontend.

---

## Modules and Owners

| Module | Title | Owner | Status |
| :--- | :--- | :--- | :--- |
| **M1** | User & Course Management | Hiba Zulfiqar | Merged to `main` (PR #5) |
| **M2** | Quiz & Assessment Engine | Mustajaab | Merged to `main` (PR #5) |
| **M3** | Adaptive Learning Engine | Toqeer Ahmed | Implemented; quality refactor complete (R1 to R5, PRs #6 to #11) |
| **M4** | Personalized Learning Paths | Hiba Zulfiqar | Merged to `main` (PR #5) |
| **M5** | Progress Analytics & Dashboard | Toqeer Ahmed | Implemented |

---

## Technology Stack

- **Backend**: Python 3.10+, FastAPI, Pydantic v2 with pydantic-settings, SQLAlchemy 2.0 ORM, Alembic, PyJWT (HS256), bcrypt, Uvicorn. Version bounds are in `backend/requirements.txt`.
- **Adaptive engine**: pure Python standard library, with no FastAPI, SQLAlchemy or Pydantic imports (NFR-05).
- **Persistence**: SQLite (default `sqlite:///./adaptlearn.db`). PostgreSQL was planned but is not used.
- **Frontend**: React 19, Vite 8, plain CSS, React Context API. Versions are in `frontend/package.json`.
- **Quality tooling**: pytest with pytest-cov, Ruff (including McCabe complexity), oxlint, the Node test runner, and GitHub Actions.

---

## Setup

Prerequisites: Python 3.10+ and Node.js 20 with npm. CI uses Python 3.10 and Node 20.

Create a fresh virtual environment on each machine. Do not reuse one created on another OS.

### Backend: Windows (PowerShell)

From the project root:

```powershell
python -m venv backend\venv
backend\venv\Scripts\python.exe -m pip install -r backend\requirements.txt
cd backend
venv\Scripts\alembic.exe upgrade head
venv\Scripts\uvicorn.exe app.main:app --reload --port 8000
```

If you prefer to activate the environment, run `venv\Scripts\Activate.ps1` from `backend`. If script execution is blocked, first run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`.

### Backend: macOS / Linux

```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

Once the server is running:

- Health check: http://localhost:8000/health
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

Run `alembic upgrade head` before the first start. To add a schema change, run `alembic revision --autogenerate -m "describe_changes"` and then `alembic upgrade head`. The app also calls `create_all` on import, but Alembic migrations are the versioned path.

### Frontend (Windows, macOS and Linux)

In a second terminal:

```bash
cd frontend
npm ci
npm run dev
```

Open http://localhost:5173. The frontend calls the backend at `http://localhost:8000`. Set `VITE_API_URL` to change this.

---

## Seeded Demo Accounts

When `ENVIRONMENT` is `development`, `test` or `testing` (the default is `development`), the backend seeds accounts in `backend/app/repositories/user_repository.py`. The app's startup hook in `backend/app/main.py` makes Prof. Ada Lovelace the owner of course 1 and enrols Alice Student in it.

The frontend persona buttons in `frontend/src/context/presets.js` log in through the live backend. The persona accounts share the password `Password123!`:

| Persona | Email | ID | Role | Purpose |
| :--- | :--- | :--- | :--- | :--- |
| Alice Student | `alice@student.adaptlearn.edu` | 101 | student | Enrolled in course 1 |
| Prof. Ada Lovelace | `lovelace@instructor.adaptlearn.edu` | 1 | instructor | Owns course 1 |
| Prof. Alan Turing | `turing@instructor.adaptlearn.edu` | 2 | instructor | Non-owner, so access to course 1 returns 403 |

`user_repository.py` also seeds several extra development personas, such as Bob Student (ID 102).

---

## Quality Checks

Run these from `backend` unless noted.

```bash
# Tests with coverage (pytest-cov is not in requirements.txt; CI installs it separately)
pip install pytest-cov
pytest --cov=app --cov-report=term

# Lint and complexity gate (rules in backend/pyproject.toml)
ruff check .

# Frontend, from frontend
npx oxlint src
npm test
npm run build
```

The architecture tests in `backend/tests/architecture/test_layers.py` run as part of pytest.

Measured on the M3 build after the FND-006 fix (`fdbdb31`) on 7 December 2026: 493 backend tests passing and 95% line coverage (2,994 statements). The M3 build before that fix had 489 tests (`2bea4a9`). The CI coverage gate is 60%. MyPy is not part of CI or the gates above.

---

## Continuous Integration

`.github/workflows/ci.yml` runs on every push to any branch and on pull requests into `main`. It has two jobs:

- **Backend Tests** (Ubuntu, Python 3.10): installs `requirements.txt` and `pytest-cov`, runs `ruff check .`, then runs `pytest -q --cov=app --cov-fail-under=60` and uploads `coverage.xml` as an artifact.
- **Frontend Build** (Ubuntu, Node 20): runs `npm ci`, `npx oxlint src`, `npm test` and `npm run build`.

---

## Documentation

- **Architecture**: [docs/architecture_overview.md](docs/architecture_overview.md)
- **API contracts and decisions**: [docs/api.md](docs/api.md), [docs/decisions.md](docs/decisions.md)
- **SQA plan and measurement**: [docs/sqa/SQAP.md](docs/sqa/SQAP.md) (IEEE 730 SQA plan), [docs/sqa/GQM.md](docs/sqa/GQM.md) (GQM programme)
- **Milestone 3 audit and refactoring**: [docs/sqa/M3_final_audit.md](docs/sqa/M3_final_audit.md) (final audit and CAPA closure), [docs/sqa/refactoring/REFACTORING_LOG.md](docs/sqa/refactoring/REFACTORING_LOG.md) (R1 to R5 before/after evidence)
- **Milestone 2 reports**: [docs/M2_SUBMISSION_PACKAGE.md](docs/M2_SUBMISSION_PACKAGE.md), [docs/FINAL_M2_AUDIT.md](docs/FINAL_M2_AUDIT.md), [docs/milestone2/](docs/milestone2/), and [docs/sqa/requirements_traceability_matrix.md](docs/sqa/requirements_traceability_matrix.md)

- **Milestone 3 reports**: [docs/milestone3/SE423_Milestone3_Report.md](docs/milestone3/SE423_Milestone3_Report.md) and [docs/milestone3/SE431_Milestone3_Report.md](docs/milestone3/SE431_Milestone3_Report.md) (PDF copies alongside)

---

## Known Limitations

- **No UI for course creation, enrolment, topic and prerequisite management, or learning paths.** These are backend-only. Use Swagger at http://localhost:8000/docs. Log in with `POST /api/v1/auth/login` and paste the returned `access_token` as `Bearer <token>`.
- **Hardcoded course.** The frontend uses course ID 1.
- **SQLite instead of PostgreSQL.** This is a documented deviation.
- **Legacy development tokens.** `ALLOW_DEV_TOKENS` enables `Bearer token-<id>-<role>` in development. Settings validation rejects this in production.
- **No load or usability tests.** NFR-01, NFR-02, NFR-12 and NFR-13 are not verified by automated tests.
- **MyPy is not gated.** It reports 81 errors from legacy `Column()` typing, deferred under CAPA-M3-07.
