# Milestone 3 Final Quality Audit and CAPA Closure

**Project:** AdaptLearn · **Course:** SE431 M3, "Final audit & CAPA closure" · **Auditor:** Toqeer Ahmed (SQA lead) · **Date:** 7 Dec 2026
**System audited:** `main` after PRs #5 to #13, plus fix PR #14 (FND-006 and DEF-M3-003 fixes). Final build measured at `2bea4a9`; re-measured at `fdbdb31` after the fixes

**Independence note:** the auditor is also the author of M3 and M5, and of the R1, R2 and R5 changes. Every closure below is therefore backed by an automated test or a tool run, not by the auditor's judgement. Mustajaab and Hiba review this audit through the PR that adds it.

---

## 1. Scope and method

The audit reviewed every earlier quality finding source against the final build:

| Source | Artefact | How it was re-checked in M3 |
|---|---|---|
| Fagan-style inspection (40 findings, commit `c03d184`) | [fagan_findings_reconciliation.md](fagan_findings_reconciliation.md) | Each closed item re-verified by its regression test on the M3 build |
| Defect log (IEEE 1044) | [defect_log.md](defect_log.md) | Status reconciled with code and tests |
| CAPA log | [capa_log.md](capa_log.md) | Had 0 records while the defect log cited 22 CAPA IDs. Reconciled in §3 |
| Static analysis | [static_analysis_report.md](static_analysis_report.md) | Ruff, the new C901 gate and MyPy re-run |
| Testing | [test_execution_report.md](test_execution_report.md) | Full suite with coverage; new failure-injection suite. Refreshed by Mustajaab Ul Fida Qadri. This audit cites only its totals (493 passed, 95%) |
| M2 reports vs repository | `docs/milestone2/*` | Claims checked against files and commits (§4) |

## 2. Re-verification results on the final build

| Check | Command | Result |
|---|---|---|
| Backend tests | `pytest tests -q --cov=app` | **493 passed**, 0 failed, 95% line coverage (2,994 statements) on `fdbdb31` |
| Lint | `ruff check .` | All checks passed |
| Complexity gate | ruff C90, max 10 (CI) | Passes with no per-file ignores (removed in `2bea4a9`). 0 functions over McCabe 10 |
| Architecture | `tests/architecture/test_layers.py` | 12 passed (engine isolation; routers do not import repositories or models) |
| Frontend | `oxlint src` / `npm test` / `vite build` | 0 warnings, 0 errors / **16 passed** (4 auth client, 4 progress view, 5 analytics view, 3 health view) / built |
| CI | GitHub Actions on PR #6 branch push | Passed |
| MyPy | `mypy app` (mypy 2.4.1) | 81 errors. See CAPA-M3-07 |

## 3. Consolidated CAPA register

**Status values:** **Closed** (fix plus passing test), **Retained-Open** (justification given), **Accepted risk**.

### 3.1 CAPAs carried from M2 (IDs as cited in the defect log)

| CAPA | Defect / finding | Status at M3 | Verification evidence / justification |
|---|---|---|---|
| CAPA-AUTH-001..003 | Token contract, signed JWT, bcrypt | Closed (M2) | `test_auth.py`, `test_security_auth.py` pass on M3 build |
| CAPA-DATA-001, CAPA-ARCH-001, CAPA-DOC-001, CAPA-CI-001 | Persistence, layering, docs, CI collection | Closed (M2) | `test_persistence.py`, `test_layers.py`, CI green |
| CAPA-FND-001/002/003/005/013 | Batch 1 security (adaptive auth, dev tokens, seeding, quiz question validation, enrolment privacy) | Closed (M2), re-verified M3 | `test_batch1_security.py` passes. FND-05 validation was re-applied after the PR #5 merge conflict and is covered by `TestFND05QuizQuestionValidation` |
| CAPA-FND-035 | `/auth/me` returned a synthetic profile for a missing user (S1) | **Closed in M3** | RED `b0138ae` → fix `f60c1d4`; `TestFND35AuthMeMissingUser` |
| CAPA-MOD-001 | M1 course management not merged | **Closed in M3** | PR #5; FR-04..07 tests (`test_course_api.py`, `test_course_service.py`) pass |
| CAPA-FE-001 | Assessment view "preview mode" | **Closed in M3 (re-classified)** | Code review found that `AssessmentView.jsx` already calls the live quiz API (list, start, submit, results). The M2 report understated it. To be confirmed in the demo rehearsal |
| CAPA-FND-006 | Recommendations ignore `student_id` | **Closed in M3** | S2. Found in the demo rehearsal (demo seed on a fresh database). RED `47452fe` → fix `fdbdb31` (PR #14). Test file `tests/unit/test_personalized_recommendations.py`, class `TestRecommendationsArePersonalized`. The instructor view stays course-level by design. Correction: the earlier audit text said students already received their own recommendations through `get_recommendations_for_viewer`. That claim was wrong and was corrected after the rehearsal |
| CAPA-FND-007, 008, 011 | Score denominator counts soft-deleted questions; `has_quiz_questions` table; idempotency key ignored | Retained-Open | S2, quiz module. Owner Mustajaab. Not fixed during R3, which is behaviour-preserving by definition. The fix is a separate change after R3, so the refactoring and the behaviour change stay separately verifiable |
| CAPA-FND-009, 010, 012 | `order_index` default; inactive-prerequisite mismatch; `QuestionUpdate` validator | Retained-Open | S2, data validation. Owners Hiba and Mustajaab. No M3 evidence of user impact on the happy path. Each needs a failing test first |

### 3.2 CAPAs raised in M3

| CAPA | Finding (source) | Root cause (5 Whys, summarised) | Corrective action | Preventive action | Status |
|---|---|---|---|---|---|
| CAPA-M3-01 | Two divergent code lines: M2 hardening uncommitted locally; M1/M4 only on `main` (assessment) | Work was integrated by "copying into a local workspace" instead of PRs. There was no rule that all work is pushed, and CI only ran on `main` | PR #5: 7 commits pushed, 14 conflicts resolved | CI now runs on every branch push; SQAP §4.4 merge policy; `.gitattributes` removes CRLF churn | **Closed** |
| CAPA-M3-02 | Alembic head did not create `courses`, `topics`, `topic_prerequisites` (assessment) | M1 models were merged without a migration. The parity test only checked a hard-coded table list | Migration `64efac80ab14` | `test_migrations_at_head_match_orm_with_no_pending_changes` uses Alembic autogenerate, so any future unmigrated model fails CI | **Closed** |
| CAPA-M3-03 | FND-29: routers import repositories | No automated check enforced the router rule (only the engine rule was tested) | R1 refactoring (`767c780`) | New AST test (`5cfba2e`) fails on any router importing `app.repositories` or `app.models` | **Closed** |
| CAPA-M3-04 | FND-37: high complexity (`get_current_user` 16, `submit_quiz_attempt` 17, `get_learning_path` 19) | There was no complexity threshold in lint or CI | R2 (`d4e0d0d`, 16 → 6); R3 (PR #9, 17 → 1); R4 (PR #8, 19 → 2). Each refactoring has characterization tests (20 for R3, 29 for R4) | Ruff C90 gate (max 10) in CI (`747587d`). Caught a regression on day one (§ R5 in refactoring log). Temporary per-file ignores removed in `2bea4a9`; 0 functions over McCabe 10 | **Closed** (fix plus passing tests) |
| CAPA-M3-05 | Database error during authentication returned plain-text 500 (failure injection) | Exception handlers only covered `HTTPException` and validation errors. Failure paths were never tested | `SQLAlchemyError` and catch-all handlers (`c73215d`) | `test_failure_injection.py` (7 tests) runs in CI | **Closed** |
| CAPA-M3-06 | FND-36: CI lacked lint and coverage | The original workflow only ran pytest and build | CI has ruff, a coverage gate of 60%, oxlint and frontend tests (`68e85a4`) | Gates are documented in SQAP §4.3. Unpinned `requirements.txt` remains | **Partially closed** |
| CAPA-M3-07 | MyPy: 81 errors vs "0" claimed in the M2 report | Legacy `Column()` declarations, and the M2 claim was not re-run (it was "reported", not "verified") | None yet | Report provenance rule: only claims re-run in the same session are labelled "verified" | **Retained-Open**: migration to `Mapped[...]` deferred post-M3, with no runtime impact |
| CAPA-M3-08 | Quiz submission error `detail` includes the raw exception text (`{exc!s}`), so internal details are disclosed (failure-injection observation) | The handler formats the exception into the client message | Owner Mustajaab. Deliberately not changed in R3 (behaviour-preserving). Still open: return a generic message and log details | The R5 envelope pattern is the reference | **Retained-Open** (S2, information disclosure) |
| CAPA-M3-09 | `main` has no branch protection, so the CI gate is not technically enforced (GitHub API) | Repository created without protection rules | Branch protection on `main` requiring both CI checks (GitHub API, 7 Dec 2026) | Review approval and admin enforcement not required; recorded in SQAP §6.3 | **Closed** |
| CAPA-M3-10 | DEF-M3-003: frontend read field names the progress and analytics APIs do not return (dashboard "0 of 0 topics", "NaN%", empty roster, analytics page crash). Found in the browser demo rehearsal | Frontend and backend field names drifted. No test checked the frontend against real API response shapes; the 4 existing frontend tests covered only the auth client | RED `ef044df`, `b21fa39` (tests first); GREEN `ae04c71`, `ccc01b7`. Field mapping moved into pure helpers `frontend/src/utils/progressView.js` and `analyticsView.js`. `npm test` 16 passed (was 4); oxlint 0/0; build OK; browser check. Same rehearsal, same defect class: the System Diagnostics badge read `health.status === 'ok'` but `/health` returns `healthy`, so it always showed CHECKING (RED `99d1920`, GREEN `111ce2a`). Stale module status text was corrected in `111ce2a`. Raw `$N$` LaTeX in adaptive settings labels was removed in `14f3d0f` | View-model helpers are tested against response shapes captured from the live API | **Closed** |

### 3.3 Fagan findings, final disposition (40)

| Disposition | M2 | M3 | IDs changed in M3 |
|---|---|---|---|
| Fixed and verified | 7 | **10** | FND-29, FND-35, FND-06 |
| Partially fixed | 1 | **3** | FND-36 (CI), FND-37 (complexity) |
| Accepted risk | 1 | 1 | — |
| Needs requirement clarification | 1 | 1 | — |
| Retained-Open with justification | 30 | **25** | — |

The 25 retained items are S2 or S3. None is S1. They are grouped in [fagan_findings_reconciliation.md](fagan_findings_reconciliation.md) with batch schedules. They are retained because M3 time was spent on integration, the mandatory refactorings, and the S1 finding.

## 4. Documentation-versus-repository audit

| M2 claim | Finding | Action |
|---|---|---|
| `backend/app/engine/exceptions.py` exists | File does not exist | Corrected in the M3 reports |
| Course/learning-path files present on the reported branch | Present only on `main` until PR #5 | Resolved by PR #5 |
| MyPy 0 issues | 81 on re-run | CAPA-M3-07 |
| RTM and risk register "246 tests" vs report "260" | Stale headers and stale records | Refreshed in PR #11 (Hiba Zulfiqar): 21 risks, 47 RTM rows |
| Assessment view "mock mode" | Uses the live API | CAPA-FE-001 re-classified |

## 5. Final quality status

- **Meets M3 gates:** all tests pass (493), coverage 95% (≥ 60% required), lint and complexity gates in CI with no per-file ignores, layering enforced, no open S1 defects, refactoring evidence for R1 to R5, CI green.
- **Known open items (disclosed):** 25 S2/S3 Fagan findings; MyPy typing debt; no load or usability testing (NFR-01, 02, 12, 13); SQLite only; no formal Fagan meeting; branch protection does not require review approval.
- **Conclusion:** the system is fit for academic M3 submission and demonstration. It is **not** production-ready, which is consistent with SQAP §5.1.3.
