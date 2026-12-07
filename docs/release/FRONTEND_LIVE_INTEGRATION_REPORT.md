# AdaptLearn — Live Frontend Integration Report (Authentication & Assessment)

**Document Reference**: `REP-FE-LIVE-2026-11-22`  
**Date**: November 22, 2026  
**Repository**: `AdaptLearn`  
**Branch**: `integration/m2-mustajaab`  
**HEAD Commit**: `ca4887cb47baa1db9172b75fab3c63b5f76ea32f`  
**Author**: SQA Lead & Integration Coordinator  
**Requirement Scope**: Live connection of Authentication (M1) and Quizzes/Assessment (M2)  
**Defect Addressed**: `DEF-FE-001` (Closure of frontend preview-mode simulation)  

---

## 1. Executive Summary

This report documents the live integration of the AdaptLearn React frontend with the FastAPI backend, converting previously simulated and preview-only workflows into fully authenticated, persistent, backend-connected operations. 

All mocked tokens, hardcoded dummy questions, and simulated submissions have been eliminated. Active authentication now uses genuine, cryptographically signed JSON Web Tokens (`HS256`) and salted BCrypt password verification. Assessment workflows now query actual database-persisted questions via student-safe schemas (FR-11), enforce timers, submit student answers atomically to the grading engine (FR-13), update Bayesian-style mastery scores in Module 3 (FR-16), and display verified score breakdowns and explanations (FR-14).

All changes were validated against the existing test baseline: **221 automated backend tests pass (100%)**, **4 frontend client/auth tests pass (100%)**, **zero Ruff lint errors**, **zero Oxlint warnings**, and **clean Vite production build in 185ms**.

---

## 2. Files Modified and Created

### 2.1 Modified Files
1. [client.js](file:///d:/Study%20Material/Seven%20Semester/Software%20Quality%20Assurance%20SE431/Project/frontend/src/api/client.js):
   - Removed hardcoded fallback to `'token-101-student'`.
   - Added automated `Authorization: Bearer <token>` injection only when a valid token exists in `localStorage`.
   - Implemented centralized HTTP 401 Unauthorized handling: purges stale tokens/user records from `localStorage` and emits an `adaptlearn:auth:unauthorized` window event.
   - Added endpoints: `api.getMe`, `api.listCourseQuestions`, `api.getQuestion`, `api.updateQuestion`, `api.deleteQuestion`.
2. [presets.js](file:///d:/Study%20Material/Seven%20Semester/Software%20Quality%20Assurance%20SE431/Project/frontend/src/context/presets.js):
   - Replaced fake static token strings with real database credentials (`Password123!`) matching `backend/app/repositories/user_repository.py`.
3. [AuthContext.jsx](file:///d:/Study%20Material/Seven%20Semester/Software%20Quality%20Assurance%20SE431/Project/frontend/src/context/AuthContext.jsx):
   - Removed default student fallback; `user` and `token` initialize to `null` if unauthenticated.
   - Connected `login(email, password)` directly to `POST /api/v1/auth/login`.
   - Connected `register(payload)` to `POST /api/v1/auth/register` with automated post-registration login.
   - Updated `switchPreset(key)` to execute a genuine backend login request with seeded database credentials.
   - Added token verification on mount via `GET /api/v1/auth/me` with automatic session teardown if expired.
4. [Navigation.jsx](file:///d:/Study%20Material/Seven%20Semester/Software%20Quality%20Assurance%20SE431/Project/frontend/src/components/Navigation.jsx):
   - Replaced dummy role dropdown with live session state.
   - Displays real authenticated user name, role badge, and "Sign Out" button when logged in.
   - Displays "Guest" badge and "Sign In / Register" action when logged out.
5. [AuthView.jsx](file:///d:/Study%20Material/Seven%20Semester/Software%20Quality%20Assurance%20SE431/Project/frontend/src/components/AuthView.jsx):
   - Removed "Blocked pending Module 1" preview banners.
   - Added active session profile card displaying authenticated user ID, email, role, and token status.
   - Connected login and registration forms to live backend APIs with loading states, Decision D5 client validation, and defensive error handling (401, 422, connection failures).
   - Added 1-click Quick Persona Authentication buttons triggering authentic backend logins.
6. [AssessmentView.jsx](file:///d:/Study%20Material/Seven%20Semester/Software%20Quality%20Assurance%20SE431/Project/frontend/src/components/AssessmentView.jsx):
   - Removed `SAMPLE_PREVIEW_QUESTIONS` mock data array and preview banners.
   - Connected quiz selection to `GET /api/v1/courses/{course_id}/quizzes`.
   - Connected assessment player to `GET /api/v1/quizzes/{quiz_id}` and `POST /api/v1/courses/{course_id}/topics/{topic_id}/practice-quiz`.
   - Implemented countdown timer enforcing time limits based on question count.
   - Connected answer submission to `POST /api/v1/quizzes/{quiz_id}/attempts` with defensive in-flight duplicate submission locking.
   - Renders verified attempt results (score, pass/fail, topic scores, per-question review with explanations).
   - Connected question bank authoring to `POST /api/v1/courses/{course_id}/questions` (Instructor RBAC protected).
   - Added evaluation helper to populate 3 verified SQA questions and publish a midterm quiz in 1 click.
7. [App.jsx](file:///d:/Study%20Material/Seven%20Semester/Software%20Quality%20Assurance%20SE431/Project/frontend/src/App.jsx):
   - Implemented `UnauthenticatedGuard` protecting student and instructor workflows when no user session exists.
8. [package.json](file:///d:/Study%20Material/Seven%20Semester/Software%20Quality%20Assurance%20SE431/Project/frontend/package.json):
   - Added `"test": "node --test test/client_auth.test.js"` script.
9. [progress_repository.py](file:///d:/Study%20Material/Seven%20Semester/Software%20Quality%20Assurance%20SE431/Project/backend/app/repositories/progress_repository.py):
   - Added `seed_default_enrollments()` helper method for integration testing setup.

### 2.2 Newly Created Test Files
1. [client_auth.test.js](file:///d:/Study%20Material/Seven%20Semester/Software%20Quality%20Assurance%20SE431/Project/frontend/test/client_auth.test.js):
   - Frontend unit test suite verifying preset credentials, localStorage token management, profile persistence, and error parsing using Node.js native test runner.
2. [test_frontend_contracts.py](file:///d:/Study%20Material/Seven%20Semester/Software%20Quality%20Assurance%20SE431/Project/backend/tests/integration/test_frontend_contracts.py):
   - Comprehensive backend integration test suite verifying all HTTP contracts consumed by the frontend.

---

## 3. Workflow Comparisons: Before vs. After

### 3.1 Authentication Workflow

| Aspect | Before (Simulated Mode) | After (Live Backend Integration) |
| :--- | :--- | :--- |
| **Token Mechanism** | Static string `'token-101-student'` defaulted in `client.js`. | Cryptographically signed JSON Web Token (`HS256`) issued by backend `AuthService`. |
| **Password Storage** | Mocked in memory. | Salted BCrypt hashing with 12 rounds (`passlib[bcrypt]`). |
| **User Registration** | Prevented; displayed "Blocked by Module 1" banner. | Dispatches `POST /api/v1/auth/register`, creates SQLite `UserModel`, and auto-logs in. |
| **User Login** | Displayed blocked banner; required manual persona selector. | Dispatches `POST /api/v1/auth/login`, validates password, returns `TokenResponse`. |
| **Profile Verification** | Stored static object in localStorage. | Validated on mount via `GET /api/v1/auth/me`; auto-logs out if token expired. |
| **401 Handling** | Ignored; requests continued sending stale tokens. | Automatically purges credentials from storage and resets auth state across all components. |
| **Quick Switcher** | Injected static mock objects into React context. | Executes genuine `api.login` calls against backend using verified database credentials. |

### 3.2 Assessment Workflow

| Aspect | Before (Simulated Mode) | After (Live Backend Integration) |
| :--- | :--- | :--- |
| **Question Source** | Hardcoded in-memory array `SAMPLE_PREVIEW_QUESTIONS`. | Fetched from database via `GET /api/v1/quizzes/{id}` or generated on-demand (FR-12). |
| **Answer-Key Privacy** | Client had direct access to `q.correctOptionIndex`. | Stripped server-side via `QuizStudentSafeResponse`; correct options omitted. |
| **Quiz Attempts** | Graded entirely in browser state using JavaScript loop. | Graded atomically in SQLite database via `POST /api/v1/quizzes/{id}/attempts`. |
| **Mastery Pipeline** | Zero backend updates; displayed note about future M3. | Submissions trigger live Bayesian mastery recalculation in M3 and log stats in M5. |
| **Question Authoring** | Client validation only; blocked from saving to backend. | Persists new questions directly to SQLite question bank via `POST /questions` (FR-08). |
| **Timer Enforcement** | Static display. | Dynamic countdown clock enforcing attempt duration with submission state locking. |
| **Empty State** | None (always showed 3 static sample questions). | Gracefully handles empty courses with 1-click on-demand practice quiz and seed tools. |

---

## 4. Backend API Endpoints & Request/Response Contracts

### 4.1 Authentication Endpoints

#### 1. User Registration (`POST /api/v1/auth/register`)
- **Request Payload**:
  ```json
  {
    "name": "Jane Doe",
    "email": "jane.doe@adaptlearn.edu",
    "password": "SecurePassword123!",
    "role": "student"
  }
  ```
- **Response (201 Created)**:
  ```json
  {
    "id": 102,
    "name": "Jane Doe",
    "email": "jane.doe@adaptlearn.edu",
    "role": "student"
  }
  ```

#### 2. User Login (`POST /api/v1/auth/login`)
- **Request Payload**:
  ```json
  {
    "email": "alice@student.adaptlearn.edu",
    "password": "Password123!"
  }
  ```
- **Response (200 OK)**:
  ```json
  {
    "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "token_type": "bearer",
    "user": {
      "id": 101,
      "name": "Alice Student",
      "email": "alice@student.adaptlearn.edu",
      "role": "student"
    }
  }
  ```

#### 3. Current User Profile (`GET /api/v1/auth/me`)
- **Headers**: `Authorization: Bearer <access_token>`
- **Response (200 OK)**:
  ```json
  {
    "id": 101,
    "name": "Alice Student",
    "email": "alice@student.adaptlearn.edu",
    "role": "student"
  }
  ```

### 4.2 Assessment Endpoints

#### 1. List Course Quizzes (`GET /api/v1/courses/{course_id}/quizzes`)
- **Headers**: `Authorization: Bearer <access_token>`
- **Response (200 OK)**:
  ```json
  [
    {
      "id": 1,
      "course_id": 1,
      "title": "Midterm Assessment: SQA Principles & Adaptive Logic",
      "description": "Comprehensive assessment on Boundary Value Analysis, Engine Isolation, and Mastery Weights.",
      "topic_id": 1,
      "is_published": true,
      "is_practice": false,
      "question_count": 3,
      "created_at": "2026-11-22T01:00:00Z"
    }
  ]
  ```

#### 2. Retrieve Student-Safe Quiz (`GET /api/v1/quizzes/{quiz_id}`)
- **Headers**: `Authorization: Bearer <access_token>`
- **Response (200 OK)**: *(Note: `correct_option_index` and `explanation` are strictly stripped)*
  ```json
  {
    "id": 1,
    "course_id": 1,
    "title": "Midterm Assessment",
    "description": "SQA principles",
    "topic_id": 1,
    "questions": [
      {
        "id": 10,
        "statement": "What is the primary objective of boundary value analysis (BVA)?",
        "options": [
          "To test internal looping constructs only",
          "To test input values at and immediately adjacent to domain boundaries",
          "To verify database schema migration scripts",
          "To ensure 100% path coverage of private methods"
        ]
      }
    ]
  }
  ```

#### 3. Submit Quiz Attempt (`POST /api/v1/quizzes/{quiz_id}/attempts`)
- **Headers**: `Authorization: Bearer <access_token>`
- **Request Payload**:
  ```json
  {
    "answers": [
      { "question_id": 10, "selected_option_index": 1 },
      { "question_id": 11, "selected_option_index": 2 }
    ],
    "idempotency_key": "attempt-uuid-12345"
  }
  ```
- **Response (201 Created)**:
  ```json
  {
    "attempt_id": 1,
    "quiz_id": 1,
    "quiz_title": "Midterm Assessment",
    "score": 1.0,
    "total_questions": 2,
    "correct_answers": 2,
    "submitted_at": "2026-11-22T01:05:00",
    "topic_scores": [
      { "topic_id": 1, "topic_score": 1.0, "correct_count": 2, "total_questions": 2 }
    ],
    "answers": [
      {
        "question_id": 10,
        "statement": "What is the primary objective of boundary value analysis (BVA)?",
        "options": ["..."],
        "selected_option_index": 1,
        "correct_option_index": 1,
        "is_correct": true,
        "explanation": "BVA focuses tests on input domain boundaries where defect density is highest.",
        "topic_id": 1,
        "difficulty": "Easy"
      }
    ]
  }
  ```

---

## 5. Verification Commands and Real Output

### 5.1 Backend Pytest Regression Suite
- **Command**:
  ```powershell
  $env:PYTHONPATH="backend"; backend/venv/Scripts/python.exe -m pytest -q
  ```
- **Result**:
  ```
  221 passed, 11 warnings in 88.66s (0:01:28)
  Exit Code: 0
  ```
- **Verification Note**: Zero regressions across all 20 existing test modules. Baseline expanded from 214 to 221 tests.

### 5.2 Backend Static Analysis (Ruff)
- **Command**:
  ```powershell
  ruff check backend/app backend/tests
  ```
- **Result**:
  ```
  All checks passed!
  Exit Code: 0
  ```

### 5.3 Frontend Unit Test Suite (Node.js Native Test Runner)
- **Command**:
  ```powershell
  cd frontend; npm test
  ```
- **Result**:
  ```
  > frontend@0.0.0 test
  > node --test test/client_auth.test.js

  ✔ Preset users contain real credentials without mock tokens (0.9611ms)
  ✔ Token storage and removal in localStorage (0.2232ms)
  ✔ User profile persistence in localStorage (0.7678ms)
  ✔ Error message formatting and status normalization (0.1553ms)
  ℹ tests 4
  ℹ suites 0
  ℹ pass 4
  ℹ fail 0
  ℹ duration_ms 89.0971
  Exit Code: 0
  ```

### 5.4 Frontend Static Analysis (Oxlint)
- **Command**:
  ```powershell
  cd frontend; npm run lint
  ```
- **Result**:
  ```
  > frontend@0.0.0 lint
  > oxlint

  Found 0 warnings and 0 errors.
  Finished in 71ms on 16 files with 104 rules using 4 threads.
  Exit Code: 0
  ```

### 5.5 Frontend Production Build (Vite)
- **Command**:
  ```powershell
  cd frontend; npm run build
  ```
- **Result**:
  ```
  vite v8.3.8 building client environment for production...
  transforming...
  ✓ 29 modules transformed.
  rendering chunks...
  computing gzip size...
  dist/index.html                   0.48 kB │ gzip:  0.31 kB
  dist/assets/index-CU5cn5BD.css   14.25 kB │ gzip:  3.22 kB
  dist/assets/index-C0YNjtYz.js   280.02 kB │ gzip: 82.77 kB
  ✓ built in 185ms
  Exit Code: 0
  ```

---

## 6. Known Remaining Limitations & Module 1 Dependencies

1. **Course Creation & Student Enrollment (Module 1 by Hiba)**:
   - While authentication (`/register`, `/login`, `/me`) is completely functional, administrative course creation (`POST /api/v1/courses`) and student course enrollment (`POST /api/v1/courses/{id}/enroll`) have not yet been pushed to GitHub by Hiba.
   - *Impact*: Students cannot self-enroll into new courses via the UI until Hiba publishes her branch.
   - *Mitigation*: Course #1 is pre-seeded with Alice Student (ID: 101) and owned by Prof. Ada Lovelace (ID: 1) in the repository layer to facilitate seamless testing.
2. **Offline Mode**:
   - The application requires the FastAPI backend to be running on port 8000 (`uvicorn app.main:app --port 8000`). If unreachable, clean user-facing network error alerts are displayed.

---

## 7. Conclusion & Defect Log Update

With the completion of this task:
- **`DEF-FE-001` (Frontend Mock/Preview Modes)** is **RESOLVED**.
- All authentication and assessment workflows in the AdaptLearn user interface are live, secure, and backed by automated quality assurance tests.
- Zero mock tokens or fake sample questions remain in active application code.
