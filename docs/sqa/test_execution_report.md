# Test Execution Report (Milestone 3 Final)

> **Document Status**: Final M3 execution record. Replaces the 22 Nov 2026 M2 record (246 tests).<br>
> **Project**: AdaptLearn<br>
> **Course**: Software Quality Assurance (SE431), "Final test execution & coverage report" (20 marks)<br>
> **Standard Reference**: IEEE Std 1012 / SE431 SQA Rubric<br>
> **Execution Date**: 7 December 2026<br>
> **Tester / Author**: Mustajaab Ul Fida Qadri (M2 quiz owner)<br>
> **Reviewed By**: Toqeer Ahmed (SQA lead). Reviewed and approved 7 Dec 2026, including the `fdbdb31` addendum (493 passed).<br>
> **Tested Commit**: `2bea4a9` (`main` after R3 PR #9 and R4 PR #8, plus removal of the temporary C901 ignores)

---

## Addendum (post-report fix, `fdbdb31`)

This addendum was added after the 7 December run. The record in sections 1 to 9 is kept as measured on `2bea4a9` (489 passed).

- **Fix**: DEF-FND-006. `get_recommendations` ignored `student_id`, so every student got the same recommendations (FR-18). It was found in the demo rehearsal. RED `47452fe`, fix `fdbdb31` (PR #14).
- **Result on `fdbdb31`**: 493 passed, 0 failed, 6 warnings. Line coverage 95% (2,994 statements). `adaptive_service.py` coverage is 96% (94% on `2bea4a9`).
- **New tests (4)**: `backend/tests/unit/test_personalized_recommendations.py::TestRecommendationsArePersonalized`. Two failed on the old code. Two control tests passed.
- **Updated existing test (1)**: `backend/tests/integration/test_adaptive_api.py::TestRecommendationsEndpoint::test_get_recommendations_tc_18_3_scenario` (TC-18-3). It relied on the defect, because it showed stored course-level mastery to student 101. It now gives student 101 real responses (5 Easy answers per topic). The scores and the order are the same as before.
- **Frontend (`npm test`)**: 16 passed, up from 4. The 4 original tests cover the auth client. The 4 new `frontend/test/progress_view.test.js` tests, 5 new `frontend/test/analytics_view.test.js` tests and 3 new `frontend/test/health_view.test.js` tests cover the view-model helpers. The health tests were added in RED `99d1920` (GREEN `111ce2a`). `oxlint`: 0 warnings, 0 errors. `vite build`: OK.
- **Second fix (DEF-M3-003, frontend)**: found in the browser demo rehearsal. The dashboard and analytics views read field names that the progress and analytics APIs do not return. RED `ef044df`, `b21fa39`; GREEN `ae04c71`, `ccc01b7`. The backend count above is unchanged by this fix.
- **Defect status**: DEF-FND-006 and DEF-M3-003 are CLOSED. The open rows are now DEF-FE-001, DEF-FND-007 to DEF-FND-012, and DEF-M3-002.

---

## 1. Environment

| Parameter | Value (measured this session) |
| :--- | :--- |
| **Date** | 7 December 2026 |
| **Machine / OS** | Apple Silicon Mac (arm64), macOS 27.0.1 (build 26A434), Darwin kernel 27.0.0 |
| **Python** | 3.12.16 (local run) |
| **pytest** | 9.2.0 (pluggy 1.7.0) |
| **Plugins / tools** | pytest-cov 7.1.0, coverage.py 7.18.0, ruff 0.17.6 |
| **Commit** | `2bea4a9` (`chore(lint): remove temporary complexity exceptions after R3 and R4`) |
| **Working tree** | Clean at the start of the run |
| **Main command** | `cd backend; pytest tests -q -p no:cacheprovider --cov=app --cov-report=term` |
| **CI** | `.github/workflows/ci.yml` runs on GitHub Actions `ubuntu-latest` for every pull request to `main`, and on pushes to all branches. CI uses Python 3.10, and its gates are `ruff check .` and `pytest --cov=app --cov-fail-under=60`. The CI results were not checked in this session. |

---

## 2. Summary

### 2.1 Test results

Exact summary line from the run:

```
======================= 489 passed, 6 warnings in 49.34s =======================
```

| Metric | Count | Percentage |
| :--- | :---: | :---: |
| **Total automated tests** | **489** | 100% |
| **Passed** | **489** | 100% |
| **Failed** | **0** | 0% |
| **xfail** | **0** | 0% |
| **Skipped** | **0** | 0% |
| **Errors** | **0** | 0% |

The 6 warnings are not failures. See section 6.

### 2.2 Tests per directory

Collected with `pytest tests --collect-only`. Each test passed in the full run.

| Directory | Tests | Test modules |
| :--- | :---: | :---: |
| `backend/tests/unit` | 351 | 22 |
| `backend/tests/integration` | 123 | 12 |
| `backend/tests/architecture` | 12 | 1 |
| `backend/tests/test_health.py` (top level) | 3 | 1 |
| **Total** | **489** | **36 files** |

### 2.3 Coverage (`--cov=app`, statement coverage)

| Scope | Statements | Missed | Coverage |
| :--- | :---: | :---: | :---: |
| **TOTAL (`app/`)** | 2984 | 164 | **95%** (94.5% exact) |
| Core business logic: `app/engine` + `app/services` | 983 | 50 | **94.9%** |

Core business logic, per file:

| File | Statements | Missed | Coverage |
| :--- | :---: | :---: | :---: |
| `app/engine/mastery_calculator.py` | 81 | 4 | 95% |
| `app/engine/mastery_policy.py` | 30 | 1 | 97% |
| `app/engine/recommendation_strategy.py` | 82 | 2 | 98% |
| `app/services/adaptive_service.py` | 79 | 5 | 94% |
| `app/services/analytics_service.py` | 66 | 0 | 100% |
| `app/services/auth_service.py` | 39 | 2 | 95% |
| `app/services/course_service.py` | 174 | 16 | 91% |
| `app/services/learning_path_service.py` | 106 | 0 | 100% |
| `app/services/progress_service.py` | 61 | 1 | 98% |
| `app/services/quiz_service.py` | 253 | 19 | 92% |

The two package `__init__.py` files in these folders show 100% and are not listed.

### 2.4 Gates

| Gate | Threshold | Result |
| :--- | :---: | :--- |
| CI coverage gate (`ci.yml`, `--cov-fail-under=60`) | >= 60% | **Met** (95%) |
| NFR-17 (test coverage of business logic) | >= 80% | **Met** (94.9% on engine + services; 95% on all of `app/`) |
| Lint, `ruff check .` | 0 errors | **Met** ("All checks passed!") |
| McCabe complexity, `app/` | no function above 10 | **Met** (see section 5) |

### 2.5 Test count history

| Count | Commit | Note |
| :---: | :--- | :--- |
| 246 | (22 Nov 2026) | M2 record, as stated in the old report. Not re-measured in this session. |
| 374 | `c03d184` | Merge of PR #4 (M2 integration). Verified by collecting tests on an archive of this commit. |
| 429 | `c34d02e` | Merge of PR #5 (M3 integration). Verified the same way. |
| 440 | `f60c1d4` | FND-35 fix, PR #6. Verified the same way. |
| **489** | **`2bea4a9`** | **Final M3 run (this report).** |

---

## 3. Black-box Execution (Equivalence Partitioning and Boundary Value Analysis)

Run: `pytest tests/unit/test_mastery_policy.py tests/unit/test_quiz_schemas.py tests/unit/test_course_schemas.py -v`

Summary line: **`60 passed in 0.19s`**. Every test below shows PASSED.

### 3.1 Mastery thresholds (`tests/unit/test_mastery_policy.py`)

Requirement: FR-17 (classify mastery as Weak, Developing, Proficient, or Not Assessed). Test case IDs: TC-17-1, TC-17-2.

| Technique | Input | Expected | Test node | Result |
| :--- | :--- | :--- | :--- | :---: |
| BVA (lower edge) | 0.49 | Weak | `test_mastery_policy.py::test_classify_boundary_weak` | PASS |
| BVA (on threshold) | 0.50 | Developing | `test_mastery_policy.py::test_classify_boundary_developing_lower` | PASS |
| BVA (upper edge) | 0.79 | Developing | `test_mastery_policy.py::test_classify_boundary_developing_upper` | PASS |
| BVA (on threshold) | 0.80 | Proficient | `test_mastery_policy.py::test_classify_boundary_proficient` | PASS |
| BVA (domain edges) | 0.0 and 1.0 | Weak and Proficient | `test_mastery_policy.py::test_classify_valid_bounds_zero_and_one` | PASS |
| EP (invalid, below domain) | -0.01 | InvalidMasteryLevel | `test_mastery_policy.py::test_classify_rejects_negative_score` | PASS |
| EP (invalid, above domain) | 1.01 | InvalidMasteryLevel | `test_mastery_policy.py::test_classify_rejects_score_above_one` | PASS |
| BVA (below minimum, 2 responses) | 0.95 and 0.20 | Not Assessed | `test_mastery_policy.py::test_classify_not_assessed_under_minimum_responses` | PASS |
| BVA (on minimum, 3 responses) | 0.49 and 0.80 | Weak and Proficient | `test_mastery_policy.py::test_classify_assessed_at_minimum_responses` | PASS |
| EP (invalid configuration) | inverted thresholds; out-of-range thresholds | InvalidPolicyConfiguration | `test_mastery_policy.py::test_policy_rejects_inverted_thresholds`, `::test_policy_rejects_out_of_bound_thresholds` | PASS |

### 3.2 Quiz schema boundaries (`tests/unit/test_quiz_schemas.py`)

Requirements: FR-08 (2 to 5 options, one correct index), FR-12 (practice quiz size), FR-25 (clear validation messages).

| Technique | Input | Expected | Test node | Result |
| :--- | :--- | :--- | :--- | :---: |
| BVA (min - 1) | 1 option | rejected | `test_quiz_schemas.py::TestQuestionSchemas::test_options_count_below_minimum_fails_bva` | PASS |
| BVA (max + 1) | 6 options | rejected | `test_quiz_schemas.py::TestQuestionSchemas::test_options_count_above_maximum_fails_bva` | PASS |
| BVA (min - 1) | correct index -1 | rejected | `test_quiz_schemas.py::TestQuestionSchemas::test_negative_correct_option_index_fails_bva` | PASS |
| BVA (length) | correct index 3 with 3 options | rejected | `test_quiz_schemas.py::TestQuestionSchemas::test_correct_option_index_equal_to_len_fails_bva` | PASS |
| BVA (min - 1) | selected option index -1 | rejected | `test_quiz_schemas.py::TestQuizSubmissionAndResultSchemas::test_submission_rejects_negative_selected_index` | PASS |
| BVA (0 and 25) | practice question_count 0 and 25 | rejected | `test_quiz_schemas.py::TestQuizSubmissionAndResultSchemas::test_practice_quiz_request_bounds` | PASS |
| EP (invalid) | empty or whitespace statement | rejected | `test_quiz_schemas.py::TestQuestionSchemas::test_question_statement_cannot_be_empty_or_whitespace` | PASS |
| EP (invalid) | difficulty `SuperHard` | rejected | `test_quiz_schemas.py::TestQuestionSchemas::test_invalid_difficulty_level_rejected` | PASS |
| EP (equivalence class) | difficulty `easy` | normalised to `Easy` | `test_quiz_schemas.py::TestQuestionSchemas::test_difficulty_case_normalization` | PASS |
| EP (invalid) | empty answers list | rejected | `test_quiz_schemas.py::TestQuizSubmissionAndResultSchemas::test_submission_rejects_empty_answers` | PASS |
| EP (invalid) | empty quiz title | rejected | `test_quiz_schemas.py::TestQuizSchemas::test_quiz_title_cannot_be_empty` | PASS |

### 3.3 Course and topic schema boundaries (`tests/unit/test_course_schemas.py`)

Requirements: FR-04 (course code format), FR-06 (topic order), FR-08 (prerequisite IDs), FR-10 (enrollment request).

| Technique | Input | Expected | Test node | Result |
| :--- | :--- | :--- | :--- | :---: |
| BVA (min - 2) | course code `c` (1 character) | rejected | `test_course_schemas.py::TestCourseSchemas::test_course_create_invalid_code_format[c]` | PASS |
| BVA (max + 1) | course code of 51 characters | rejected | `test_course_schemas.py::TestCourseSchemas::test_course_create_invalid_code_format[ccc...c]` (51 c) | PASS |
| EP (invalid) | code with a space, `CS 101` | rejected | `test_course_schemas.py::TestCourseSchemas::test_course_create_invalid_code_format[CS 101]` | PASS |
| EP (invalid) | code with symbols, `CS@101!` | rejected | `test_course_schemas.py::TestCourseSchemas::test_course_create_invalid_code_format[CS@101!]` | PASS |
| EP (invalid) | whitespace-only code | rejected | `test_course_schemas.py::TestCourseSchemas::test_course_create_invalid_code_format[   ]` | PASS |
| EP (invalid) | whitespace-only course title | rejected | `test_course_schemas.py::TestCourseSchemas::test_course_create_empty_or_whitespace_title` | PASS |
| BVA (min - 1) | topic order_index -1 | rejected | `test_course_schemas.py::TestTopicSchemas::test_topic_create_negative_order_rejected` | PASS |
| BVA (min) | topic order_index default 0 | accepted | `test_course_schemas.py::TestTopicSchemas::test_topic_create_default_order` | PASS |
| BVA (min - 1) | prerequisite ID 0 and -5 | rejected | `test_course_schemas.py::TestPrerequisiteSchemas::test_prerequisite_create_non_positive_rejected` | PASS |
| EP (valid) | prerequisite ID 3 | accepted | `test_course_schemas.py::TestPrerequisiteSchemas::test_prerequisite_create_valid` | PASS |
| EP (invalid) | empty enrollment request | rejected | `test_course_schemas.py::TestEnrollmentSchemas::test_enrollment_request_empty_rejected` | PASS |

### 3.4 Boundary gaps found

The schema tests check the value just outside each limit. Several tests do not check the valid value on the limit itself:

- Course code: lengths 3 and 50 are not asserted as accepted.
- Quiz options: 5 options is not asserted as accepted. (2 options is used implicitly by several passing tests.)
- Correct option index: the highest valid index (len - 1) is not asserted. Only index 0 is.
- Practice question_count: 1 and 20 are not asserted as accepted.
- Prerequisite ID: 1 is not asserted as accepted.

These are recorded as test gaps. They are not defects, because the schema limits in `app/schemas/*.py` match the stated rules. A follow-up can add these on-point cases.

---

## 4. White-box Execution (Basis Path Testing)

### 4.1 Basis-path tests for quiz scoring

File: `backend/tests/unit/test_quiz_scoring.py`. Run result: **11 passed** (4 basis-path tests and 7 defensive or boundary tests).

| Test | Path or check | Result |
| :--- | :--- | :---: |
| `TestBasisPathScoring::test_basis_path_1_all_correct_scoring` | all answers correct, score 1.0 | PASS |
| `TestBasisPathScoring::test_basis_path_2_all_incorrect_scoring` | all answers wrong, score 0.0 | PASS |
| `TestBasisPathScoring::test_basis_path_3_mixed_and_precision_scoring` | mixed answers, 3 of 4, topic breakdown | PASS |
| `TestBasisPathScoring::test_basis_path_4_partial_unanswered_questions_scoring` | 2 of 3 answered, denominator stays 3, score 0.3333 | PASS |
| `TestScoringBoundaryAndDefensivePaths::test_duplicate_question_id_in_submission_rejected` | duplicate question (400) | PASS |
| `...::test_foreign_question_id_rejected` | question not in quiz (400) | PASS |
| `...::test_out_of_bounds_option_index_rejected` | option index out of range (422) | PASS |
| `...::test_unpublished_quiz_submission_rejected` | unpublished quiz (400) | PASS |
| `...::test_nonexistent_quiz_submission_rejected` | missing quiz (404) | PASS |
| `...::test_unenrolled_student_submission_rejected` | student not enrolled (403) | PASS |
| `...::test_atomic_transaction_rollback_on_persistence_error` | commit failure rolls back all rows (NFR-08) | PASS |

Note on V(G): the file's header lists nine numbered decision points (D1 to D9). It does not state a V(G) value of 9. The "V(G)=9" figure in the brief is not written in the file, so this report does not rely on it.

### 4.2 Reconciling the McCabe numbers

| Measurement | Scope | Value | Source |
| :--- | :--- | :---: | :--- |
| Original `submit_quiz_attempt` | Whole method, before R3 | **17** | Ruff C901, on the file at the parent of `ddb52a5` (the characterization-test commit, before refactor `4d93a92`) |
| Refactored `submit_quiz_attempt` | Whole method, after R3 | **1** | Ruff C901, on `2bea4a9` |
| Project gate | `app/` | max 10 | `ruff check app --isolated --select C901 --config 'lint.mccabe.max-complexity=10'`: "All checks passed!" |

The two scopes differ. The D1 to D9 list covers the decisions in the scoring logic. Ruff's McCabe counts every branch point in the method body. That includes the loops, comprehensions, and boolean operators that the D1 to D9 list does not name. So the value 17 is larger than a count of the scoring decisions alone.

After R3, the logic is split into helper methods. Ruff measures each one as follows (threshold 0, all values from `2bea4a9`):

| Method | McCabe |
| :--- | :---: |
| `submit_quiz_attempt` | 1 |
| `_load_gradable_quiz` | 4 |
| `_init_topic_stats` | 3 |
| `_grade_answers` | 6 |
| `_build_topic_scores` | 1 |
| `_persist_attempt` | 2 |
| `_add_attempt_summary` | 1 |
| `_add_attempt_answers` | 2 |
| `_update_question_stats` | 4 |
| `_record_adaptive_responses` | 2 |

Every value is 10 or less.

### 4.3 Control flow graph of `_grade_answers`

Read from `backend/app/services/quiz_service.py` (lines 460 to 513). The loop has four decisions (D5 to D8). Its McCabe value is 6, which matches Ruff.

```mermaid
flowchart TD
    A(["Start: _grade_answers"]) --> B{"More submitted answers?"}
    B -- "No" --> Z(["Return graded answers and points"])
    B -- "Yes" --> C{"D5: question_id already seen?"}
    C -- "Yes" --> E1(["HTTP 400: duplicate submission"])
    C -- "No" --> D{"D6: question_id in this quiz?"}
    D -- "No" --> E2(["HTTP 400: does not belong to quiz"])
    D -- "Yes" --> F{"D7: index valid for this question?"}
    F -- "No" --> E3(["HTTP 422: index out of bounds"])
    F -- "Yes" --> G{"D8: selected equals correct index?"}
    G -- "Yes" --> H["Add 1 to points and topic correct count"]
    G -- "No" --> I["No points added"]
    H --> J["Append graded answer"]
    I --> J
    J --> B
```

### 4.4 Characterization tests for R3 and R4

These tests were written before each refactor. They pin the current behaviour.

| File | Purpose | Run result |
| :--- | :--- | :--- |
| `backend/tests/unit/test_quiz_submit_characterization.py` | R3: `submit_quiz_attempt` (commit `ddb52a5`) | **20 passed** |
| `backend/tests/unit/test_learning_path_characterization.py` | R4: `get_learning_path` (commit `4dfb561`) | **29 passed** |

---

## 5. Failure-injection and Concurrency Execution

Run: `pytest tests/integration/test_failure_injection.py tests/integration/test_concurrency.py -v`. Summary: **12 passed, 2 warnings**. No xfail and no failure.

| Test | Purpose | Result |
| :--- | :--- | :---: |
| `test_failure_injection.py::TestFailureInjection::test_database_lock_during_attempt_returns_clean_error_and_rolls_back` | DB lock during quiz attempt | PASS |
| `...::test_engine_failure_mid_transaction_rolls_back_flushed_attempt` | engine failure after flush | PASS |
| `...::test_concurrent_submissions_with_one_forced_failure_lose_no_records` | concurrent attempts, one forced failure | PASS |
| `...::test_database_lock_during_authentication_returns_json_envelope` | DB lock during token check (was strict xfail) | PASS |
| `...::test_malformed_token_returns_401_envelope_without_stack_trace` (2 cases) | malformed JWTs | PASS |
| `...::test_forged_signature_token_returns_401_envelope` | forged signature | PASS |
| `test_concurrency.py::TestConcurrencyScenarios` (5 tests) | concurrent enrolment, submissions, stats, mixed load | PASS (5 of 5) |

### 5.1 Defect found by failure injection

- **Defect**: a database error during authentication returned a plain-text `500 Internal Server Error`, not the JSON error envelope (NFR-14).
- **Commit history** (checked with `git cat-file -e`, all present):
  - `32176c1`: test added as a strict xfail.
  - `c73215d`: fix (`SQLAlchemyError` and catch-all handlers in `backend/app/core/errors.py`). The xfail marker was removed. The fix commit's diff shows the removed `@pytest.mark.xfail(strict=True)`.
- **Status**: fixed and closed. Logged as **DEF-M3-001** and CAPA-M3-05 in `docs/sqa/defect_log.md`.

---

## 6. Failed Tests, Defects, and Corrective Actions

### 6.1 Failed tests and skips

- Failed: **0**
- xfail: **0** (the one strict xfail from `32176c1` was removed in `c73215d`)
- Skipped: **0**
- Errors: **0**

### 6.2 Warnings

The run reported 6 warnings. None is a failure. The ones named in the output are:

- `StarletteDeprecationWarning`: `starlette.testclient` uses `httpx`, which is deprecated in favour of `httpx2`.
- `InsecureKeyLengthWarning`: a test HMAC key is 25 bytes. The recommended minimum for HS256 is 32 bytes. This is a test value. The production key is set separately in configuration.
- `StarletteDeprecationWarning`: `HTTP_422_UNPROCESSABLE_ENTITY` is used in `backend/app/services/quiz_service.py` (around line 399). Its replacement is `HTTP_422_UNPROCESSABLE_CONTENT`.

### 6.3 Defects linked to this run

| Defect ID | Status | Link to this run |
| :--- | :--- | :--- |
| **DEF-FND-035** | **CLOSED** (this session) | Failing test in `b0138ae`, fix `f60c1d4` (PR #6). Retest: `backend/tests/integration/test_batch1_security.py::TestFND35AuthMeMissingUser::test_auth_me_rejects_user_deleted_after_token_validation` PASSED. Ran the test on an archive of `b0138ae`: it FAILS there, as expected. |
| **DEF-M3-001** | **CLOSED** | Found by failure injection (section 5.1). Fixed in `c73215d`. |
| **DEF-M3-002** (CAPA-M3-08) | **OPEN** (Retained-Open) | Quiz submission 500 `detail` includes the raw exception text: `Atomic quiz submission transaction failed: {exc!s}` (`backend/app/services/quiz_service.py:573`). This is an information-disclosure risk (S2). Kept out of R3 because changing the response body is a behaviour change. Owner: Mustajaab Ul Fida Qadri. The characterization test `TestSubmitPersistenceFailureCharacterization::test_commit_failure_returns_500_with_exact_detail_and_chains_cause` pins the raw text, so a fix must change that assertion on purpose. |

Other OPEN rows in `defect_log.md` at the time of this run (not changed in this session, see section 8; DEF-FND-006 was closed later by `fdbdb31`, see the addendum): DEF-FE-001, DEF-FND-006 to DEF-FND-012. Partially resolved: DEF-MOD-001. Accepted risk: DEF-FND-004 / SEC-RSK-001.

---

## 7. Traceability: Requirement to Test to Result

Source: `docs/sqa/requirements_traceability_matrix.md` for the requirement IDs. Node IDs were checked with `--collect-only`. The 26 nodes below were run together: **26 passed**.

| Requirement | Test node (file::class::test) | Result |
| :--- | :--- | :---: |
| FR-04 (enrol by course code) | `tests/integration/test_course_api.py::TestEnrollmentApi::test_student_enrollment_lifecycle`; `tests/unit/test_course_service.py::TestEnrollmentOperations::test_student_enrollment_success` | PASS |
| FR-05 (create, edit, archive course) | `tests/integration/test_course_api.py::TestCourseManagementApi::test_archive_and_publish_course_lifecycle`; `tests/unit/test_course_service.py::TestCourseOperations::test_archiving_and_publishing_lifecycle` | PASS |
| FR-06 (topic create, edit, delete, order) | `tests/integration/test_course_api.py::TestTopicManagementApi::test_update_topic_as_owner`; `::TestTopicManagementApi::test_delete_topic_success_and_safety_checks` | PASS |
| FR-07 (prerequisites, reject cycles) | `tests/integration/test_course_api.py::TestPrerequisiteManagementApi::test_prerequisite_addition_and_cycle_prevention`; `tests/unit/test_course_service.py::TestTopicOperations::test_prerequisite_graph_and_cycle_detection` | PASS |
| FR-13 (graded submission, one transaction) | `tests/unit/test_quiz_service.py::TestQuizServiceSubmissionAndGrading::test_submit_quiz_attempt_scoring_and_atomic_persistence`; `tests/unit/test_quiz_scoring.py::TestBasisPathScoring::test_basis_path_1_all_correct_scoring`; `tests/integration/test_quiz_api.py::TestQuizApiTakingAndGrading::test_end_to_end_quiz_lifecycle` | PASS |
| FR-16 (mastery recalculation) | `tests/integration/test_adaptive_api.py::TestRecalculateMasteryEndpoint::test_recalculate_mastery_tc_16_1`; `tests/unit/test_mastery_calculator.py::TestTC161WorkedExample::test_tc_16_1_latest_four_responses_initial_parameters` | PASS |
| FR-17 (mastery classification) | `tests/unit/test_mastery_policy.py::test_classify_boundary_weak`, `::test_classify_boundary_developing_lower`, `::test_classify_boundary_developing_upper`, `::test_classify_boundary_proficient` | PASS |
| FR-18 (ordered recommendations) | `tests/integration/test_adaptive_api.py::TestRecommendationsEndpoint::test_get_recommendations_tc_18_3_scenario`; `tests/unit/test_recommendation_strategy.py::TestTC18M1BaselineScenarios::test_tc_18_4_determinism_and_name_tie_breaking` | PASS |
| FR-19 (rationale for each topic) | `tests/unit/test_recommendation_strategy.py::TestPrerequisiteAndBoundaryEdgeCases::test_recommendation_rationale_non_empty`; `tests/integration/test_adaptive_api.py::TestRecommendationsEndpoint::test_get_recommendations_tc_18_3_scenario` | PASS |
| NFR-06 (privacy of results) | `tests/integration/test_progress_api.py::TestStudentProgressEndpoint::test_get_progress_forbidden_cross_student_access`; `tests/integration/test_course_api.py::TestEnrollmentApi::test_student_enrollment_privacy_nfr06` | PASS |
| NFR-14 (plain error messages, no stack traces) | `tests/unit/test_logging.py::TestExceptionHandlerLogging::test_http_exception_handler_logs_server_errors`; `tests/unit/test_logging.py::TestSensitiveDataRedactionFilter::test_redacts_bearer_jwt_tokens`; `tests/integration/test_failure_injection.py::TestFailureInjection::test_database_lock_during_authentication_returns_json_envelope` | PASS |
| NFR-17 (>= 80% coverage) | Coverage run in section 2.3 (95% total; 94.9% for engine and services) | Met |

Note on FR-04 to FR-07: the final RTM (Hiba Zulfiqar, PR #11) marks these Verified with the same tests that pass above.

---

## 8. Not Tested, Limitations, and Known Document Gaps

### 8.1 Not tested in this session

| Area | Status |
| :--- | :--- |
| NFR-01, NFR-02 (load and performance) | **Not measured.** The RTM lists these as Not Verified. No load test was run. |
| NFR-12, NFR-13 (usability, viewport) | **Not measured.** No usability test or cross-browser viewport test was run. |
| PostgreSQL | **Not run.** The suite runs on SQLite (the default `DATABASE_URL` is `sqlite:///./adaptlearn.db`). The code is written to be PostgreSQL-compatible, but this is untested. |
| Frontend tests | **Not run in this session.** `frontend/node_modules` does not exist, so `npm test` was not run. The frontend has 4 Node tests in `frontend/test/client_auth.test.js` (lines 36, 56, 68, 80). CI runs `npm test` (`ci.yml`, line 83). |
| Python 3.10 (CI version) | **Not run.** This run used Python 3.12.16. CI uses Python 3.10. |
| Branch coverage | **Not measured.** All coverage figures are statement coverage. |
| CI run on GitHub | Not run by the tester. The SQA lead checked GitHub Actions: both jobs (backend tests, frontend build including `npm test`) passed on PRs #8, #9, #10 and #11. |

### 8.2 Stale documents found (not edited in this session)

This session was limited to two files. These items need an update by the owners:

- **RTM**: the items found on this branch (246-test header, FR-04 to FR-07 "Not Implemented", unresolved FR-20 and NFR-06 test names, Python version) are fixed in the final RTM merged in PR #11. All its test IDs resolve under `pytest --collect-only`.
- **Defect log, OPEN rows DEF-FND-007 to DEF-FND-012**: the test names in the "Retest Evidence" column are planned regression tests that are not written yet. The rows now say so. They stay OPEN. (DEF-FND-006 is now CLOSED, see the addendum.)
- **Defect log, DEF-CONC-001 to DEF-CONC-003**: detail records are marked RESOLVED, but they have no row in the Section 2 table.
- **Defect log, CI-001, DEF-FND-035, DEF-M3-002**: no detailed record in Section 3. The DEF-FND-035 row and the DEF-M3-001 record were updated as described in the defect log.

### 8.3 Other limitations

- The test-count history for 246 (22 Nov) was not re-measured. The other history counts were verified by collecting tests on archived copies of each commit. They were not full runs.
- The frontend and the load and usability tests are outside this report's coverage.

---

## 9. Sign-off

| Role | Name | Status |
| :--- | :--- | :--- |
| Tester / author | Mustajaab Ul Fida Qadri (M2 quiz owner) | Prepared 7 Dec 2026 |
| Reviewer (SQA lead) | Toqeer Ahmed | Reviewed and approved 7 Dec 2026 |

Result of this run: 489 tests passed, 0 failed, 0 xfail, 0 skipped on commit `2bea4a9`. Coverage 95% for `app/`, 94.9% for engine and services. Lint and McCabe checks passed.
