# AdaptLearn — Concurrency & Race-Condition Audit Report

**Document Reference**: `CONC-AUDIT-2026-11-22`  
**Standard Reference**: IEEE Std 1012-2016 (V&V) / NFR-08 Transactional Integrity / NFR-14 Reliability  
**Date**: November 22, 2026  
**Repository**: [AdaptLearn (GitHub)](https://github.com/toqeer-ahmed/AdaptLearn)  
**Branch**: `integration/m2-mustajaab`  
**Author**: Antigravity (Google DeepMind) — Lead SQA Engineer & Backend Architect  

---

## 1. Executive Summary

A concurrency safety audit and multithreaded test suite were implemented for the integrated AdaptLearn platform. Concurrency hazards were investigated across quiz submissions, course enrollments, instructor course ownership assignments, question performance analytics aggregations, and adaptive parameter updates.

Rather than assuming thread-safety based on the use of FastAPI and SQLAlchemy, concrete multithreaded execution was conducted using Python's `concurrent.futures.ThreadPoolExecutor` against an isolated database fixture.

### Key Audit Findings & Outcomes
1. **Three Concrete Concurrency Defects Discovered**:
   - `DEF-CONC-001`: Race condition in `AdaptiveRepository.save_course_settings` during simultaneous first-time course configuration.
   - `DEF-CONC-002`: Race condition in `ProgressRepository.enroll_student` and `set_course_owner` on concurrent duplicate requests.
   - `DEF-CONC-003`: SQLite connection lock timeout contention under rapid write bursts.
2. **Targeted Fixes Applied**:
   - Implemented transactional upsert protection with automatic collision rollback and re-query mechanisms.
   - Configured SQLite connection timeout to 30.0s in `backend/app/db/session.py`.
3. **Flakiness Audited**:
   - Executed the concurrency test suite across **5 consecutive full runs**; achieved a **100% pass rate (25/25 scenarios passed, 0 failures, 0 flakiness)**.
4. **Zero Regressions**:
   - The full backend test suite expanded from 241 to **246 passed tests** in 104.16s.

---

## 2. Phase 1: Persistence & Concurrency Audit

### A. Database Session Lifecycle
- Fast-API dependency providers (`get_db`) and repository session factories (`self.session_factory()`) instantiate isolated `Session` instances per request/transaction.
- Because SQLAlchemy `Session` objects are **not thread-safe**, each concurrent worker thread in our test harness and ASGI server operates strictly within its own session context.

### B. SQLite Locking Behavior & Dialect Considerations
- SQLite employs file-level locking: only one writer transaction may modify the database at any instant.
- In default journal mode, writers block readers and readers block writers.
- By configuring Write-Ahead Logging (`PRAGMA journal_mode=WAL;`), readers do not block writers and writers do not block readers, drastically increasing concurrency throughput.
- Python `sqlite3` sets a default timeout of 5.0 seconds. Under sustained concurrent write bursts from multiple threads, threads could time out with `sqlite3.OperationalError: database is locked`.

### C. Vulnerability Analysis: Check-Then-Act Race Conditions
In traditional relational applications, patterns like:
```python
existing = session.query(Model).filter_by(...).first()
if not existing:
    session.add(Model(...))
    session.commit()
```
are vulnerable to race conditions when two threads execute the check concurrently before either thread commits.

---

## 3. Phase 2: Concurrency Test Suite Architecture

Implemented in [`backend/tests/integration/test_concurrency.py`](file:///d:/Study%20Material/Seven%20Semester/Software%20Quality%20Assurance%20SE431/Project/backend/tests/integration/test_concurrency.py):

| Scenario | Test Method | Worker Threads | Tested Behavior |
| :--- | :--- | :---: | :--- |
| **1. Multiple Independent Students** | `test_multiple_independent_students_submitting_concurrently` | 10 | 10 distinct students submitting answers simultaneously; verifies attempt counts, answer records, and question stats accuracy. |
| **2 & 3. Same Student / Duplicate Submissions** | `test_rapid_simultaneous_submissions_by_same_student` | 4 | Simulated rapid double-click submissions; verifies atomic persistence, unique attempt IDs, and correct stats counters. |
| **4. Concurrent Enrollments** | `test_concurrent_enrollment_attempts_are_idempotent` | 10 | 10 simultaneous threads enrolling the same student in the same course; verifies idempotency and zero `IntegrityError` leaks. |
| **5. Uninitialized Question Stats** | `test_concurrent_updates_to_uninitialized_question_stats` | 6 | Concurrent submissions creating `QuestionStatsModel` rows for the first time; verifies no duplicate row creation. |
| **6. Mixed Concurrent Workload** | `test_mixed_concurrent_workload_database_integrity` | 12 | Simultaneous submissions, enrollments, and adaptive parameter updates; verifies `PRAGMA integrity_check`. |

---

## 4. Phase 3 & 4: Defects Discovered, Root Causes & Fixes

### Defect 1: Race Condition in `AdaptiveRepository.save_course_settings`
- **Identifier**: `DEF-CONC-001`
- **Trigger**: Two concurrent threads saving settings for a course for the first time.
- **Observed Error**: `sqlalchemy.exc.IntegrityError: (sqlite3.IntegrityError) UNIQUE constraint failed: course_adaptive_settings.course_id`
- **Fix Implemented**:
  In [`backend/app/repositories/adaptive_repository.py`](file:///d:/Study%20Material/Seven%20Semester/Software%20Quality%20Assurance%20SE431/Project/backend/app/repositories/adaptive_repository.py#L55-L84):
  ```python
  try:
      session.commit()
  except IntegrityError:
      session.rollback()
      row = session.query(CourseSettingsModel).filter_by(course_id=course_id).first()
      if row is not None:
          # Apply parameter updates to existing row and commit
          ...
          session.commit()
  ```

### Defect 2: Race Condition in `ProgressRepository.enroll_student` and `set_course_owner`
- **Identifier**: `DEF-CONC-002`
- **Trigger**: Simultaneous enrollment requests for the same student or course ownership assignments.
- **Observed Risk**: Collision on `UniqueConstraint("student_id", "course_id")` or primary key.
- **Fix Implemented**:
  In [`backend/app/repositories/progress_repository.py`](file:///d:/Study%20Material/Seven%20Semester/Software%20Quality%20Assurance%20SE431/Project/backend/app/repositories/progress_repository.py#L74-L125):
  Wrapped commits in `try...except IntegrityError` handlers with automatic rollback, ensuring idempotent behavior without bubbling 500 errors to callers.

### Defect 3: SQLite Lock Acquisition Timeout
- **Identifier**: `DEF-CONC-003`
- **Trigger**: Default 5-second SQLite timeout under high-concurrency writes.
- **Fix Implemented**:
  In [`backend/app/db/session.py`](file:///d:/Study%20Material/Seven%20Semester/Software%20Quality%20Assurance%20SE431/Project/backend/app/db/session.py#L17-L21):
  Added `"timeout": 30.0` to `connect_args` for SQLite engine instances.

---

## 5. Phase 5: Regression & Flakiness Verification

### A. Concurrency Flakiness Stress Test (5 Repeated Consecutive Runs)
Command:
```powershell
$env:PYTHONPATH="backend"
1..5 | ForEach-Object { .\backend\venv\Scripts\python.exe -m pytest backend/tests/integration/test_concurrency.py -q }
```
Results:
- **Run 1**: 5 passed in 3.72s
- **Run 2**: 5 passed in 4.27s
- **Run 3**: 5 passed in 4.42s
- **Run 4**: 5 passed in 4.53s
- **Run 5**: 5 passed in 10.52s
- **Flakiness Assessment**: **0% (25/25 test scenario executions succeeded cleanly)**.

### B. Full Test Suite Regression
- Command: `pytest backend/tests -q`
- Result: **246/246 PASSED** in 104.16s (100% pass rate).
- Test Distribution:
  - Architecture Isolation: 11 passed
  - Concurrency Suite: 5 passed
  - Integration Suite: 39 passed
  - Unit Suite: 183 passed
  - Migration Suite: 8 passed

### C. Static Analysis & Git Cleanliness
- **Ruff Check**: `ruff check backend/alembic backend/app backend/tests` $\rightarrow$ **All checks passed (0 errors)**.
- **Git Diff Check**: `git diff --check` $\rightarrow$ **Clean (0 errors, 0 merge markers)**.

---

## 6. Residual Risks & Production Recommendations

1. **SQLite Database Concurrency Ceiling**:
   - SQLite is suitable for single-node development, testing, and moderate concurrency workloads.
   - For multi-instance cloud deployments (Kubernetes / ECS) with hundreds of simultaneous student submissions, migrating to PostgreSQL (as enabled by Alembic in Milestone 2) is recommended to leverage row-level locking (`SELECT ... FOR UPDATE`) and connection pooling (`QueuePool`).
2. **Duplicate Submit Prevention**:
   - While rapid identical submissions are now persisted with transaction consistency without table corruption, implementing a client-side submission debounce or idempotency key header (`Idempotency-Key: <UUID>`) is recommended in Milestone 3 to prevent accidental multi-clicks from generating multiple distinct attempts.
