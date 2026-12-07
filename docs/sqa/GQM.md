# Goal–Question–Metric (GQM) Measurement Programme

**Project:** AdaptLearn · **Course:** SE431 Milestone 3 · **Owner:** Toqeer Ahmed (SQA lead) · **Data collected:** 7 Dec 2026

Every value below comes from a tool run on a named commit or from the GitHub API. None are estimates. Commands are listed in §5 so anyone can re-run them. Values marked *(final)* are refreshed after the last M3 merge.

---

## 1. Goal

| Element | Value |
|---|---|
| **Analyse** | the AdaptLearn backend and its development process |
| **For the purpose of** | evaluating and improving |
| **With respect to** | reliability (verified correctness and defect closure) and maintainability (structural complexity, layering) |
| **From the viewpoint of** | the development team and the SQA lead |
| **In the context of** | a 3-person student team, M2 → M3, FastAPI/SQLite system with 5 modules |

## 2. Questions and metrics

| Question | Metric | Definition |
|---|---|---|
| **Q1.** How thoroughly is the core business logic verified by automated tests, and is that holding as the system grows? | M1.1 Test count and pass rate | `pytest` summary per baseline |
| | M1.2 Line coverage, overall | `pytest-cov` TOTAL over `backend/app` |
| | M1.3 Line coverage, core logic | per-file coverage of `app/engine/*` and `app/services/*` |
| | M1.4 CI success rate | successful / completed GitHub Actions runs |
| **Q2.** Is structural complexity under control, and do the layering rules hold? | M2.1 Functions over McCabe 10 | `ruff --select C901` (threshold 10) |
| | M2.2 Max McCabe complexity of refactored functions | ruff C901, threshold 1 |
| | M2.3 Layer violations | routers importing `app.repositories` / `app.models` (AST test) |
| **Q3.** Are defects found early, and are they closed with verification? | M3.1 Fagan findings by disposition | from `fagan_findings_reconciliation.md` plus M3 fixes |
| | M3.2 Defects found by M3 dynamic testing, and closure | failure injection and regression tests |
| | M3.3 Test-first ratio | implementation commits immediately preceded by a failing test or gate commit / all implementation commits |

## 3. Data collected

### Q1: Verification thoroughness

| Baseline | Commit | Tests passed / total | Line coverage (stmts) |
|---|---|---|---|
| M2 local hardening (not on GitHub) | `ca4887c` + uncommitted | 260 / 260 | 94% (2,027) |
| M2 `main` (M1 + M4 + M2) | `c03d184` | 374 / 374 | 94% (2,725) |
| M3 integration (PR #5) | `c34d02e` | 429 / 429 | 94% (2,887) |
| M3 quality work (PR #6 head) | `f60c1d4` | 440 / 440 | 94% (2,936) |

Core-logic coverage was measured at `c03d184` and at the M3 baseline (engine files are unchanged since):

| File | Coverage |
|---|---|
| `engine/mastery_calculator.py` | 95% |
| `engine/mastery_policy.py` | 97% |
| `engine/recommendation_strategy.py` | 98% |
| `services/adaptive_service.py` | 98% |
| `services/analytics_service.py` | 100% |
| `services/progress_service.py` | 100% |
| `services/course_service.py` | 91% |
| `services/learning_path_service.py` | 99% |
| `services/quiz_service.py` | 87% |

M1.4 CI: GitHub Actions recorded 16 runs from 20 Nov to 7 Dec 2026. 13 succeeded, 1 failed, and 2 were still in progress when collected. That gives a success rate of 13/14 completed runs (93%). The single failure (21 Nov, `main`) was a test-collection error, fixed by commit `fb4d3c5`.

### Q2: Complexity and layering

| Metric | M3 baseline `c34d02e` | After R1, R2, R5 (`f60c1d4`) | Target |
|---|---|---|---|
| M2.1 Functions over McCabe 10 | 3 (`get_learning_path` 19, `submit_quiz_attempt` 17, `get_current_user` 16) | 2 (R3/R4 in progress) | 0 |
| M2.2 `get_current_user` complexity | 16 | 6 (largest helper: 4) | ≤ 10 |
| M2.2 `setup_exception_handlers` complexity | 9 | 8 | ≤ 10 |
| M2.3 Routers importing repositories | 3 | 0 | 0 |
| Functions over McCabe 5 | 23 | *(final)* | n/a |

### Q3: Defect detection and closure

**M3.1** covers the 40 Fagan findings on `c03d184` (13 S1, 24 S2, 3 S3):

| Disposition | At end of M2 | At M3 (`f60c1d4`) |
|---|---|---|
| Fixed and verified by test | 7 (FND-01, 02, 03, 05, 13, 22, 32) | 9 (+ FND-29, FND-35) |
| Partially fixed | 1 (FND-38) | 3 (+ FND-36 CI gates, FND-37 complexity gate) |
| Accepted risk | 1 (FND-04) | 1 |
| Needs clarification | 1 (FND-16) | 1 |
| Open | 30 | 26 |

**M3.2** M3 failure-injection testing (`tests/integration/test_failure_injection.py`) found **1 new defect**: a database error during authentication returned plain text instead of the JSON envelope. It was recorded as a strict `xfail` (commit `32176c1`) and fixed in the next commit (`c73215d`). It was closed within the same day and is guarded by a regression test.

**M3.3** test-first ratio:

| Period | Implementation commits | Preceded by failing test or gate | Ratio |
|---|---|---|---|
| Before M3 (20–22 Nov, all members) | 18 | 4 (all M2 quiz engine) | 22% |
| M3 to date (Toqeer) | 5 | 5 (4 test-first, 1 gate-first) | 100% |

## 4. Interpretation

1. **Q1, verification.** Coverage stayed at 94% while the codebase grew 45%, from 2,027 to 2,936 statements. Tests therefore kept pace with new code. Every core-logic file is at or above 87%, well above the 60% requirement. The lowest is `quiz_service.py` (87%). Its uncovered lines are mostly defensive 404/400 branches, which fall within the scope of R3. CI has been green on every run since 21 Nov. **Caveat:** line coverage does not prove test strength. NFR-01/02 (load) and NFR-12/13 (usability) are still not verified.
2. **Q2, maintainability.** The CI complexity gate (since `747587d`) stops new functions from exceeding 10. It caught a regression on its first day: `setup_exception_handlers` reached 11 during the R5 fix and was corrected before commit. The two remaining hotspots are owned and scheduled (R3 and R4). Layering violations went from 3 to 0 and are now enforced by an AST test.
3. **Q3, defects.** Dynamic failure injection found a defect that the static analysis and the 40-finding inspection had both missed. That makes it a useful complementary technique. Of the 40 inspection findings, 26 are still open and 3 are partially fixed. Most are S2 issues that are retained with justification in the CAPA review. The open S1 finding FND-35 was closed in M3.
4. **Process.** Test-first discipline improved sharply in M3 (22% → 100% for M3 commits). Before M3, test-first evidence came from only one member. Repository history therefore shows TDD unevenly across the team. This is recorded as a process risk.

**Actions:** finish R3 and R4 and remove their temporary C901 ignores. Re-measure Q2 at the final merge. Keep the complexity and coverage gates in CI. Triage the 28 open Fagan findings in the final CAPA review.

## 5. Reproduction commands

```bash
cd backend
pytest tests -q --cov=app --cov-report=term                 # M1.1–M1.3
ruff check app --select C901 --no-cache                     # M2.1
ruff check app --select C901 --no-cache --config 'lint.mccabe.max-complexity=1'   # M2.2
pytest tests/architecture -q                                # M2.3
gh run list --repo toqeer-ahmed/AdaptLearn --limit 100 --json conclusion   # M1.4
git log --no-merges --reverse --format='%h %an %s'          # M3.3
```
