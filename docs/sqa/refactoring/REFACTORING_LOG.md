# M3 Refactoring and Code-Smell Remediation Log

**Course link:** SE423 M3, "Refactoring & code-smell remediation". This log records each smell's before/after evidence and confirms that behaviour was preserved by the automated suite.
**Baseline:** `main` at `c34d02e` (after PR #5). Metrics come from `ruff` (McCabe C901), `grep`, `wc -l` and `pytest`. All of them were run on the commits named below.

**Detection method:** `ruff check app --select C901` at threshold 10 flagged 3 functions: `get_current_user` 16, `submit_quiz_attempt` 17 and `get_learning_path` 19. The Fagan finding FND-29 and `grep "app.repositories" app/api` flagged 3 routers that bypassed the service layer.

| ID | Smell | Location | Owner | Status | Evidence |
|---|---|---|---|---|---|
| R1 | Layer violation / inappropriate intimacy (FND-29) | `app/api/v1/endpoints/{progress,adaptive,analytics}.py` | Toqeer | Done | this file |
| R2 | Long method, McCabe 16 | `app/core/auth.py::get_current_user` | Toqeer | Done | this file |
| R3 | Long method, McCabe 17 | `app/services/quiz_service.py::submit_quiz_attempt` | Mustajaab | Done (17 → 1) | [R3_submit_quiz_attempt.md](R3_submit_quiz_attempt.md) |
| R4 | Long method, McCabe 19 | `app/services/learning_path_service.py::get_learning_path` | Hiba | Done (19 → 2) | [R4_get_learning_path.md](R4_get_learning_path.md) |
| R5 | Missing error boundary (defect found by failure injection) | `app/core/errors.py` | Toqeer | Done | this file |

To stop the smells coming back, commit `747587d` added a **complexity gate**: ruff `C90` with `max-complexity = 10` in `backend/pyproject.toml`, which runs in CI. `quiz_service.py` and `learning_path_service.py` had temporary per-file ignores. They were removed after R3 (PR #9) and R4 (PR #8) were merged, so the gate now covers all production code.

---

## R1: Routers calling the repository layer directly (FND-29)

**Problem.** The rule in AGENTS.md says that routers call services only. Three routers imported `ProgressRepository` and performed course ownership, enrolment and privacy checks themselves. As a result:
- authorization rules were duplicated across routers;
- the rules could only be tested through HTTP;
- the routers were coupled to persistence (Dependency Inversion violated, low cohesion).

**Test first (RED), commit `5cfba2e`.** A new AST test, `tests/architecture/test_layers.py::TestApiLayerBoundaries::test_api_files_do_not_import_repositories_or_models`, failed with:
```
- app/api/v1/endpoints/adaptive.py line 15: prohibited import 'app.repositories.progress_repository'
- app/api/v1/endpoints/analytics.py line 15: prohibited import 'app.repositories.progress_repository'
- app/api/v1/endpoints/progress.py line 15: prohibited import 'app.repositories.progress_repository'
1 failed, 11 passed
```

**Refactoring (GREEN), commit `767c780`.** Move Method was applied: the checks moved into `ProgressService.authorize_progress_view` / `authorize_attempt_history_view`, `AdaptiveService.authorize_instructor_course_access` / `get_recommendations_for_viewer`, and `AnalyticsService.authorize_instructor_course_access`. The services raise `PermissionError`, which keeps them free of HTTP. Routers translate it to `403` with the same message text.

Before (`progress.py`, `get_student_course_progress`):
```python
repo: Annotated[ProgressRepository, Depends(get_progress_repository)],
...
if current_user.role == "student":
    if target_student_id != current_user.user_id:
        raise HTTPException(403, "Forbidden: Student cannot access another student's progress data")
    if not repo.is_student_enrolled(student_id=target_student_id, course_id=id):
        raise HTTPException(403, "Forbidden: Student is not enrolled in this course")
elif current_user.role == "instructor":
    ...
```
After:
```python
try:
    service.authorize_progress_view(viewer_id=current_user.user_id, viewer_role=current_user.role,
                                    student_id=target_student_id, course_id=id)
except PermissionError as e:
    raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(e)) from e
```

| Metric | Before (`c34d02e`) | After (`767c780`) |
|---|---|---|
| Routers importing `app.repositories` | 3 | 0 |
| `progress.py` lines | 124 | 87 |
| `adaptive.py` lines | 145 | 124 |
| `analytics.py` lines | 95 | 86 |
| Architecture tests | 11 | 12 (all pass) |

**Behaviour preserved.** The affected suites passed unchanged: progress, adaptive, analytics, cross-module and Batch 1 security integration tests, plus the progress and analytics service unit tests (63 passed). No existing test was edited.

---

## R2: `get_current_user` long method (complexity 16)

**Problem.** One function handled header parsing, JWT decoding, dev-token parsing, environment gating, the user lookup, the active-user check and role matching. At complexity 16 it needs at least 16 basis-path tests and is hard to review for security mistakes.

**Gate first (RED), commit `747587d`.** After complexity limit 10 was enabled, `ruff check .` failed with `C901 get_current_user is too complex (16 > 10)`.

**Refactoring (GREEN), commit `d4e0d0d`.** Extract Method was applied, producing the following functions:

| Function | McCabe (after) |
|---|---|
| `get_current_user` | **6** (was 16) |
| `_extract_bearer_token` | 4 |
| `_resolve_dev_token_user` | 4 |
| `_decode_jwt_user` | 2 |
| `_load_active_user` | 2 |
| `_ensure_role_matches` | 2 |
| `_unauthorized`, `_dev_tokens_enabled` | 1 |

Status codes, `detail` messages, `WWW-Authenticate` headers and dev-token environment gating are unchanged. Two tests were added: a signed JWT without a role claim, and a signed JWT for an unknown user. The auth, security and Batch 1 suites passed (64 passed).

*Known limitation:* the `if not raw_token` branch in `_extract_bearer_token` is unreachable, because the header is stripped first. It is kept for parity and is not tested.

---

## R5: Missing error boundary for database and unexpected errors (defect)

**Found by:** the failure-injection test `test_database_lock_during_authentication_returns_json_envelope`. It was committed as `xfail(strict=True)` in commit `32176c1`. When `UserRepository.get_by_id` raised `OperationalError("database is locked")`, the client received `500 text/plain "Internal Server Error"`. NFR-14 requires the JSON error envelope instead.

**Fix, commit `c73215d`.** `app/core/errors.py` gains a `SQLAlchemyError` handler and a catch-all `Exception` handler. Both return `{"success": false, "error": {"code": 500, "message": "An internal error occurred. Please try again later."}}` and log details on the server side only. The `xfail` marker was removed, so the test is now a regression test.

The complexity gate caught `setup_exception_handlers` at 11 after the new handlers were added. The HTTP-error logging was extracted into `_log_http_error` (complexity 4), which brought `setup_exception_handlers` to 8, below the M3 baseline of 9.

**Suite after all of R1, R2 and R5:** `pytest tests` gives **439 passed**. Line coverage is 94%. `ruff check .` reports `All checks passed!` (macOS, Python 3.12, commit `c73215d`).

---

## Final result (all five refactorings merged)

Measured on `main` after PRs #8 and #9, with the temporary C901 ignores removed (macOS, Python 3.12.16, pytest 9.2.0):

| Metric | M3 baseline (`c34d02e`) | Final |
|---|---|---|
| Functions over McCabe 10 | 3 | **0** |
| Functions over McCabe 5 | 23 | 22 |
| Routers importing `app.repositories` | 3 | 0 |
| Tests | 429 passed | **489 passed** |
| Line coverage | 94% (2,887 stmts) | **95%** (2,984 stmts) |

`ruff check .` reports `All checks passed!` with no per-file complexity exceptions for production code.
