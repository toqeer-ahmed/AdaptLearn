# AdaptLearn — Alembic Database Migration Implementation & Evidence Report

**Document Reference**: `ALEMBIC-MIGRATION-2026-11-22`  
**Standard Reference**: IEEE Std 1012-2016 (V&V) / Decision D6 / SE423 Relational Architecture  
**Date**: November 22, 2026  
**Repository**: [AdaptLearn (GitHub)](https://github.com/toqeer-ahmed/AdaptLearn)  
**Branch**: `integration/m2-mustajaab`  
**Author**: Antigravity (Google DeepMind) — Lead SQA Engineer & Backend Architect  

---

## 1. Executive Summary

To satisfy the Milestone 2 persistence and database architecture criteria, version-controlled database migrations were established using **Alembic 1.20.1** and **SQLAlchemy 2.0.58**. 

Prior to this implementation, the database relied on unmanaged schema creation via `Base.metadata.create_all()`. This implementation replaces unmanaged creation with a version-controlled migration lifecycle that:
1. Replaces guesswork with an audit of all 12 persistent ORM entity models.
2. Supports the project's current SQLite configuration with batch alter table capabilities.
3. Preserves 100% architectural compatibility for future PostgreSQL deployments.
4. Avoids hardcoding or committing database credentials in configuration files.
5. Provides a non-destructive adoption procedure (`alembic stamp head`) for existing databases.
6. Increases the automated backend test suite from 233 to **241 passed tests** (100% pass rate).

---

## 2. Phase 1: Audit of Existing Persistence Architecture

### A. ORM Base & Models
All persistent models inherit from `DeclarativeBase` defined in `backend/app/db/base.py`:
- `backend/app/models/user.py`: `UserModel` (`users`)
- `backend/app/models/adaptive.py`: `CourseSettingsModel` (`course_adaptive_settings`), `StudentTopicResponseModel` (`student_topic_responses`), `CourseTopicModel` (`course_topics`)
- `backend/app/models/progress.py`: `EnrollmentModel` (`course_enrollments`), `CourseOwnerModel` (`course_owners`), `AttemptModel` (`quiz_attempts`), `QuestionStatsModel` (`course_question_stats`)
- `backend/app/models/quiz.py`: `QuestionModel` (`questions`), `QuizModel` (`quizzes`), `QuizQuestionModel` (`quiz_questions`), `AttemptAnswerModel` (`attempt_answers`)

### B. Complete Entity Schema Inventory (12 Tables)

| # | Table Name | Model Class | Primary Key | Foreign Keys / Constraints | Indexes |
| :- | :--- | :--- | :--- | :--- | :--- |
| 1 | `users` | `UserModel` | `id` (Auto-inc) | `email` Unique | `id`, `email` |
| 2 | `course_adaptive_settings` | `CourseSettingsModel` | `course_id` | Defaults for thresholds & weights | `course_id` |
| 3 | `student_topic_responses` | `StudentTopicResponseModel` | `id` (Auto-inc) | None | `student_id`, `topic_id` |
| 4 | `course_topics` | `CourseTopicModel` | `id` (Auto-inc) | JSON serialized prerequisites | `course_id`, `topic_id` |
| 5 | `course_enrollments` | `EnrollmentModel` | `id` (Auto-inc) | Unique(`student_id`, `course_id`) | `student_id`, `course_id` |
| 6 | `course_owners` | `CourseOwnerModel` | `course_id` | None | `course_id`, `instructor_id` |
| 7 | `quiz_attempts` | `AttemptModel` | `attempt_id` | None | `attempt_id`, `student_id`, `course_id`, `quiz_id` |
| 8 | `course_question_stats` | `QuestionStatsModel` | `id` (Auto-inc) | Unique(`course_id`, `question_id`) | `course_id`, `question_id` |
| 9 | `questions` | `QuestionModel` | `id` (Auto-inc) | Soft-delete `is_active` | `id`, `course_id`, `topic_id`, `is_active` |
| 10 | `quizzes` | `QuizModel` | `id` (Auto-inc) | `is_published`, `is_practice` | `id`, `course_id`, `topic_id`, `is_published` |
| 11 | `quiz_questions` | `QuizQuestionModel` | (`quiz_id`, `question_id`) | FK `quizzes.id` (CASCADE), FK `questions.id` | Composite PK |
| 12 | `attempt_answers` | `AttemptAnswerModel` | `id` (Auto-inc) | FK `questions.id` | `attempt_id`, `question_id`, `topic_id` |

---

## 3. Phase 2: Alembic Setup & Configuration

### A. Configuration Architecture
- **Root Ini File**: [`backend/alembic.ini`](file:///d:/Study%20Material/Seven%20Semester/Software%20Quality%20Assurance%20SE431/Project/backend/alembic.ini)
  - `sqlalchemy.url` is intentionally left blank to prevent accidental credential commits.
  - Script directory points to `%(here)s/alembic`.
- **Environment Driver**: [`backend/alembic/env.py`](file:///d:/Study%20Material/Seven%20Semester/Software%20Quality%20Assurance%20SE431/Project/backend/alembic/env.py)
  - Resolves database URL hierarchically:
    1. CLI argument: `-x db_url=<URL>`
    2. Config object: `config.get_main_option("sqlalchemy.url")` (for programmatic test runs)
    3. Environment variable: `DATABASE_URL`
    4. Default settings: `app.core.config.settings.DATABASE_URL`
  - Explicitly imports `app.models` to guarantee all 12 models register onto `Base.metadata` prior to schema inspection.
  - Enables `render_as_batch=True` when connecting to SQLite to ensure non-destructive table altering and foreign key constraint handling.
- **Initial Migration**: [`backend/alembic/versions/7b925b02d747_initial_schema.py`](file:///d:/Study%20Material/Seven%20Semester/Software%20Quality%20Assurance%20SE431/Project/backend/alembic/versions/7b925b02d747_initial_schema.py)
  - Full revision `7b925b02d747` establishing all 12 tables, indexes, unique constraints, and foreign key relationships.

---

## 4. Phase 3: Initial Migration Validation

A dedicated automated test suite was constructed in [`backend/tests/unit/test_migrations.py`](file:///d:/Study%20Material/Seven%20Semester/Software%20Quality%20Assurance%20SE431/Project/backend/tests/unit/test_migrations.py) to validate migrations using isolated temporary SQLite databases.

### Execution Results (8/8 Passed in 7.75s)
```text
backend\tests\unit\test_migrations.py::TestAlembicMigrationInfrastructure::test_alembic_ini_and_versions_exist PASSED
backend\tests\unit\test_migrations.py::TestAlembicMigrationInfrastructure::test_alembic_ini_contains_no_hardcoded_credentials PASSED
backend\tests\unit\test_migrations.py::TestAlembicMigrationInfrastructure::test_fresh_database_migration_to_head PASSED
backend\tests\unit\test_migrations.py::TestAlembicMigrationInfrastructure::test_migrated_schema_parity_with_orm_metadata PASSED
backend\tests\unit\test_migrations.py::TestAlembicMigrationInfrastructure::test_upgrade_head_is_idempotent PASSED
backend\tests\unit\test_migrations.py::TestAlembicMigrationInfrastructure::test_migration_downgrade_and_reupgrade_cycle PASSED
backend\tests\unit\test_migrations.py::TestExistingDatabaseHandlingAndSafety::test_existing_unmanaged_database_stamping_procedure PASSED
backend\tests\unit\test_migrations.py::TestExistingDatabaseHandlingAndSafety::test_real_developer_database_is_never_mutated PASSED
```

### Key Verification Metrics
1. **Empty Database Migration**: `alembic upgrade head` successfully created all 12 application tables + `alembic_version`.
2. **Schema Parity**: Every column, data type, nullability constraint, and primary key generated by Alembic strictly matches `Base.metadata`.
3. **Idempotency**: Running `alembic upgrade head` consecutively produces zero side effects and zero duplicate objects.
4. **Downgrade/Re-upgrade**: `alembic downgrade base` dropped all 12 application tables cleanly, and a subsequent `alembic upgrade head` restored them completely.

---

## 5. Phase 4: Existing Database Adoption Procedure

Existing installations (such as a developer's local `adaptlearn.db`) already possess the 12 application tables created under prior unmanaged runs. Direct execution of `alembic upgrade head` on such databases would fail due to existing table collisions.

### Safe Adoption Procedure (Zero Data Loss)
To bring an existing unmanaged database under Alembic version control safely without altering or deleting existing records:

```powershell
# 1. Ensure you are in the backend directory
cd backend

# 2. Stamp the database to the head revision (creates alembic_version table without running DDL)
..\backend\venv\Scripts\alembic.exe stamp head

# 3. Confirm that current version is recognized
..\backend\venv\Scripts\alembic.exe current
# Expected output: 7b925b02d747 (head)

# 4. Verify subsequent upgrade is a clean no-op
..\backend\venv\Scripts\alembic.exe upgrade head
```

This procedure was tested and validated programmatically in `test_existing_unmanaged_database_stamping_procedure`.

---

## 6. Phase 5: Regression Verification & SQA Audit

| Verification Suite | Exact Command | Execution Result |
| :--- | :--- | :---: |
| **Alembic Unit Suite** | `pytest backend/tests/unit/test_migrations.py -v` | **8/8 PASSED** (7.75s) |
| **Architecture Isolation (NFR-05)** | `pytest backend/tests/architecture/test_layers.py -v` | **11/11 PASSED** (0.05s) |
| **Full Backend Test Suite** | `pytest backend/tests -q` | **241/241 PASSED** (100.89s) |
| **Static Analysis (Ruff)** | `ruff check backend/alembic backend/app backend/tests` | **Clean (0 errors)** |
| **Git Diff Consistency** | `git diff --check` | **Clean (0 errors)** |

---

## 7. Developer & Operator Runbook

### A. Creating a New Database
```powershell
cd backend
..\backend\venv\Scripts\alembic.exe upgrade head
```

### B. Checking Current Database Revision
```powershell
cd backend
..\backend\venv\Scripts\alembic.exe current
```

### C. Creating Future Schema Migrations
```powershell
cd backend
..\backend\venv\Scripts\alembic.exe revision --autogenerate -m "add_column_to_table"
```

### D. Applying Pending Migrations
```powershell
cd backend
..\backend\venv\Scripts\alembic.exe upgrade head
```
