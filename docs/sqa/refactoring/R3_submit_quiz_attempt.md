# R3: `QuizService.submit_quiz_attempt` long method (McCabe 17)

**Smell:** Long Method, with high cyclomatic complexity.
**Location:** `backend/app/services/quiz_service.py::QuizService.submit_quiz_attempt`
**Status:** Refactored (Extract Method only, no behaviour change).

---

## Why it matters for AdaptLearn

`submit_quiz_attempt` is the grading path for FR-13 (automated grading) and FR-14 (attempt results). It also holds the single-transaction rule from NFR-08: the attempt, its answers, the question statistics and the adaptive engine responses must be saved together or not at all.

At complexity 17, the method needs at least 17 independent test paths to cover it fully. It mixes validation, scoring, persistence and response building in one block. A mistake in any one part is hard to see in review, and that is the risk for both scoring and atomicity.

## Detection

```
cd backend
ruff check app/services/quiz_service.py --isolated --select C901 --no-cache --config 'lint.mccabe.max-complexity=1'
```

`--isolated` is needed because `pyproject.toml` has a temporary per-file ignore for this file. The threshold of 10 is the project gate.

**Before:** `C901 submit_quiz_attempt is too complex (17 > 1)`

---

## Characterization tests (added before the refactor)

New file: `backend/tests/unit/test_quiz_submit_characterization.py`

The existing suites already cover the 404, unpublished, enrolment, duplicate, foreign-question, out-of-bounds, unanswered-question and rollback branches. The new tests pin the behaviour that no existing test asserted:

- Error details and status codes, checked exactly:
  `test_missing_quiz_returns_404_with_exact_detail`,
  `test_unpublished_quiz_returns_400_with_exact_detail`,
  `test_zero_question_published_quiz_returns_400`,
  `test_duplicate_submission_returns_400_with_exact_detail`,
  `test_foreign_question_returns_400_with_exact_detail`,
  `test_out_of_bounds_option_returns_422_with_exact_detail`.
- Check order:
  `test_unpublished_check_runs_before_enrollment_check`,
  `test_repeated_foreign_id_reports_foreign_error_not_duplicate`.
- Nothing is written when validation fails: `test_rejected_submission_writes_nothing`.
- Response and persisted rows:
  `test_partial_submission_grades_only_submitted_answers`,
  `test_response_and_persisted_attempt_summary_agree`,
  `test_topic_breakdown_sorted_by_topic_id_with_zero_scores`,
  `test_adaptive_responses_one_per_answer_with_normalised_difficulty`.
- Question statistics:
  `test_question_stats_created_with_topic_title_when_topic_row_exists`,
  `test_question_stats_topic_name_falls_back_when_no_topic_row`,
  `test_repeat_attempt_increments_existing_question_stats`.
- Logging:
  `test_success_is_logged_at_info_with_percentage_score`,
  `test_commit_failure_is_logged_at_error_level`.
- Persistence failure:
  `test_commit_failure_returns_500_with_exact_detail_and_chains_cause`,
  `test_retry_after_failed_commit_succeeds_with_single_attempt`.

Total: 20 tests. The existing test files were not edited.

**Run on the ORIGINAL code** (`quiz_service.py` from `HEAD`, before any change):

```
20 passed, 2 warnings in 1.20s
```

The whole unit directory was also run on the original code. This run hit a test-isolation issue that was fixed afterwards (see Known limitations), and the final result is:

```
322 passed, 4 warnings in 23.06s
```

The 2 warnings are the existing `HTTP_422_UNPROCESSABLE_ENTITY` deprecation, which the original code also raises.

---

## BEFORE

**Signature (lines 388 to 586, 199 lines):**

```python
def submit_quiz_attempt(
    self,
    quiz_id: int,
    student_id: int,
    payload: QuizAttemptSubmitRequest,
) -> AttemptResultResponse:
```

**Responsibilities, in order:**

1. Load the quiz. Raise 404 if it does not exist.
2. Raise 400 if the quiz is not published.
3. Check that the student is enrolled (403).
4. Build the question lookup. Raise 400 if the quiz has no questions.
5. Count total questions per topic.
6. For each submitted answer, check for a duplicate (400), a foreign question (400) and an option index out of bounds (422).
7. Mark each answer. Count points, count correct answers per topic and build the graded answer rows.
8. Compute the overall score (rounded to 4 decimal places) and the UTC timestamp.
9. Build the per-topic score breakdown.
10. In one database transaction: insert the attempt, insert the answers, create or update question statistics, record adaptive responses, and commit.
11. On any persistence error: roll back, log the error, and raise 500 with the exception text in `detail`.
12. Log success and build the response.

**Complexity:** 17 (ruff C901, threshold 1).

---

## AFTER

**Complexity table** (ruff C901, threshold 0, so every function is listed):

| Function | McCabe (after) | Notes |
|---|---|---|
| `submit_quiz_attempt` | **1** (was 17) | Orchestration only |
| `_load_gradable_quiz` | 4 | Steps 1 to 4: lookup, publish, enrolment, zero-question check |
| `_init_topic_stats` | 3 | Step 5 |
| `_grade_answers` | 6 | Step 6 and 7: duplicate, foreign, bounds, correct |
| `_build_topic_scores` | 1 | Step 9 |
| `_persist_attempt` | 2 | Step 10 and 11: the transaction, rollback, error |
| `_add_attempt_summary` | 1 | Step 10, part 1 |
| `_add_attempt_answers` | 2 | Step 10, part 2 |
| `_update_question_stats` | 4 | Step 10, part 3 (FR-24) |
| `_record_adaptive_responses` | 2 | Step 10, part 4 (FR-16) |

All new helpers are at or below 8. Each is a private method (leading underscore) of `QuizService`.

**Lines:** `submit_quiz_attempt` is 38 lines (389 to 426). The file grew from 737 to 817 lines because each helper has its own signature and docstring.

**New `submit_quiz_attempt`:**

```python
def submit_quiz_attempt(
    self,
    quiz_id: int,
    student_id: int,
    payload: QuizAttemptSubmitRequest,
) -> AttemptResultResponse:
    """Evaluate answers, calculate scores, and persist all records atomically (FR-13, NFR-08)."""
    quiz = self._load_gradable_quiz(quiz_id, student_id)

    topic_stats = self._init_topic_stats(quiz)
    graded_answers, earned_points = self._grade_answers(quiz, quiz_id, payload, topic_stats)

    total_questions = len(quiz.questions)
    overall_score = round(earned_points / total_questions, 4) if total_questions > 0 else 0.0
    submitted_at_str = datetime.now(timezone.utc).isoformat()
    topic_scores = self._build_topic_scores(topic_stats)

    assigned_attempt_id = self._persist_attempt(
        quiz=quiz,
        quiz_id=quiz_id,
        student_id=student_id,
        overall_score=overall_score,
        total_questions=total_questions,
        submitted_at_str=submitted_at_str,
        graded_answers=graded_answers,
    )

    return AttemptResultResponse(
        attempt_id=assigned_attempt_id,
        quiz_id=quiz.id,
        quiz_title=quiz.title,
        score=overall_score,
        total_questions=total_questions,
        correct_answers=int(earned_points),
        submitted_at=submitted_at_str,
        topic_scores=topic_scores,
        answers=graded_answers,
    )
```

**Extract Method only.** Each helper moved existing lines without changing them. The changes are:

- The zero-question check moved into `_load_gradable_quiz`, after the enrolment check. This keeps the original order. The check is `not quiz.questions`, which is equivalent to the original `not quiz_question_map`, because the map is built from the same list.
- `_persist_attempt` keeps the single `with session` block, the single `try` and the single `commit`. The four write steps run inside that block. The `except` still rolls back, logs and raises.
- A `sqlalchemy.orm.Session` type import was added for the helper type hints.

---

## Behaviour-preservation evidence

| Check | Command | Result |
|---|---|---|
| Characterization, original code | `pytest tests/unit/test_quiz_submit_characterization.py -q -p no:cacheprovider` | `20 passed, 2 warnings in 1.20s` |
| Characterization, original code, unit directory | `pytest tests/unit -q -p no:cacheprovider` | `322 passed, 4 warnings in 23.06s` |
| Scoring, service, API and characterization suites, after | `pytest tests/unit/test_quiz_scoring.py tests/unit/test_quiz_service.py tests/integration/test_quiz_api.py tests/unit/test_quiz_submit_characterization.py -q -p no:cacheprovider` | `49 passed, 4 warnings in 2.59s` |
| Full suite, after | `pytest tests -q -p no:cacheprovider` | `======================= 460 passed, 6 warnings in 44.76s =======================` |
| Lint, after | `ruff check . --no-cache` | `All checks passed!` |

The full suite has 460 tests: the 440 that existed before, plus the 20 new characterization tests.

---

## Known limitations

- **CAPA-M3-08 (not changed):** The 500 response still puts the raw exception text (`{exc!s}`) into `detail`. This was left as is on purpose. It is a separate CAPA and fixing it would change the response body.
- **Unreachable defensive branches (kept for parity, not tested):** The `else 0.0` in the score and topic-score expressions cannot run, because the zero-question check runs first. The code keeps them to avoid any behaviour change.
- **Test isolation (fixed in the new file only):** `tests/unit/test_migrations.py` runs Alembic, and its `env.py` calls `logging.config.fileConfig`, which disables existing loggers. After that test runs, `app.services.quiz_service` emits nothing, so `caplog` assertions failed in unit-directory order. The new file attaches its own handler and re-enables the logger for each test. Existing tests were not changed.
- **Layer rule (pre-existing, not changed):** AGENTS.md says services call repositories only. `submit_quiz_attempt` still opens a session and uses ORM models directly. This is outside R3's scope.
- **Ruff at threshold 1:** With `--isolated --max-complexity=1`, ruff reports 20 functions in `quiz_service.py`. Seven of them are new helpers with complexity above 1. The other 13 were already reported before the refactor. The project gate (threshold 10, with the file ignore) reports `All checks passed!`.
