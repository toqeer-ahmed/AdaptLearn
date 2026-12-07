# R4: `LearningPathService.get_learning_path` (Long Method, McCabe 19)

**Course link:** SE423 M3, "Refactoring & code-smell remediation".
**File:** `backend/app/services/learning_path_service.py`
**Owner:** Hiba (from the log index in `REFACTORING_LOG.md`).
**Method used:** Extract Method only. No behaviour was changed.

---

## 1. The smell

**Long Method, high cyclomatic complexity.** `get_learning_path` did seven jobs in one body. It had 185 lines and a McCabe complexity of 19. The complexity gate in `backend/pyproject.toml` is 10.

**Why it matters for AdaptLearn.** This method decides what a student may see and what they should study next. It handles access control (NFR-06), prerequisite unlocking (FR-18) and recommendations (FR-19). A bug in one branch can hide the wrong topics or expose another student's data. A method with 19 independent paths needs at least 19 tests to cover each path. It is also hard to review for security mistakes.

## 2. Detection

Command (run from `backend/`):

```
ruff check app/services/learning_path_service.py --isolated --select C901 --no-cache --config 'lint.mccabe.max-complexity=1'
```

`--isolated` is needed because `pyproject.toml` has a temporary per-file ignore for this file. The ignore was not edited.

## 3. Characterization tests (written before the refactor)

New file: `backend/tests/unit/test_learning_path_characterization.py`. It has 29 tests. They pin branches that the existing unit and integration tests did not assert:

**Role and check ordering**
- `test_role_is_case_and_whitespace_insensitive`
- `test_missing_course_is_checked_before_unknown_role`
- `test_missing_course_returns_404_before_any_mastery_lookup`
- `test_student_privacy_check_precedes_enrollment_check`
- `test_non_enrolled_student_gets_exact_forbidden_message`
- `test_instructor_not_owner_gets_exact_forbidden_message`
- `test_unknown_role_gets_exact_forbidden_message`
- `test_instructor_owner_may_view_any_student_path`
- `test_instructor_owner_does_not_require_enrollment_check`
- `test_instructor_missing_course_gets_404`

**Path assembly**
- `test_empty_course_skips_mastery_and_engine`
- `test_topics_requested_with_active_only_true`
- `test_path_follows_repository_order_not_order_index`
- `test_item_fields_pass_through_from_topic`
- `test_topic_without_responses_is_not_assessed_with_zero_score`
- `test_proficient_prerequisite_unlocks_dependent_and_counts_completed`
- `test_proficient_topic_with_locked_prerequisite_is_completed_but_not_unlocked`
- `test_completion_percentage_rounded_to_two_decimals`
- `test_mastery_uses_course_settings_for_requested_course`

**Prerequisite unlocking**
- `test_locked_reason_uses_prerequisite_title_and_level`
- `test_prerequisite_missing_from_active_topics_falls_back_to_id`
- `test_first_non_proficient_prerequisite_in_list_is_reported`
- `test_topic_with_multiple_proficient_prerequisites_is_unlocked`
- `test_prerequisite_ids_reported_even_when_locked`

**Recommendation engine contract**
- `test_engine_receives_only_unlocked_non_proficient_candidates`
- `test_candidate_input_carries_level_score_and_prereqs`
- `test_engine_rationale_is_copied_verbatim_onto_item`
- `test_recommended_flag_follows_engine_output_for_topic_id`
- `test_engine_tag_is_applied_by_topic_id_even_for_locked_topic`

**Observed quirk, pinned as-is.** The last test shows that a topic is tagged `is_recommended=True` when the engine returns its ID, even if the topic is locked. The engine only receives unlocked candidates, so this should not happen in practice. The test pins the current behaviour and does not treat it as a requirement. Changing it is a separate decision.

**Run on the ORIGINAL code (before any refactoring):**

```
29 passed in 0.56s
```

## 4. BEFORE

**Signature:** `get_learning_path(self, course_id: int, student_id: int, current_user_id: int, current_user_role: str) -> LearningPathResponse`

**Lines:** 73 to 257 (185 lines). **McCabe complexity: 19.**

Responsibilities in one body, in order:

1. Normalise the role (`lower().strip()`).
2. Load the course. Raise 404 if it is missing.
3. Check authorization. Students must own the path and be enrolled. Instructors must own the course. Any other role gets 403.
4. Load active topics. Return an empty response early when there are none.
5. Load mastery parameters and build the calculator.
6. Compute the score and level for each topic.
7. Collect the prerequisite IDs for each topic.
8. Phase 1: decide unlocks and build the locked-reason text.
9. Phase 2: build the candidate list, call the M3 engine and map the rationales.
10. Assemble one `TopicPathItem` per topic and count unlocked and completed topics.
11. Compute the completion percentage and return the response.

## 5. AFTER

### 5.1 New `get_learning_path` (lines 75 to 113)

The docstring is unchanged and omitted here.

```python
role = current_user_role.lower().strip()

course = self._load_course_or_404(course_id)
self._authorize_viewer(course, role, student_id, current_user_id, course_id)

topics = self.course_repo.list_course_topics(course_id, active_only=True)
if len(topics) == 0:
    return self._empty_path_response(course_id, student_id)

mastery_map = self._compute_mastery(course_id, student_id, topics)
prereq_map = self._collect_prerequisites(topics)
unlock_map = self._evaluate_unlocks(topics, mastery_map, prereq_map)
recommended_map = self._recommend(topics, mastery_map, prereq_map, unlock_map)

return self._assemble_response(
    course_id, student_id, topics, mastery_map, prereq_map, unlock_map, recommended_map
)
```

Each step from the BEFORE list maps to one helper. The branch logic, messages, status codes and repository call order were moved without change.

### 5.2 Complexity per function

Measured with the detection command above (`max-complexity=1`, so every function is listed).

| Function | Lines | McCabe (after) |
|---|---|---|
| `get_learning_path` (was 19) | 75 to 113 (39) | **2** |
| `_load_course_or_404` | 119 to 127 | 2 |
| `_authorize_viewer` | 129 to 161 | 6 |
| `_empty_path_response` | 164 to 174 | 1 |
| `_compute_mastery` | 176 to 187 | 2 |
| `_collect_prerequisites` | 189 to 194 | 2 |
| `_evaluate_unlocks` | 196 to 207 | 2 |
| `_locked_reason` | 209 to 224 | 3 |
| `_recommend` | 226 to 244 | 1 |
| `_build_candidates` | 246 to 268 | 3 |
| `_assemble_response` | 270 to 300 | 1 |
| `_build_path_item` | 303 to 325 | 1 |
| `_get_topic_title` (unchanged) | 328 to 333 | 3 |

Target met: `get_learning_path` is 2 (target 6 or less). Every new helper is 6 or less (target 8 or less). The file went from 284 lines to 348 lines. Most of the increase is the docstrings and signatures of the helpers.

## 6. Behaviour-preservation evidence

**Targeted suites after the refactor** (characterization, unit service, integration API, schemas):

```
75 passed, 1 warning in 7.73s
```

**Full suite after the refactor** (`pytest tests -q -p no:cacheprovider`):

```
469 passed, 4 warnings in 44.75s
```

469 is the 440 existing tests plus the 29 new characterization tests. The 440 figure comes from the task brief. It was not measured in this session.

**Lint:** `ruff check . --no-cache` reported `All checks passed!`

No existing test was edited.

## 7. Follow-up

- The temporary per-file ignore for `learning_path_service.py` in `backend/pyproject.toml` is still present. It was not edited, as the task required. It can be removed once R4 is merged.
- `REFACTORING_LOG.md` still lists R4 as "In progress". It was not edited.
