# Software Risk Register (Final M1 to M3)

> **Document Status**: Final M3 Baseline<br>
> **Project**: AdaptLearn<br>
> **Course**: Software Quality Assurance (SE431)<br>
> **Last Evaluated**: Milestone 3 (7 Dec 2026)<br>
> **Evaluation Basis**: 493 passing tests, 95% line coverage (`fdbdb31`)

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

## 2. Risk Register

**How to read the columns**

- **Probability, Impact, Priority** show the current (M3) evaluation.
- **M1 rating** is the Likelihood / Impact from the M1 initial register (M1 Table 12). Where a risk has no M1 ID, the cell says "n/a (new in M2)" or "n/a (new in M3)".
- **M2 rating** is the Probability / Impact / Level from the M2 register. Where a risk was not in the M2 register, the cell says "n/a (new in M3)".
- **M3 rating** is the same evaluation as the current columns, shown again so the three ratings can be compared side by side.
- Ratings are the team's judgement, applied with the scales in Section 1.
- Owners are named team members, using the roles in the M3 report, section 7.2.

| ID | Risk | Category | Probability | Impact | Priority | Mitigation | Owner | M1 rating | M2 rating | M3 rating | Current status | Residual risk | Mitigation effectiveness (evidence) |
| :---: | :--- | :---: | :---: | :---: | :---: | :--- | :--- | :--- | :--- | :--- | :--- | :---: | :--- |
| **RSK-001** | **Database environment inconsistency across team machines.** PostgreSQL is required for the final target, but no PostgreSQL run is recorded. | Product | Medium | High | **High** | SQLAlchemy 2.0 ORM with file-backed SQLite (`adaptlearn.db`) for local development. Code is written to be dialect-agnostic. | Toqeer Ahmed | n/a (new in M2) | Medium / High / Medium | Medium / High / High | **Open** (partly mitigated). The M2 status "Mitigated" is withdrawn. | High | Partial. The full suite runs on SQLite. The M3 report (section 8) says "PostgreSQL was not tested (RSK-001)". PostgreSQL evidence: no evidence yet. |
| **RSK-002** | **Inter-module API contract misalignment (M2, M3, M5).** | Product | Low | High | **Low** | Schema-first validation with Pydantic models in `backend/app/schemas/`. Cross-module tests in `backend/tests/integration/test_m2_m3_integration.py` (8 tests). | Mustajaab Ul Fida Qadri and Toqeer Ahmed | Medium / Medium (M1 R-02) | Low / High / Low | Low / High / Low | **Mitigated** | Low | Effective. The M2 to M3 pipeline test `test_full_m2_to_m3_mastery_and_m5_progress_pipeline` passes in the full suite run. |
| **RSK-003** | **Unintended credential or secret leak in public repository.** | Product | Low | High | **Medium** | `.gitignore` excludes `.env` and `.env.*` (lines 53 to 57). Settings load through Pydantic `BaseSettings` (NFR-20). | Toqeer Ahmed | n/a (new in M2) | Low / High / Medium | Low / High / Medium | **Mitigated** | Low | Effective for files. `git log --all -- backend/.env .env` returns no commits. A pre-commit secret scan: no evidence yet. |
| **RSK-004** | **Scope creep beyond the semester timeline.** | Project | Medium | Medium | **Medium** | Keep the M1 baseline in `docs/requirements.md`. Reject features outside it. Use formal change requests for additions. | Toqeer Ahmed | Medium / High (M1 R-01) | Medium / Medium / Medium | Medium / Medium / Medium | **Open** (M3 report, section 4.1) | Medium | Partial. CR-02 is still Proposed and not implemented (`docs/sqa/change_request_log.md`). The bonus scope is therefore not growing. |
| **RSK-005** | **Unapproved change requests (CR-01 Observer, CR-02 Background Jobs) block advanced rubric deliverables.** | Project | Low | Medium | **Low** | CR-01 (GoF Factory Method for recommendation strategies) is implemented. CR-02 is not implemented and waits for approval. | Toqeer Ahmed | Medium / Medium (M1 R-07) | Low / Medium / Low | Low / Medium / Low | **Open**. CR-01 signed off by the team lead on 7 Dec 2026. CR-02 is still Proposed. | Low | Partial. CR-01 implemented and verified per `docs/sqa/change_request_log.md`. CR-01 sign-off recorded in `docs/sqa/change_request_log.md` (7 Dec 2026). |
| **RSK-006** | **Mastery recalculation depends on the M2 quiz submission trigger.** | Product | Low | High | **Low** | `QuizService.submit_quiz_attempt` calls the adaptive services in one transaction. Verified end to end. | Mustajaab Ul Fida Qadri and Toqeer Ahmed | n/a (new in M2) | Low / High / Low | Low / High / Low | **Mitigated** | Low | Effective. Test `test_full_m2_to_m3_mastery_and_m5_progress_pipeline` passes in the full suite run. |
| **RSK-007** | **CLI test execution PYTHONPATH misconfiguration.** | Project | Medium | Low | **Low** | Standard test commands are written in `docs/sqa/verification_validation_plan.md` (lines 162 to 169). | Toqeer Ahmed | n/a (new in M2) | Medium / Low / Low | Medium / Low / Low | **Mitigated** | Low | Effective. The documented commands are in place. |
| **RSK-008** | **SQLite single-writer lock contention under concurrent write bursts.** | Product | Low | Medium | **Low** | SQLite `timeout: 30.0` in `backend/app/db/session.py` (line 20). Concurrency tests in `backend/tests/integration/test_concurrency.py` (5 tests). | Toqeer Ahmed | n/a (new in M2) | Low / Medium / Low | Low / Medium / Low | **Mitigated** | Low | Effective on SQLite. Concurrency tests pass in the full suite run. Other databases: no evidence yet. |
| **RSK-009** | **Unmanaged legacy schema collisions during Alembic deployment.** | Product | Low | Medium | **Low** | Documented `alembic stamp head` workflow. Migration `64efac80ab14` adds the M1 course tables (commit `2b7cadc`). Parity test `test_migrations_at_head_match_orm_with_no_pending_changes` (commit `f80d373`). | Toqeer Ahmed | Medium / Medium (M1 R-05) | Low / Medium / Low | Low / Medium / Low | **Mitigated** | Low | Effective. The migration test passes. |
| **RSK-010** | **Check-then-insert race conditions on first-time resource initialization.** | Product | Low | High | **Low** | Upserts with rollback in `AdaptiveRepository` and `ProgressRepository` (`session.rollback()`). | Toqeer Ahmed | n/a (new in M2) | Low / High / Low | Low / High / Low | **Mitigated** | Low | Effective. `backend/tests/integration/test_concurrency.py` passes in the full suite run. |
| **RSK-011** | **Integration drift from work on divergent code lines.** | Project | Low | High | **Medium** | PR #5 integrated 7 commits. CI runs on all branches (`68e85a4`). Alembic parity test. | Toqeer Ahmed | Medium / Low (M1 R-08) | n/a (new in M3) | Low / High / Medium | **Occurred. Mitigated** (CAPA-M3-01 and CAPA-M3-02 closed). | Low | Effective. PR #5 (`c34d02e`), `68e85a4` (`ci.yml` runs on `'**'`), `2b7cadc`, `f80d373`. See `docs/sqa/M3_final_audit.md`, section 3.2. |
| **RSK-012** | **Complexity regression (McCabe above 10).** | Product | Medium | Low | **Low** | Ruff C90 gate with `max-complexity = 10` in CI (`backend/pyproject.toml`, line 22). Refactorings R1 to R5 are all done (R3 PR #9, R4 PR #8). | Toqeer Ahmed (R1, R2, R5); Mustajaab Ul Fida Qadri (R3); Hiba Zulfiqar (R4) | n/a (new in M3) | n/a (new in M3) | Medium / Low / Low | **Mitigated** (C90 gate 747587d; R3 and R4 merged, temporary ignores removed in PR #10) | Low | Effective for the gate. `d4e0d0d` cut `get_current_user` from 16 to 6. R3 cut `submit_quiz_attempt` from 17 to 1 and R4 cut `get_learning_path` from 19 to 2. 0 functions over McCabe 10 on the final build (`ruff check app --select C901`). |
| **RSK-013** | **Static typing debt (81 MyPy errors).** | Product | Medium | Low | **Low** | Planned migration from `Column()` to `Mapped[...]` after M3. The audit reports no runtime impact. | Toqeer Ahmed | n/a (new in M3) | n/a (new in M3) | Medium / Low / Low | **Open** (CAPA-M3-07, Retained-Open) | Low | Not mitigated yet. `mypy app` gives 81 errors in `docs/sqa/M3_final_audit.md`, section 2. No corrective fix yet. |
| **RSK-014** | **No branch protection on `main`.** | Project | Low | High | **Medium** | Branch protection on `main` requires the CI checks (set 7 Dec 2026, CAPA-M3-09). | Toqeer Ahmed | Medium / Low (R-08, secondary) | n/a (new in M3) | Low / High / Medium | **Mitigated**. Residual: no required review approval; admins not bound. | Medium | Effective for CI checks. Recorded in commit `ba5188a` and `docs/sqa/M3_final_audit.md` (CAPA-M3-09). The live GitHub setting was not re-checked in this update. |
| **RSK-015** | **Internal error detail disclosed to clients.** | Product | Medium | Medium | **Medium** | Planned: return a generic message and log details on the server (CAPA-M3-08). The R5 handler pattern (`c73215d`) is the reference. | Mustajaab Ul Fida Qadri | n/a (new in M3) | n/a (new in M3) | Medium / Medium / Medium | **Open** (CAPA-M3-08, Retained-Open) | Medium | Not mitigated yet. `backend/app/services/quiz_service.py` line 573 still puts `{exc!s}` in the client message. The catch-all handler in `c73215d` covers other paths. |
| **RSK-016** | **Stale SQA records.** | Project | Medium | Medium | **Medium** | Refresh the risk register and RTM in the M3 final docs (this update). Mustajaab refreshes the test execution report. | Hiba Zulfiqar (risk register, RTM); Mustajaab Ul Fida Qadri (test execution report) | n/a (new in M3) | n/a (new in M3) | Medium / Medium / Medium | **Being closed in M3 final docs** | Low (after refresh) | Partial. The risk register and RTM are refreshed on this branch. Refresh of `test_execution_report.md`: no evidence yet. |
| **RSK-017** | **Load and usability not verified (NFR-01, NFR-02, NFR-12, NFR-13).** | Product | Medium | High | **High** | Planned: Locust load test and peer walkthrough. | Toqeer Ahmed | n/a (new in M3) | n/a (new in M3) | Medium / High / High | **Open**. Disclosed in the M3 report (section 8) and the audit (section 5). | High | Not mitigated yet. Load test results: no evidence yet. Walkthrough results: no evidence yet. The RTM marks these NFRs Not Verified. |
| **RSK-018** | **Uneven workload across the team, or a member unavailable (from M1 R-06).** Not carried into the M2 register. | Project | Medium | Medium | **Medium** | M1 plan: GitHub issues with assignees, review at each milestone, and a second reviewer per module. | Toqeer Ahmed | Medium / Medium (M1 R-06) | n/a (new in M3) | Medium / Medium / Medium | **Open** | Medium | Partial. Non-merge commit counts on this branch: toqeer-ahmed 36, mustajaab1 12, Hiba Zulfiqar 3 (51 in total). Test-first evidence came mostly from one member before M3 (`docs/sqa/GQM.md`, section 4). Issue tracking and per-module second review: no evidence yet. |
| **RSK-019** | **Mastery or recommendation logic is wrong at boundaries (from M1 R-03).** | Product | Low | High | **Medium** | Boundary tests at 0.49, 0.50, 0.79 and 0.80 (`backend/tests/unit/test_mastery_policy.py`, TC-17-1). Determinism test for NFR-10. Thresholds kept in `MasteryPolicy`. | Toqeer Ahmed | Medium / High (M1 R-03) | n/a (new in M3) | Low / High / Medium | **Mitigated** | Low | Effective for the tested boundaries. The tests pass in the full suite run. |
| **RSK-020** | **Too little time for testing (from M1 R-04).** | Project | Low | High | **Medium** | Tests written with each module. CI runs on all branches (`68e85a4`). Coverage gate in CI. | Toqeer Ahmed | High / High (M1 R-04) | n/a (new in M3) | Low / High / Medium | **Mitigated** | Low | Effective so far. Final suite: 493 passing tests and 95% line coverage (see Section 4). CI history: `docs/sqa/GQM.md`, section 3. |
| **RSK-021** | **Default threshold values give poor recommendations on real quiz data (from M1 R-09).** | Product | Medium | Low | **Low** | Thresholds are in `MasteryPolicy` and can be tuned without code changes. The values are stated as initial values in the report (assumption A-07). | Toqeer Ahmed | Medium / Low (M1 R-09) | n/a (new in M3) | Medium / Low / Low | **Open**. Quality is not validated on real data. | Low | Partial. Boundary tests pass (RSK-019). Validation on real quiz data: no evidence yet. M3 report, section 4.1 states the same gap. |

---

## 3. M1 to M3 Mapping

| M1 risk (M1 Table 12) | M1 Likelihood / Impact | Register ID | Status at M3 | Note |
| :--- | :---: | :---: | :--- | :--- |
| R-01 Scope grows beyond the semester | Medium / High | RSK-004 | Open | Same as M3 report, section 4.1. |
| R-02 Frontend and backend do not fit | Medium / Medium | RSK-002 | Mitigated | Same as M3 report, section 4.1. |
| R-03 Mastery or recommendation logic wrong at boundaries | Medium / High | RSK-019 | Mitigated | M3 report section 4.1 gives boundary tests but no RSK ID. RSK-019 is added here. |
| R-04 Too little time for testing | High / High | RSK-020 | Mitigated | M3 report section 4.1 gives CI on every branch but no RSK ID. RSK-020 is added here. |
| R-05 Database schema changes late | Medium / Medium | RSK-009 | Mitigated | Same as M3 report, section 4.1. |
| R-06 Uneven workload | Medium / Medium | RSK-018 | Open | Not carried into the M2 register. Added as a risk row here. |
| R-07 Requirements change | Medium / Medium | RSK-005 | Open | Same link as M3 report, section 4.1. |
| R-08 Merge conflicts or broken main | Medium / Low | RSK-011 (also RSK-014) | Mitigated | RSK-011 covers integration drift. RSK-014 covers branch protection. |
| R-09 Thresholds poor on real data | Medium / Low | RSK-021 | Open | M3 report section 4.1 gives boundary tests but no RSK ID. RSK-021 is added here. |

M2 register items RSK-001 to RSK-010 keep their IDs. RSK-011 to RSK-017 are the final IDs for the M3 additions in `docs/milestone3/SE431_Milestone3_Report.md`, section 4.3. RSK-018 to RSK-021 are added in this register.

Status changes from the M2 register:
- **RSK-001** moves from Mitigated to Open. PostgreSQL has not been tested.
- **RSK-005** moves from Mitigated to Open. CR-01 is now signed off (7 Dec 2026), but CR-02 is still Proposed.

Accepted prototype risk (not renumbered): **SEC-RSK-001** (open registration role selection, FND-04 / DEF-FND-004). It is recorded in `docs/sqa/SQAP.md` (line 223), `docs/sqa/defect_log.md` (DEF-FND-004), and `docs/milestone2/SE431_Milestone2_Report.md`. It is an accepted academic prototype risk per FR-01. Production hardening is outside this register.

---

## 4. Evaluation Basis

- **Test count**: 493 passing tests (`pytest tests -q -p no:cacheprovider` in `backend/`).
- **Line coverage**: 95%.
- **Historic values** (for reference only): 260 tests (local M2 hardening), 374 (M2 main, `c03d184`), 429 (PR #5, `c34d02e`), 440 (PR #6, `f60c1d4`). Coverage was 94% at each of these points.

---

## 5. Risk Level Summary (M3)

| Priority | Count | Risk IDs |
| :--- | :---: | :--- |
| Critical | 0 | none |
| High | 2 | RSK-001, RSK-017 |
| Medium | 9 | RSK-003, RSK-004, RSK-011, RSK-014, RSK-015, RSK-016, RSK-018, RSK-019, RSK-020 |
| Low | 10 | RSK-002, RSK-005, RSK-006, RSK-007, RSK-008, RSK-009, RSK-010, RSK-012, RSK-013, RSK-021 |

Priority is the current M3 evaluation only. It does not reflect status. A "Mitigated" row can still show a Medium priority (for example RSK-003 and RSK-019).

---

## 6. Status Definitions

- **Open**: Active risk actively monitored; ongoing mitigation actions in place.
- **Mitigated**: Preventive measures executed; residual risk reduced to an acceptable operational threshold.
- **Occurred**: Risk materialized into an active issue or defect requiring escalation.
- **Closed**: Risk is no longer applicable to the project lifecycle.

---

## 7. Risk Review and Escalation Schedule

- **Milestone Reviews**: Risks are re-evaluated at the close of every milestone transition. This register was last evaluated at Milestone 3 (7 Dec 2026).
- **Trigger-Based Escalation**: If any Open risk escalates to **Critical** (High Probability and High Impact), an immediate team sync is required within 24 hours to execute contingency plans. No risk is Critical in this evaluation.
