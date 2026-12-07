# AdaptLearn: SE431 Milestone 3 Report, Software Quality Assurance

| Item | Value |
| :--- | :--- |
| Course | SE431 Software Quality Assurance, Milestone 3 |
| Project | AdaptLearn, adaptive learning and assessment platform |
| Repository | https://github.com/toqeer-ahmed/AdaptLearn |
| Baseline | `main` after PR #11 (final). Final code measured at `2bea4a9` (PR #10). FND-006 and DEF-M3-003 fixes (PR #14) measured at `fdbdb31` |
| Team | Toqeer Ahmed (SQA lead), Mustajaab Ul Fida Qadri (test coordinator), Hiba Zulfiqar (configuration management lead) |
| Date | 7 December 2026 |

This is the cover document for the Milestone 3 quality submission. It follows the M3 SE431 rubric, one section per criterion. It summarises and links to the artefacts in `docs/sqa/` and does not reproduce them. Teammate deliverables are referenced by their final files in `docs/sqa/`.

| Rubric criterion | Weight | Section |
| :--- | :---: | :---: |
| Final IEEE 730 SQAP | 25% | 1 |
| Final test execution and coverage report | 20% | 2 |
| GQM measurement programme | 15% | 3 |
| Final risk register | 15% | 4 |
| Final audit and CAPA closure | 10% | 5 |
| Final RTM, SCM and defect traceability | 5% | 6 |
| Final presentation and individual Q&A | 10% | 7 |

---

## 1. Final IEEE 730 SQAP (25%)

### 1.1 What the SQAP contains

The SQAP (`docs/sqa/SQAP.md`, version 1.0) follows the clause structure of IEEE Std 730-2014. Its approval is pending team review through its pull request, recorded as PR approvals rather than signatures.

| SQAP section | Content |
| :--- | :--- |
| 1 Purpose and scope | Five modules, frontend, schema, tests, CI, SQA records |
| 2 Definitions | Acronyms, severities S1 to S4, V(G) limit 10 |
| 3 Reference documents | Links to every SQA artefact |
| 4 Organisation and tools | Roles and independence, product risk, tool versions, merge policy |
| 5 Activities | Product and process assurance, acceptability checklist, measurement |
| 6 Additional considerations | Deviations (6.3), CAPA loop (6.7), security (6.8) |
| 7 Records | Owner and retention for each SQA record |
| Appendix A | Traceability from the M1 outline (Section 8.1 to 8.11) |

### 1.2 Integration of M1 and M2 artefacts

The M1 report outlined an SQAP in its Section 8, when no code existed. Appendix A of the SQAP maps every M1 subsection to the final plan. The M2 artefacts are now part of the plan:

- **V&V plan:** test levels and entry and exit criteria. Its count of 246 tests predates PR #5 and is superseded.
- **RTM and risk register:** requirement links and product risks. Both were refreshed in PR #11 (Sections 4 and 6).
- **Static analysis report, Fagan reconciliation and inspection records:** tool evidence and the desk-based disposition of 40 external findings (Section 5).
- **Defect log and CAPA log:** IEEE 1044 defect records and the corrective-action framework.

### 1.3 Key commitments

| Commitment | Rule | Status at final build |
| :--- | :--- | :--- |
| Lint | `ruff check .`, zero errors (NFR-16) | Met |
| Complexity | McCabe limit 10 through Ruff C90 in CI | Met, with no per-file ignores (removed in `2bea4a9` after R3 and R4) |
| Coverage | Pytest `--cov-fail-under=60` in CI | Met (95% measured) |
| Frontend | Oxlint, `npm test` (16 tests), production build | Met |
| Architecture | AST tests for engine isolation and router layering | Met (12 tests passed) |
| Open S1 defects | Zero | Met (FND-35 fixed in M3) |
| Open S2 defects | Zero | Not met (eight open in the defect log, all S2, including DEF-M3-002 / CAPA-M3-08) |
| Load and usability | NFR-01, 02, 12, 13 verified | Not met (not executed) |

Roles follow SQAP 4.1: each module has a reviewer who did not write it. The SQA lead also authors M3 and M5, and this limited independence is disclosed.

### 1.4 Honest deviations

SQAP 6.3 records these deviations, repeated in Section 8: SQLite instead of PostgreSQL; no formal Fagan meeting; MyPy at 81 errors against zero claimed in M2; CI coverage gate at 60% against the NFR-17 target of 80%; temporary complexity ignores, which were removed after R3 and R4 merged.

---

## 2. Final Test Execution and Coverage Report (20%)

The full record is `docs/sqa/test_execution_report.md`, the final report by Mustajaab Ul Fida Qadri. The figures in this section come from the final tool runs recorded in the M3 audit and the GQM programme.

### 2.1 Execution summary on the final build (`2bea4a9`)

| Check | Result |
| :--- | :--- |
| Backend tests (`pytest tests -q --cov=app`) | 493 passed, 0 failed (`fdbdb31`) |
| Line coverage over `backend/app` | 95% (2,994 statements, `fdbdb31`) |
| `ruff check .` | All checks passed |
| Architecture tests | 12 passed |
| Frontend: Oxlint, `npm test`, `vite build` | 0 issues, 16 passed, built |
| CI on PR #6 branch push (`f60c1d4`) | Passed |
| MyPy 2.4.1 (`mypy app`) | 81 errors, deferred (CAPA-M3-07) |

Core-logic line coverage ranges from 91% (`course_service.py`, lowest) to 100% (`analytics_service.py` and `learning_path_service.py`). The mastery policy is at 97%, the recommendation strategy at 98%, and `quiz_service.py` at 92%.

### 2.2 Black-box testing: equivalence partitioning and boundary value analysis

| Technique | Boundaries and partitions | Location |
| :--- | :--- | :--- |
| EP and BVA on mastery classes | 0.49 Weak, 0.50 Developing, 0.79 Developing, 0.80 Proficient; fewer than three responses gives Not Assessed (FR-17) | `tests/unit/test_mastery_policy.py` (TC-17-1 to 4) |
| BVA on option count | Two to five options accepted; values just outside rejected with HTTP 422 (FR-08) | `tests/unit/test_quiz_schemas.py` |
| BVA on correct index | Zero-based index must satisfy 0 to option count minus one | `tests/unit/test_quiz_schemas.py` |

The thresholds are defaults in `backend/app/engine/mastery_policy.py`: 0.50 for Weak (exclusive upper bound) and 0.80 for Proficient (inclusive lower bound).

### 2.3 White-box testing: basis paths and McCabe reconciliation

The documented cyclomatic complexity for quiz scoring is 9, and `test_quiz_scoring.py` (11 tests) covers its basis paths. Ruff measured 17 for the whole `submit_quiz_attempt` function at baseline `c34d02e`. These are different scopes, not one figure measured twice:

| Item | Value | Source |
| :--- | :---: | :--- |
| Documented V(G), quiz scoring basis paths | 9 | SQAP 5.1.2; `test_quiz_scoring.py` |
| Measured McCabe, whole `submit_quiz_attempt` | 17 | Ruff C901 at `c34d02e` (REFACTORING_LOG) |
| Measured after R3 | 1 | Ruff C901 at `2bea4a9`, after R3 (PR #9) |

The basis paths cover all-correct, all-incorrect, mixed multi-topic, and partial submissions, plus defensive branches and a forced-failure rollback. The 9 was not re-derived for the whole function in M3. After R3, the whole function measures 1, and all its helpers are McCabe 6 or less. The commands for these figures are in `docs/sqa/GQM.md`, section 5.

### 2.4 Failure injection, and the defect it found

`tests/integration/test_failure_injection.py` contains seven tests:

| Scenario | Expected behaviour | Requirement |
| :--- | :--- | :--- |
| Database lock during quiz submission | Full rollback, no partial rows | NFR-08 |
| Failure mid-transaction | Rollback | NFR-08 |
| Six concurrent submissions, one forced failure | Five persisted, no loss or duplication | NFR-08 |
| Malformed or truncated JWT | HTTP 401 | NFR-04 |
| Forged-signature JWT | HTTP 401 | NFR-04 |
| Database lock during authentication | JSON error envelope | NFR-14 |

The last scenario found a defect. A `database is locked` error during authentication returned a plain-text 500. The test was committed as a strict `xfail` (`32176c1`). The fix (`c73215d`) added a `SQLAlchemyError` handler and a catch-all handler that return the JSON envelope and log details server-side only. The marker was removed, so the test is now a regression test (CAPA-M3-05, closed). Static analysis and the inspection had both missed it. One related item is open: the quiz error message includes raw exception text (CAPA-M3-08, S2, retained open).

Concurrency is tested separately in `tests/integration/test_concurrency.py` (five `ThreadPoolExecutor` tests) with a 30-second SQLite busy timeout (RSK-008).

### 2.5 Traceability to requirements

Test areas map to requirements as follows: mastery and recommendation to FR-16 to FR-20; quiz scoring and submission to FR-13, FR-14 and NFR-08; authentication to FR-01, FR-02, NFR-03 and NFR-04; architecture to NFR-05 and NFR-15; migrations to NFR-21 and NFR-09. The full links are in the RTM (Section 6.1).

---

## 3. GQM Measurement Programme (15%)

The programme is in `docs/sqa/GQM.md`, owned by Toqeer Ahmed, with data collected on 7 December 2026.

**Goal.** Analyse the AdaptLearn backend and its development process, for the purpose of evaluating and improving, with respect to reliability and maintainability, from the viewpoint of the development team and the SQA lead, in a three-person team, M2 to M3, FastAPI and SQLite system.

**Questions.**
- **Q1.** How thoroughly is core logic verified, and does that hold as the system grows? (Metrics: test count and pass rate, overall and core-logic coverage, CI success rate.)
- **Q2.** Is structural complexity under control, and do layering rules hold? (Metrics: functions above McCabe 10, maximum complexity of refactored functions, layer violations.)
- **Q3.** Are defects found early and closed with verification? (Metrics: Fagan findings by disposition, dynamic-testing defects and closure, test-first ratio.)

### 3.1 Data

**Q1: verification thoroughness**

| Baseline | Commit | Tests passed | Line coverage |
| :--- | :--- | :---: | :---: |
| M2 local hardening | `ca4887c` plus uncommitted | 260 / 260 | 94% (2,027 stmts) |
| M2 `main` (M1, M4, M2) | `c03d184` | 374 / 374 | 94% (2,725) |
| M3 integration (PR #5) | `c34d02e` | 429 / 429 | 94% (2,887) |
| M3 quality work (PR #6) | `f60c1d4` | 440 / 440 | 94% (2,936) |
| M3 final (R3, R4 merged) | `2bea4a9` | 489 / 489 | 95% (2,984) |
| FND-006 and DEF-M3-003 fixes (PR #14) | `fdbdb31` | 493 / 493 | 95% (2,994) |

CI from 20 November to 7 December: 44 runs, 43 succeeded, 1 failed (fixed by `fb4d3c5`), counted on 7 Dec after PR #14 was merged. The success rate is 98% (43 of 44).

**Q2: complexity and layering**

| Metric | `c34d02e` | `f60c1d4` | `2bea4a9` (final) | Target |
| :--- | :---: | :---: | :---: | :---: |
| Functions above McCabe 10 | 3 | 2 | 0 | 0 |
| `get_learning_path` complexity (R4) | 19 | 19 (not yet refactored) | 2 | 10 or less |
| `submit_quiz_attempt` complexity (R3) | 17 | 17 (not yet refactored) | 1 | 10 or less |
| `get_current_user` complexity | 16 | 6 | 6 (measured on 2bea4a9) | 10 or less |
| Routers importing repositories | 3 | 0 | 0 | 0 |
| Functions above McCabe 5 | 23 | not measured | 22 | n/a |

**Q3: Fagan disposition (40 findings on `c03d184`: 13 S1, 24 S2, 3 S3)**

| Disposition | End of M2 | At M3 (after FND-006 fix) |
| :--- | :---: | :---: |
| Fixed and verified | 7 | 10 |
| Partially fixed | 1 | 3 |
| Accepted risk | 1 | 1 |
| Needs clarification | 1 | 1 |
| Open | 30 | 25 |

**Q3: test-first ratio**

| Period | Implementation commits | Preceded by failing test or gate | Ratio |
| :--- | :---: | :---: | :---: |
| Before M3 (all members) | 18 | 4 | 22% |
| M3 (Toqeer Ahmed, Mustajaab Ul Fida Qadri, Hiba Zulfiqar) | 10 (5 Toqeer original, R3, R4, FND-006 fix, 2 frontend fixes) | 10 (7 test-first, 1 gate-first, 2 characterization-test commits) | 100% |

### 3.2 Interpretation

1. **Verification.** Tests rose from 260 to 493 while coverage held at 94% to 95%, as statements grew about 48% (2,027 to 2,994). Coverage does not prove test strength, and load and usability are unverified.
2. **Maintainability.** The complexity gate caught a regression on its first day (`setup_exception_handlers` reached 11 during the R5 fix). Both complexity hotspots are now done: R3 (17 to 1) and R4 (19 to 2). No function is over McCabe 10. Layering violations fell from three to zero and are enforced by an AST test.
3. **Defects.** Dynamic testing found three defects that the audit and inspection had missed or misreported: the failure-injection defect; FND-006, which the M3 audit had wrongly listed as fixed and which the demo rehearsal found; and DEF-M3-003, a frontend and API field-name mismatch found in the browser rehearsal. All three are closed. All 25 open Fagan findings are S2 or S3. FND-35 (S1) closed in M3. Lesson: a claim in a document is accepted only when a test or a run backs it.
4. **Process.** Test-first discipline rose from 22% to 100%, but before M3 only one member's commits show it. This is a recorded process risk.

*Data note:* an earlier GQM draft said "28 open" in its action list. It was corrected to 26 to match its table and the M3 audit. After the FND-006 fix the count is 25 in every document.

---

## 4. Final Risk Register (15%)

The full register and residual risk are in `docs/sqa/risk_register.md`, refreshed by Hiba Zulfiqar in PR #11. It holds 21 risks, RSK-001 to RSK-021.

### 4.1 From M1 to M3

| M1 risk (M1 Table 12) | Where it went |
| :--- | :--- |
| R-01 Scope grows beyond the semester | RSK-004, still Open. Unapproved CR-02 tracked as RSK-005 |
| R-02 Frontend and backend do not fit | RSK-002, Mitigated. Assessment view uses the live quiz API (CAPA-FE-001) |
| R-03 Mastery logic wrong at boundaries | RSK-019. Boundary tests at 0.49, 0.50, 0.79 and 0.80 (Section 2.2) |
| R-04 Too little time for testing | RSK-020. Tests written with each module. CI on every branch (`68e85a4`) |
| R-05 Schema changes late | RSK-009, Mitigated. CAPA-M3-02 added a migration for M1 tables |
| R-06 Uneven workload | RSK-018. Not in the M2 register. Disclosed as an open gap |
| R-07 Requirements change | RSK-005 and CR-01 or CR-02. CR-01 implemented, sign-off pending |
| R-08 Merge conflicts, broken main | CAPA-M3-01 (14 conflicts resolved in PR #5). Branch protection with required CI checks enabled on `main` (CAPA-M3-09, closed) |
| R-09 Thresholds poor on real data | RSK-021. Boundaries tested. Recommendation quality not validated on real data |

### 4.2 M2 register at the M3 baseline

The M2 register holds RSK-001 to RSK-010. Nine are Mitigated, and RSK-004 (scope creep) remains Open. Mitigations include SQLite lock timeout and concurrency tests (RSK-008), Alembic baseline and migration tests (RSK-009), and upserts with rollback (RSK-010). The M2 report also tracks SEC-RSK-001 (open registration role selection) as an accepted prototype risk.

### 4.3 M3 additions

The IDs below are final. Hiba Zulfiqar assigned them in `risk_register.md` in PR #11.

| ID | Risk | Status | Mitigation or next action |
| :--- | :--- | :--- | :--- |
| RSK-011 | Integration drift from work on divergent code lines | Occurred (CAPA-M3-01, -02). Mitigated | PR #5, CI on all branches (`68e85a4`), Alembic parity test |
| RSK-012 | Complexity regression | Mitigated | C90 gate (`747587d`). R3 and R4 done; per-file ignores removed (`2bea4a9`) |
| RSK-013 | Static typing debt (MyPy 81) | Open (CAPA-M3-07) | Migrate to `Mapped[...]` after M3 |
| RSK-014 | No branch protection on `main` | Mitigated: required CI checks enabled 7 Dec 2026 (CAPA-M3-09) | Residual: no required review approval; admins not bound |
| RSK-015 | Internal error detail disclosed | Open (CAPA-M3-08) | Generic message, server-side log |
| RSK-016 | Stale SQA records | Mitigated: RTM and risk register refreshed in PR #11; test execution report and defect log in PR #12 | None |
| RSK-017 | Load and usability unverified | Open | Disclosed (Section 8) |

---

## 5. Final Audit and CAPA Closure (10%)

The audit is `docs/sqa/M3_final_audit.md`. Toqeer Ahmed wrote it and also authored R1, R2 and R5, so every closure rests on an automated test or tool run, and Mustajaab and Hiba review it through the PR.

### 5.1 CAPA register

| Status | M2 carried over | Raised in M3 | Total |
| :--- | :---: | :---: | :---: |
| Closed (fix plus passing test, or verified setting) | 7 | 7 | 14 |
| Partially closed | 0 | 1 | 1 |
| Retained open, with justification | 2 | 2 | 4 |

Counts are by register row (19 rows). The partially closed item is CAPA-M3-06 (CI, unpinned `requirements.txt`). CAPA-FND-006 is now closed. The M3 audit had wrongly said it was handled; the demo rehearsal found it; fixed in `fdbdb31` (PR #14). CAPA-M3-10 (frontend and API field-name drift, DEF-M3-003) is closed. Retained-open items are CAPA-FND-007/008/011, -009/010/012, CAPA-M3-07 (MyPy, deferred without runtime impact) and CAPA-M3-08 (error disclosure). CAPA-M3-04 (complexity) is closed: R3 and R4 are done and the per-file ignores were removed in `2bea4a9`. CAPA-M3-09 (branch protection) was closed on 7 Dec 2026 by a GitHub rule requiring both CI checks. CAPA-FE-001 is closed on re-classification (the M2 report understated the live API use) and is to be confirmed at the demonstration rehearsal.

### 5.2 Fagan findings, final disposition (40)

| Disposition | M2 | M3 |
| :--- | :---: | :---: |
| Fixed and verified | 7 | 10 |
| Partially fixed | 1 | 3 |
| Accepted risk | 1 | 1 |
| Needs requirement clarification | 1 | 1 |
| Retained open with justification | 30 | 25 |

The 25 retained items are S2 or S3, with none at S1. The reconciliation was desk-based, and no formal inspection meeting was held.

### 5.3 Documentation versus repository

The audit checked M2 claims against the repository. Corrected or resolved: a non-existent `engine/exceptions.py`; course and learning-path files present only on `main` until PR #5; stale test counts in the RTM and risk register. Re-classified: the assessment view, which calls the live API. Not resolved: the MyPy claim of zero issues, now 81 (CAPA-M3-07). Corrected after the demo rehearsal: the audit said FND-06 (recommendations ignoring the student) was handled through `get_recommendations_for_viewer`. That was false. The rehearsal found it, and it is fixed in `fdbdb31` (PR #14). The lesson: a document claim counts only when a test or an end-to-end run backs it.

### 5.4 Final quality status

The audit reports that the M3 gates are met for tests (493 passed), coverage (95%), lint, complexity (no per-file ignores), layering, S1 defects and CI. It is fit for academic M3 submission. It is not production-ready.

---

## 6. Final RTM, SCM and Defect Traceability (5%)

### 6.1 RTM

The RTM is `docs/sqa/requirements_traceability_matrix.md`, owned by Hiba Zulfiqar. It was refreshed in PR #11. Final figures: 47 requirements, 42 Verified, 1 Partially Verified (NFR-06), and 4 Not Verified (NFR-01, 02, 12 and 13). Every test ID was checked with `--collect-only`, and 35 stale M2 references were remapped.

### 6.2 Software configuration management

| Practice | Evidence |
| :--- | :--- |
| Feature branch, PR, CI, merge commit | PRs #1 to #11. The merge-commit rule is a team rule, not a GitHub setting |
| Line endings | `.gitattributes` (`c79b721`) |
| CI on every branch | `68e85a4`. Earlier CI ran only on `main` (CAPA-M3-01) |
| Integration | PR #5 (`feature/m3-integration`), 14 conflicts resolved |
| Quality work | PR #6 (`feature/m3-quality-refactor`), head `f60c1d4` |
| Final build | PR #7 (final reports, README and architecture refresh), PR #8 (R4), PR #9 (R3), PR #10 (complexity ignores removed, `2bea4a9`), PR #11 (final risk register and RTM), PR #14 (FND-006 and DEF-M3-003 fixes, `fdbdb31`) |

Baselines: `c03d184` is the external review commit (PRs #1 to #4, M1, M2 and M4 integrated). `c34d02e` is the M3 integration baseline after PR #5. `f60c1d4` is the PR #6 head. `2bea4a9` is the final code build (PR #10).

### 6.3 Defect traceability

Defects are recorded in `docs/sqa/defect_log.md` (IEEE 1044) and closed through CAPA IDs. Two examples:

- **FND-35** (S1, `/auth/me` returned a profile for a missing user): RED test `b0138ae`, fix `f60c1d4`, test `TestFND35AuthMeMissingUser`.
- **Failure-injection defect** (plain-text 500 on database lock): strict xfail `32176c1`, fix `c73215d`, CAPA-M3-05.
- **FND-06** (S2, recommendations ignored the student): found in the demo rehearsal, although the M3 audit had said it was fixed. RED `47452fe`, fix `fdbdb31` (PR #14), `tests/unit/test_personalized_recommendations.py`, CAPA-FND-006.
- **DEF-M3-003** (S2, frontend read field names the APIs do not return): found in the browser demo rehearsal. RED `ef044df`, `b21fa39`; fix `ae04c71`, `ccc01b7`; CAPA-M3-10.

The defect log was refreshed in PR #12 (Mustajaab Ul Fida Qadri). DEF-FND-035 is Closed. The failure-injection defect is logged as DEF-M3-001 (Closed), and CAPA-M3-08 is logged as DEF-M3-002 (Open). The open rows DEF-FND-007 to 012 name planned regression tests that are not written yet. DEF-FND-006 and DEF-M3-003 are CLOSED.

### 6.4 Branch protection

Since 7 December 2026, `main` has a GitHub branch-protection rule that requires both CI checks ("Backend Tests (FastAPI & Pytest)" and "Frontend Build (React & Vite)") to pass before a PR can merge. This closes CAPA-M3-09. The rule does not require a review approval and does not bind administrators, so peer review remains a team rule backed by the PR template.

## 7. Final Presentation and Individual Q&A (10%)

### 7.1 Presentation outline

This outline is proposed. It has not been delivered or presented.

1. Title and team
2. AdaptLearn in one minute: five modules, FastAPI, SQLite, React
3. SQAP: rubric criteria and key commitments
4. Process: feature branch, PR, CI, merge; baselines
5. GQM: one goal, three questions, Q1 and Q2 data
6. Verification: EP and BVA, basis paths, the 9 and 17 reconciliation
7. Failure-injection demonstration: the lock defect, from xfail to JSON envelope
8. Refactorings R1 to R5 (before and after)
9. Audit and CAPA closure: counts and Fagan dispositions
10. Risk evolution: M1 R-01 to R-09 to M2 and M3
11. Traceability and SCM: RTM status, PRs, defect traceability
12. Limitations and next steps

### 7.2 Ownership of quality activities

| Member | Quality activities | Artefacts |
| :--- | :--- | :--- |
| Toqeer Ahmed | SQAP, GQM, final audit and CAPA closure, CI gates, failure injection, refactorings R1, R2 and R5 | `SQAP.md`, `GQM.md`, `M3_final_audit.md`, `REFACTORING_LOG.md`, `ci.yml`, `test_failure_injection.py` |
| Mustajaab Ul Fida Qadri | Test execution report, basis-path white-box testing, refactoring R3 (done, PR #9), defect log | `test_execution_report.md` (final), `defect_log.md`, `R3_submit_quiz_attempt.md` |
| Hiba Zulfiqar | Risk register, RTM, SCM evidence, refactoring R4 (done, PR #8) | `risk_register.md` and `requirements_traceability_matrix.md` (final, PR #11), `R4_get_learning_path.md` |

R3 and R4 are done. Their evidence is in `docs/sqa/refactoring/R3_submit_quiz_attempt.md` and `docs/sqa/refactoring/R4_get_learning_path.md`.

### 7.3 Likely questions

- *Why does MyPy show 81 errors?* See Section 5.1 (CAPA-M3-07) and SQAP 6.3.
- *Why does the McCabe figure differ from the documented one?* See Section 2.3.
- *Which S1 defects are open?* None. FND-35 is closed in both the audit and the defect log.
- *Is the system production-ready?* No (Section 5.4).

---

## 8. Limitations and Honest Disclosures

- **No formal Fagan meeting.** The 40 findings were reconciled desk-based, with no recorded attendance, votes or signatures. The external inspector is TBD.
- **No load or usability testing.** NFR-01, NFR-02, NFR-12 and NFR-13 are not verified. No harness was built.
- **SQLite only.** PostgreSQL was not tested (RSK-001).
- **MyPy 81 errors.** The M2 report claimed zero. The migration to `Mapped[...]` is deferred.
- **Audit claim corrected by execution.** The M3 audit said FND-06 was handled. Document review did not catch this. The demo rehearsal, an end-to-end run, did.
- **Stale records (resolved).** The RTM and risk register were refreshed in PR #11, and the test execution report and defect log in PR #12.
- **Coverage gate.** CI enforces 60%. The NFR-17 target is 80%. Measured coverage is 95%.
- **Branch protection.** Required CI checks are enforced on `main`, but no review approval is required and administrators are not bound.
- **Limited independence.** The SQA lead authors M3 and M5.
- **AI assistance.** Recorded in `docs/ai-usage-log.md`. Earlier entries record Google Antigravity (Gemini 3.8 Flash). M3 work was also produced with Anthropic Claude: entry 33 covers Toqeer's tasks, entries 34 and 35 cover the tasks committed under Mustajaab's and Hiba's names, and entry 36 covers the demo-rehearsal fixes (PR #14), the CI screenshot (PR #15) and the submission material. Each member must be able to explain the code and tests they are credited with.
- **Approval.** The SQAP is pending team review.

### Open items before final merge

None. All owner deliverables were merged (PRs #8 to #12). Fix PR #14 (FND-006, DEF-M3-003) was merged at `26d26fa` and the CI screenshot PR #15 at `6f508b8`, both with CI green.
