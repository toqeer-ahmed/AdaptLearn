# Software Risk Register

> **Document Status**: Active / Updated Baseline<br>
> **Project**: AdaptLearn<br>
> **Course**: Software Quality Assurance (SE431)<br>
> **Last Evaluated**: Sprint 2 / Milestone 2 Transition<br>
> **Evaluation Basis**: Real Implementation Status (246 Passing Automated Tests)

---

## 1. Risk Evaluation Criteria

### Probability Scale
- **High (H)**: Greater than 70% probability of occurrence.
- **Medium (M)**: 30% to 70% probability of occurrence.
- **Low (L)**: Less than 30% probability of occurrence.

### Impact Scale
- **High (H)**: Severe disruption to project schedule, core architecture, or grading criteria.
- **Medium (M)**: Moderate disruption requiring rework or alternative implementation.
- **Low (L)**: Minor inconvenience with negligible impact on core deliverables.

### Risk Level Matrix

| Probability \ Impact | Low (L) | Medium (M) | High (H) |
| :---: | :---: | :---: | :---: |
| **High (H)** | Medium | High | **Critical** |
| **Medium (M)** | Low | Medium | **High** |
| **Low (L)** | Low | Low | **Medium** |

---

## 2. Risk Log Table

| Risk ID | Description & Rationale | Probability | Impact | Risk Level | Mitigation Strategy | Owner | Status |
| :---: | :--- | :---: | :---: | :---: | :--- | :---: | :---: |
| **RSK-001** | **Database environment inconsistency across team machines**<br>_Rationale_: Unit and integration tests currently execute successfully against isolated in-memory repository doubles. When transitioning to persistent PostgreSQL (required for NFR-01, NFR-08, NFR-09, and NFR-21), differing local PostgreSQL configurations or Docker daemon availability across Windows/macOS could cause environment drift. | Medium | High | **Medium** | Implemented SQLAlchemy 2.0 ORM with local SQLite file-backed repository storage (`adaptlearn.db`) in Task COMMIT-04, eliminating Docker requirement for local development/testing while maintaining dialect-agnostic PostgreSQL compatibility. | Core Lead | **Mitigated** |
| **RSK-002** | **Inter-module API contract misalignment (M2, M3, M5)**<br>_Rationale_: Previous risk was high before data models were implemented. With Module 2 integrated on `integration/m2-mustajaab`, full quiz-to-mastery and progress/analytics data pipelines are verified end-to-end. | Low | High | **Low** | Strict schema-first validation enforced via Pydantic models in `backend/app/schemas/` and verified across 8 cross-module tests in `test_m2_m3_integration.py`. | Mustajaab / Toqeer | **Mitigated** |
| **RSK-003** | **Unintended credential or secret leak in public repository**<br>_Rationale_: Secret keys, JWT signatures, or database passwords committed to Git would compromise security (NFR-03, NFR-07). | Low | High | **Medium** | Strict `.gitignore` policy excluding `.env*` files; configuration loaded exclusively via Pydantic `BaseSettings` with safe defaults; pre-commit verification. | All Team Members | **Mitigated** |
| **RSK-004** | **Scope creep beyond semester timeline**<br>_Rationale_: Attempting excessive bonus features (e.g., complex distributed brokers, external LLM integration) risks jeopardizing mandatory rubric requirements. | Medium | Medium | **Medium** | Strictly enforce M1 baseline requirements (`docs/requirements.md`); reject features outside confirmed specifications; require formal Change Requests for additions. | Team Lead | **Open** |
| **RSK-005** | **Unapproved Change Requests (CR-01 Observer, CR-02 Background Jobs) blocking advanced rubric deliverables**<br>_Rationale_: Tasks M5 P-03 (asynchronous report generation jobs) and M5 P-04 (Observer pattern for analytics cache invalidation) depend on change requests CR-01 and CR-02, which remain in `Proposed` status in `docs/decisions.md`. In accordance with `AGENTS.md` Rules 5 & 8, implementation was halted at the approval gate. If team consensus or instructor approval is delayed, planned bonus deliverables cannot proceed. | Low | Medium | **Low** | Adopted and implemented GoF Factory Method pattern for recommendation strategies in Task COMMIT-05, directly satisfying the SE423 Creational Design Pattern rubric requirement without unapproved external dependencies. | Toqeer Ahmed | **Mitigated** |
| **RSK-006** | **Module dependency on M2 Quiz Attempt submission trigger for mastery recalculation**<br>_Rationale_: FR-16 specifies that mastery recalculation occurs after each submitted attempt. Module 2 (`QuizService.submit_quiz_attempt`) is now integrated, verified, and invokes `AdaptiveService.record_quiz_submission` and `AdaptiveService.recalculate_course_mastery` in an atomic transaction. | Low | High | **Low** | Verified end-to-end in `test_m2_m3_integration.py` (`test_full_m2_to_m3_mastery_and_m5_progress_pipeline`). Blocker DEF-MOD-001 resolved on `integration/m2-mustajaab` pending final `main` merge. | Mustajaab / Toqeer | **Mitigated** |
| **RSK-007** | **CLI test execution PYTHONPATH misconfiguration**<br>_Rationale_: Running `pytest` from the workspace root without explicitly setting `PYTHONPATH=backend` on Windows causes `ModuleNotFoundError: No module named 'app'`, leading to false-negative test failures during evaluation. | Medium | Low | **Low** | Document standard invocation commands (`$env:PYTHONPATH='backend'; pytest backend/tests`) in `docs/sqa/verification_validation_plan.md` and repository `README.md`. | Toqeer Ahmed | **Mitigated** |
| **RSK-008** | **SQLite single-writer lock contention under sustained concurrent write bursts**<br>_Rationale_: SQLite serializes writes with a single database-level lock. Under bursts of simultaneous student quiz submissions and enrollments, threads can experience `database is locked` OperationalErrors if timeout thresholds are inadequate. | Low | Medium | **Low** | Configured `timeout: 30.0` in SQLite engine `connect_args` (`backend/app/db/session.py`), verified clean execution under 12-thread mixed workload in `test_concurrency.py` (DEF-CONC-003 resolved). | Toqeer Ahmed | **Mitigated** |
| **RSK-009** | **Unmanaged legacy database schema collisions during Alembic deployment**<br>_Rationale_: Pre-existing development databases initialized without Alembic lack the `alembic_version` table. Running `alembic upgrade head` causes table creation collisions. | Low | Medium | **Low** | Configured and documented `alembic stamp head` baseline workflow; verified clean upgrade/downgrade and idempotent migration execution in `test_migrations.py` (NFR-21). | Toqeer Ahmed | **Mitigated** |
| **RSK-010** | **Check-then-insert race conditions on first-time resource initialization**<br>_Rationale_: Concurrent requests attempting to configure course adaptive settings or enroll students execute check-then-insert simultaneously, causing `IntegrityError` collisions on the losing thread. | Low | High | **Low** | Implemented transactional catch-and-retry/upsert handling with session rollback in `AdaptiveRepository` and `ProgressRepository`; verified zero flakiness in `test_concurrency.py` (DEF-CONC-001, DEF-CONC-002 resolved). | Toqeer Ahmed | **Mitigated** |
---

## 3. Status Definitions

- **Open**: Active risk actively monitored; ongoing mitigation actions in place.
- **Mitigated**: Preventive measures executed; residual risk reduced to an acceptable operational threshold.
- **Occurred**: Risk materialized into an active issue or defect requiring escalation.
- **Closed**: Risk is no longer applicable to the project lifecycle.

---

## 4. Risk Review & Escalation Schedule

- **Sprint Reviews**: Risks re-evaluated at the close of every milestone transition.
- **Trigger-Based Escalation**: If any Open risk escalates to **Critical** (High Probability + High Impact), an immediate team sync is required within 24 hours to execute contingency plans.
