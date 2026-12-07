# Formal Fagan Technical Inspection — Master Action Items Log\n
> **Project**: AdaptLearn (SE423 / SE431)<br>
> **Methodology**: Fagan Formal Inspection Process (IEEE Std 1028 / IEEE Std 1044)<br>
> **Source Baseline**: Sawaiz Fagan Inspection (`FND-01` through `FND-40`) & Desk-Based Disposition<br>
> **Document Status**: Active Implementation Tracker (Desk Review Baseline)<br>
> **Procedural Note**: A synchronous formal inspection meeting was not convened due to project schedule constraints. Action items reflect the author-led desk-based disposition recorded in [fagan_findings_disposition.md](fagan_findings_disposition.md) and [fagan_rework_plan.md](fagan_rework_plan.md).\n
---\n
## 1. Action Item Governance & Workflow\n
All confirmed defects requiring code changes convert into formal, trackable Action Items across four sequential, prioritized batches to prevent regressions:\n
```mermaid
flowchart LR
    B1["Batch 1: Authentication & Authorization<br>(Priority 1: Immediate)"] --> B2["Batch 2: Grading & Mastery Correctness<br>(Priority 2: High)"]
    B2 --> B3["Batch 3: Database & Data Integrity<br>(Priority 3: Normal)"]
    B3 --> B4["Batch 4: Quality, Architecture & Hygiene<br>(Priority 4: Low)"]
```\n
### Batch 1: Authentication & Authorization (Priority 1 — Immediate)\n
| Action ID | Finding Ref | Technical Scope & Description | Assigned Owner | Priority | Required Regression Test | Implementation Status |
| :---: | :---: | :--- | :---: | :---: | :--- | :---: |
| **ACT-01** | `FND-01` | Add `require_role('instructor')` and course ownership check to GET/PUT adaptive settings; require authenticated student enrollment on recommendations; restrict `POST /recalculate-mastery` to instructors/course owners. | Toqeer Ahmed | P1 | `test_adaptive_endpoints_reject_unauthenticated_and_non_owners` | `[Ready for Rework]` |
| **ACT-02** | `FND-02` | Verify `dev_id` exists in UserRepository before granting principal. Enforce `ALLOW_DEV_TOKENS=False` outside development; refuse application startup if default JWT secret is detected in production. | Toqeer Ahmed | P1 | `test_dev_token_nonexistent_user_rejected` | `[Ready for Rework]` |
| **ACT-03** | `FND-03` | Wrap default account seeding behind an explicit development environment guard (`if settings.ENVIRONMENT == 'development':`). | Toqeer Ahmed | P1 | `test_user_repository_does_not_seed_in_production` | `[Ready for Rework]` |
| **ACT-04** | `FND-05` | Validate that every supplied `question_id` exists, is active (`is_active=True`), and strictly belongs to the target `course_id`; return HTTP 400 Bad Request on foreign questions. | Mustajaab Ul Fida Qadri | P1 | `test_create_quiz_rejects_foreign_course_questions` | `[Ready for Rework]` |
| **ACT-05** | `FND-13` | Restrict instructor enrollment queries strictly to courses owned by the querying instructor (`instructor_id == current_user.user_id`), or forbid cross-course student enrollment inspection. | Hiba Zulfiqar | P1 | `test_instructor_forbidden_from_viewing_unrelated_student_enrollments` | `[Ready for Rework]` |
| **ACT-06** | `FND-35` | If authenticated user ID does not exist in database, return HTTP 401 Unauthorized or HTTP 404 Not Found immediately. | Toqeer Ahmed | P1 | `test_auth_me_returns_401_for_nonexistent_user` | `[Ready for Rework]` |
\n---\n
### Batch 2: Grading & Mastery Correctness (Priority 2 — High)\n
| Action ID | Finding Ref | Technical Scope & Description | Assigned Owner | Priority | Required Regression Test | Implementation Status |
| :---: | :---: | :--- | :---: | :---: | :--- | :---: |
| **ACT-07** | `FND-06` | Pass the authenticated student's `user_id` from the endpoint into `AdaptiveService.get_recommendations`, query the student's real topic response history, and compute individualized mastery levels. | Toqeer Ahmed | P2 | `test_recommendations_vary_by_student_mastery_history` | `[Ready for Rework]` |
| **ACT-08** | `FND-07` | Compute total questions and maximum score strictly using active questions (`[q for q in quiz.questions if q.is_active]`); reject submitted answers targeting inactive questions. | Mustajaab Ul Fida Qadri | P2 | `test_quiz_scoring_ignores_soft_deleted_questions` | `[Ready for Rework]` |
| **ACT-09** | `FND-11` | 1) Retain immediate answer disclosure as intentional formative feedback per pedagogical design; 2) Record omitted questions as incorrect (`is_correct=False`) in adaptive history so skipping questions does not inflate mastery; 3) Enforce `idempotency_key` check in quiz submission to prevent duplicate attempt commits. | Mustajaab Ul Fida Qadri | P2 | `test_quiz_attempt_idempotency_and_omitted_questions_recorded` | `[Ready for Rework]` |
| **ACT-10** | `FND-12` | In `QuizService.update_question`, merge existing database question attributes with incoming patch attributes and validate the combined state before committing. | Mustajaab Ul Fida Qadri | P2 | `test_patch_question_options_alone_validates_against_existing_index` | `[Ready for Rework]` |
| **ACT-11** | `FND-24` | Format rationale string dynamically using the active `weak_threshold` from `CourseAdaptiveSettings` (e.g. `f'score < {weak_threshold:.2f}'`). | Toqeer Ahmed | P2 | `test_recommendation_rationale_reflects_custom_weak_threshold` | `[Ready for Rework]` |
| **ACT-12** | `FND-25` | Standardize system-wide default window size to $N = 5$ across database models, schemas, and engine calculation constants, matching M1 baseline. | Toqeer Ahmed | P2 | `test_adaptive_settings_default_window_size_consistent` | `[Ready for Rework]` |
\n---\n
### Batch 3: Database & Data Integrity (Priority 3 — Normal)\n
| Action ID | Finding Ref | Technical Scope & Description | Assigned Owner | Priority | Required Regression Test | Implementation Status |
| :---: | :---: | :--- | :---: | :---: | :--- | :---: |
| **ACT-13** | `FND-08` | Query `QuestionModel` directly by `topic_id` to verify if questions exist before deleting a topic; add a database foreign key constraint from `questions.topic_id` to `topics.id`. | Hiba Zulfiqar / Mustajaab | P3 | `test_topic_deletion_blocked_by_unanswered_question_bank_items` | `[Ready for Rework]` |
| **ACT-14** | `FND-09` | Update schema to `order_index: int | None = None`. Catch `IntegrityError` in the service layer and return HTTP 409 Conflict with an informative message. | Hiba Zulfiqar | P3 | `test_create_topics_without_order_index_auto_increments_cleanly` | `[Ready for Rework]` |
| **ACT-15** | `FND-10` | Standardize prerequisite evaluation rules across M3 and M4 using a single shared helper that filters out inactive prerequisites from dependency graphs. | Hiba Zulfiqar / Toqeer Ahmed | P3 | `test_deactivated_prerequisite_does_not_permanently_lock_learning_path` | `[Ready for Rework]` |
| **ACT-16** | `FND-17` | Rely strictly on database autoincrement primary keys. Catch `IntegrityError` on unique email violations and return clean HTTP 409 Conflict. | Toqeer Ahmed | P3 | `test_concurrent_registration_duplicate_email_returns_409` | `[Ready for Rework]` |
| **ACT-17** | `FND-18` | Normalize course code to uppercase and query using exact equality (`== func.upper(code)`) instead of SQL wildcard matching. | Hiba Zulfiqar | P3 | `test_course_code_with_underscore_does_not_collide` | `[Ready for Rework]` |
| **ACT-18** | `FND-19` | Log raw exceptions internally; return generic sanitized 500 error messages. Strip or mask sensitive field values (`password`, `token`) from validation error responses. | Toqeer Ahmed | P3 | `test_validation_error_redacts_password_input` | `[Ready for Rework]` |
| **ACT-19** | `FND-20` | Perform a dummy bcrypt verification against a static hash when user is not found to equalize response latency across valid and invalid emails. | Toqeer Ahmed | P3 | `test_login_timing_side_channel_mitigated` | `[Ready for Rework]` |
| **ACT-20** | `FND-26` | Store an immutable JSON snapshot of question text, options, and correct index with each attempt answer record at submission time. | Mustajaab Ul Fida Qadri | P3 | `test_attempt_review_reflects_historical_question_snapshot` | `[Ready for Rework]` |
| **ACT-21** | `FND-27` | Execute atomic SQL update expressions (`UPDATE ... SET times_answered = times_answered + 1`) at the database layer. | Mustajaab Ul Fida Qadri / Toqeer | P3 | `test_concurrent_quiz_submissions_independent_students` | `[Ready for Rework]` |
| **ACT-22** | `FND-31` | Add SQLAlchemy engine connect event listener executing `PRAGMA foreign_keys = ON;` for all SQLite connections. | Toqeer Ahmed | P3 | `test_sqlite_foreign_key_constraints_enforced` | `[Ready for Rework]` |
| **ACT-23** | `FND-33` | Implement pytest `tmp_path` fixture in `conftest.py` creating an isolated temporary SQLite database per test session. | Toqeer Ahmed | P3 | `test_suite_execution_does_not_modify_default_adaptlearn_db` | `[Ready for Rework]` |
| **ACT-24** | `FND-34` | Join `UserModel` or query user repository to display actual registered student full names in the instructor roster view. | Toqeer Ahmed | P3 | `test_instructor_roster_displays_actual_student_name` | `[Ready for Rework]` |
\n---\n
### Batch 4: Quality, Architecture & Hygiene (Priority 4 — Low)\n
| Action ID | Finding Ref | Technical Scope & Description | Assigned Owner | Priority | Required Regression Test | Implementation Status |
| :---: | :---: | :--- | :---: | :---: | :--- | :---: |
| **ACT-25** | `FND-14` | Filter archived course listings based on caller's identity and enrollment state, adhering to Decision D3. | Hiba Zulfiqar | P4 | `test_archived_courses_hidden_from_public_listings` | `[Ready for Rework]` |
| **ACT-26** | `FND-15` | Enforce parent course enrollment and archived status check in `get_topic` before returning topic details. | Hiba Zulfiqar | P4 | `test_get_topic_forbidden_for_unenrolled_student_in_private_course` | `[Ready for Rework]` |
| **ACT-27** | `FND-16` | Author recommendation: If `course.course_code` is set and non-empty, enforce that student MUST supply matching `enrollment_code` (reject missing code with 403 Forbidden). Mask `course_code` from student-facing public listings. | Hiba Zulfiqar | P4 | `test_private_course_requires_valid_code_for_enrollment` | `[Ready for Rework]` |
| **ACT-28** | `FND-21` | Mark practice quizzes as private or exclude them from public course quiz listings (`is_practice=True`); randomize question selection or weight by student mastery gaps. | Mustajaab Ul Fida Qadri | P4 | `test_practice_quiz_omitted_from_public_course_quiz_list` | `[Ready for Rework]` |
| **ACT-29** | `FND-23` | Remove hardcoded fallback token in `client.js`; enforce `localStorage` authentication token across all views; ensure `VITE_API_URL` environment configuration is respected. | Toqeer Ahmed | P4 | `test_frontend_auth_me_contract` | `[Ready for Rework]` |
| **ACT-30** | `FND-28` | Designate `courses` and `topics` as the authoritative single sources of truth; deprecate and remove legacy association tables. | Hiba Zulfiqar / Toqeer Ahmed | P4 | `test_authoritative_tables_governance` | `[Ready for Rework]` |
| **ACT-31** | `FND-29` | Encapsulate repository calls and access control logic within service layer methods; extend `test_layers.py` to assert routers do not import repositories. | Toqeer Ahmed | P4 | `test_router_architecture_boundaries_no_repository_imports` | `[Ready for Rework]` |
| **ACT-32** | `FND-30` | Refactor queries to batch-load using SQL joins or `in_()` filter clauses with grouped aggregations. | Hiba / Mustajaab / Toqeer | P4 | `test_course_listing_query_count_constant` | `[Ready for Rework]` |
| **ACT-33** | `FND-36` | Add CI workflow steps for `ruff check backend`, `npx --prefix frontend oxlint`, and `pytest --cov`. Pin core dependency versions in `requirements.txt`. | Toqeer Ahmed | P4 | `test_ci_pipeline_lint_and_coverage_jobs_configured` | `[Ready for Rework]` |
| **ACT-34** | `FND-37` | Refactor monolithic functions into discrete helper functions (e.g. separate token decoding, claim validation, and database lookup). | Hiba / Mustajaab / Toqeer | P4 | `test_ruff_c901_cyclomatic_complexity_clean` | `[Ready for Rework]` |
| **ACT-35** | `FND-39` | Replace `HTTP_422_UNPROCESSABLE_ENTITY` with `HTTP_422_UNPROCESSABLE_CONTENT` across all quiz modules. | Mustajaab Ul Fida Qadri | P4 | `test_pytest_warnings_zero_starlette_deprecations` | `[Ready for Rework]` |
| **ACT-36** | `FND-40` | Remove dead schemas or implement PATCH endpoints; populate `CurrentUser` course lists; replace magic fallback integer defaults with strict parameter validation. | Mustajaab / Toqeer | P4 | `test_no_unvalidated_magic_default_ids_in_quiz_service` | `[Ready for Rework]` |
\n---\n
## 2. Excluded Findings (No Implementation Action Required)\n
| Finding Ref | Original Severity | Exclusion Classification | Justification / Evidence |
| :---: | :---: | :--- | :--- |
| `FND-04` | Major (S1) | **Accepted Academic Prototype Risk** | FR-01 mandates role selection on registration; needed for academic demo scripts without admin seeding (`SEC-RSK-001`). |
| `FND-22` | Minor (S2) | **Already Fixed** | `client.js` sends `question_count` via query string matching FastAPI endpoint (`test_frontend_contracts.py`). |
| `FND-32` | Minor (S2) | **Already Fixed** | Alembic migration infrastructure implemented with 8 unit tests in `test_migrations.py`. |
| `FND-38` | Trivial (S3) | **Already Fixed** | `docs/requirements.md` tracked in Git; SQA test citations synchronized to authentic 246-test baseline. |\n