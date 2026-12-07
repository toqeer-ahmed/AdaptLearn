# Goal–Question–Metric (GQM) Measurement Programme

**Project:** AdaptLearn · **Course:** SE431 Milestone 3 · **Owner:** Toqeer Ahmed (SQA lead) · **Data collected:** 7 Dec 2026

Every value below comes from a tool run on a named commit or from the GitHub API. None are estimates. Commands are listed in §5 so anyone can re-run them. The final M3 values were measured on `2bea4a9`, the last M3 merge (PR #10). The FND-006 fix (PR #14) was measured on `fdbdb31`, and its values are added where they differ.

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
| M3 final (R3, R4 merged) | `2bea4a9` | 489 / 489 | 95% (2,984) |
| FND-006 fix (PR #14) | `fdbdb31` | 493 / 493 | 95% (2,994) |

Core-logic coverage at the final commit (`2bea4a9`), with the earlier `c03d184` value where it was recorded. The `adaptive_service.py` value is the post-fix value on `fdbdb31`:

| File | Final (`2bea4a9`) | Earlier (`c03d184`) |
|---|---|---|
| `engine/mastery_calculator.py` | 95% | 95% |
| `engine/mastery_policy.py` | 97% | 97% |
| `engine/recommendation_strategy.py` | 98% | 98% |
| `services/adaptive_service.py` | **96%** (`fdbdb31`; 94% on `2bea4a9`) | 98% |
| `services/analytics_service.py` | 100% | 100% |
| `services/auth_service.py` | 95% | not recorded |
| `services/course_service.py` | 91% | 91% |
| `services/learning_path_service.py` | 100% | 99% |
| `services/progress_service.py` | 98% | 100% |
| `services/quiz_service.py` | 92% | 87% |

Frontend supporting check: `npm test` gives 16 passed after DEF-M3-003 and the health-badge fix (was 4: 4 auth client, 4 progress view, 5 analytics view, 3 health view). The four original tests covered only the auth client.

M1.4 CI: GitHub Actions recorded 41 runs from 20 Nov to 7 Dec 2026 (counted before PR #14 was pushed). 40 succeeded and 1 failed, a success rate of 40/41 (98%). The single failure (21 Nov, `main`) was a test-collection error, fixed by commit `fb4d3c5`.

### Q2: Complexity and layering

| Metric | M3 baseline `c34d02e` | After R1, R2, R5 (`f60c1d4`) | Final (`2bea4a9`) | Target |
|---|---|---|---|---|
| M2.1 Functions over McCabe 10 | 3 (`get_learning_path` 19, `submit_quiz_attempt` 17, `get_current_user` 16) | 2 (R3 and R4 then open) | 0 | 0 |
| M2.2 `get_learning_path` complexity (R4) | 19 | 19 (not yet refactored) | 2 | ≤ 10 |
| M2.2 `submit_quiz_attempt` complexity (R3) | 17 | 17 (not yet refactored) | 1 | ≤ 10 |
| M2.2 `get_current_user` complexity (R2) | 16 | 6 (largest helper: 4) | 6 (measured on 2bea4a9) | ≤ 10 |
| M2.2 `setup_exception_handlers` complexity (R5) | 9 | 8 | 8 (measured on 2bea4a9) | ≤ 10 |
| M2.3 Routers importing repositories | 3 | 0 | 0 | 0 |
| Functions over McCabe 5 | 23 | not measured | 22 | n/a |

### Q3: Defect detection and closure

**M3.1** covers the 40 Fagan findings on `c03d184` (13 S1, 24 S2, 3 S3):

| Disposition | At end of M2 | At M3 (`f60c1d4`) | After FND-006 fix (`fdbdb31`) |
|---|---|---|---|
| Fixed and verified by test | 7 (FND-01, 02, 03, 05, 13, 22, 32) | 9 (+ FND-29, FND-35) | **10** (+ FND-06) |
| Partially fixed | 1 (FND-38) | 3 (+ FND-36 CI gates, FND-37 complexity gate) | 3 |
| Accepted risk | 1 (FND-04) | 1 | 1 |
| Needs clarification | 1 (FND-16) | 1 | 1 |
| Open | 30 | 26 | **25** |

**M3.2** Dynamic testing found **3 defects**, all now closed. Two came from the browser demo rehearsal: FND-006 (recommendations ignored the student; the M3 audit had wrongly listed it as fixed) and DEF-M3-003 (frontend and API field names had drifted apart). The third came from M3 failure-injection testing (`tests/integration/test_failure_injection.py`), which found **1 new defect**: a database error during authentication returned plain text instead of the JSON envelope. It was recorded as a strict `xfail` (commit `32176c1`) and fixed in the next commit (`c73215d`). It was closed within the same day and is guarded by a regression test.

**M3.3** test-first ratio:

| Period | Implementation commits | Preceded by failing test or gate | Ratio |
|---|---|---|---|
| Before M3 (20–22 Nov, all members) | 18 | 4 (all M2 quiz engine) | 22% |
| M3 final (Toqeer, Mustajaab, Hiba) | 10 (5 Toqeer original, R3, R4, FND-006 fix, 2 frontend fixes) | 10 (7 test-first: 4 original + FND-006 + 2 frontend RED commits; 1 gate-first; 2 preceded by a characterization-test commit for R3 and R4) | 100% |

## 4. Interpretation

1. **Q1, verification.** Coverage held at 94% to 95% while the codebase grew about 48%, from 2,027 to 2,994 statements (2,984 at `2bea4a9`). Tests therefore kept pace with new code. At the final commit every core-logic file is at or above 91%, well above the 60% requirement. The lowest is `course_service.py` (91%). `quiz_service.py` rose from 87% to 92%. The only failed CI run (21 Nov) was fixed by `fb4d3c5`. **Caveat:** line coverage does not prove test strength. NFR-01/02 (load) and NFR-12/13 (usability) are still not verified.
2. **Q2, maintainability.** The CI complexity gate (since `747587d`) stops new functions from exceeding 10. It caught a regression on its first day: `setup_exception_handlers` reached 11 during the R5 fix and was corrected before commit. Both hotspots are now done: R3 (`submit_quiz_attempt`, 17 to 1) and R4 (`get_learning_path`, 19 to 2). No function is over McCabe 10, and the temporary per-file ignores were removed in `2bea4a9`. Layering violations went from 3 to 0 and are now enforced by an AST test.
3. **Q3, defects.** Dynamic failure injection found a defect that the static analysis and the 40-finding inspection had both missed. That makes it a useful complementary technique. Of the 40 inspection findings, 25 are still open and 3 are partially fixed. Most are S2 issues that are retained with justification in the CAPA review. The open S1 finding FND-35 was closed in M3. The demo rehearsal (an end-to-end dynamic check) then found that FND-06 was not fixed, even though the M3 audit had said it was. Students still saw the same recommendations. The fix (`fdbdb31`) closed it. The same rehearsal also found DEF-M3-003, a frontend and API field-name mismatch that no test covered. In both cases dynamic checks caught what document review and the existing tests had missed.
4. **Process.** Test-first discipline improved sharply in M3 (22% → 100% for M3 commits). Before M3, test-first evidence came from only one member. Repository history therefore shows TDD unevenly across the team. This is recorded as a process risk.

**Actions:** R3 and R4 are done, and their temporary C901 ignores are removed (`2bea4a9`). Keep the complexity and coverage gates in CI. Triage the 25 open Fagan findings in the final CAPA review. Next steps are the MyPy migration (CAPA-M3-07) and the fix for CAPA-M3-08 (raw exception text in the quiz error response).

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
