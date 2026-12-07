# AdaptLearn — Milestone 2 Submission Checklist
## Software Construction (SE423) & Software Quality Assurance (SE431)

> **Repository**: [https://github.com/toqeer-ahmed/AdaptLearn](https://github.com/toqeer-ahmed/AdaptLearn)<br>
> **Target Baseline Branch**: `integration/m2-mustajaab`<br>
> **Verified Commit Baseline**: Clean integration working tree<br>
> **Test Status**: **260 / 260 Automated Tests Passing (100%)**<br>
> **Static Analysis**: **0 Ruff Errors, 0 Warnings**

---

## 1. Primary Milestone Reports for Submission

Two dedicated, standalone Markdown reports have been compiled in accordance with the official course rubrics:

| Course | Required Report Document | Path in Repository | Status | Key Focus Areas |
| :--- | :--- | :--- | :---: | :--- |
| **SE423** | **Software Construction & Development Report** | [`docs/milestone2/SE423_Milestone2_Report.md`](file:///d:/Study%20Material/Seven%20Semester/Software%20Quality%20Assurance%20SE431/Project/docs/milestone2/SE423_Milestone2_Report.md) | **Ready** | Architecture, GoF Design Patterns (Factory Method, Strategy, Repository), Defensive Programming, Concurrency & Thread Safety, SOLID Principles, Team Contributions. |
| **SE431** | **Software Quality Assurance Report** | [`docs/milestone2/SE431_Milestone2_Report.md`](file:///d:/Study%20Material/Seven%20Semester/Software%20Quality%20Assurance%20SE431/Project/docs/milestone2/SE431_Milestone2_Report.md) | **Ready** | Desk-Based Fagan Reconciliation (40 findings), Batch 1 Security Rework, Static Analysis (Ruff/MyPy/Oxlint), V&V Plan, RTM Traceability (47 reqs), Risk Register, Defect & CAPA Log. |

### PDF Export Instructions
Because direct headless CLI printing is restricted by OS execution permissions, both reports are formatted with clean GitHub Flavored Markdown, high-contrast tables, and standardized section headings for instant PDF export:
1. **Option A (VS Code / Antigravity IDE)**: Open the Markdown report $\to$ Press `Ctrl+Shift+P` $\to$ Select **Markdown PDF: Export (pdf)**, or right-click the preview and select **Print to PDF**.
2. **Option B (Web Browser)**: Open the rendered Markdown in GitHub or a markdown viewer $\to$ Press `Ctrl+P` $\to$ Select **Save as PDF** (Margins: Default, Background graphics: Checked).

---

## 2. Supporting SQA Evidence & Technical Packages

All supporting documentation is organized and reconciled with actual repository code:

| Artifact Description | Location in Repository | Reconciliation Status |
| :--- | :--- | :---: |
| **Requirements Traceability Matrix (RTM)** | [`docs/sqa/requirements_traceability_matrix.md`](file:///d:/Study%20Material/Seven%20Semester/Software%20Quality%20Assurance%20SE431/Project/docs/sqa/requirements_traceability_matrix.md) | **Reconciled** (39 Verified, 4 Not Implemented, 4 Not Verified) |
| **Test Execution Report** | [`docs/sqa/test_execution_report.md`](file:///d:/Study%20Material/Seven%20Semester/Software%20Quality%20Assurance%20SE431/Project/docs/sqa/test_execution_report.md) | **Reconciled** (260 automated tests across 25 suites) |
| **Defect Log (IEEE 1044)** | [`docs/sqa/defect_log.md`](file:///d:/Study%20Material/Seven%20Semester/Software%20Quality%20Assurance%20SE431/Project/docs/sqa/defect_log.md) | **Reconciled** (14 resolved, 1 accepted risk, 2 open baseline) |
| **Risk Register** | [`docs/sqa/risk_register.md`](file:///d:/Study%20Material/Seven%20Semester/Software%20Quality%20Assurance%20SE431/Project/docs/sqa/risk_register.md) | **Reconciled** (10 active risks tracked with mitigations) |
| **Verification & Validation (V&V) Plan**| [`docs/sqa/verification_validation_plan.md`](file:///d:/Study%20Material/Seven%20Semester/Software%20Quality%20Assurance%20SE431/Project/docs/sqa/verification_validation_plan.md) | **Reconciled** (IEEE Std 1012 V&V tasks and responsibilities) |
| **Fagan Inspection Reconciliation** | [`docs/sqa/fagan_findings_reconciliation.md`](file:///d:/Study%20Material/Seven%20Semester/Software%20Quality%20Assurance%20SE431/Project/docs/sqa/fagan_findings_reconciliation.md) | **Reconciled** (Independent audit of all 40 findings) |
| **Fagan Inspection Procedure Suite** | [`docs/sqa/inspection/`](file:///d:/Study%20Material/Seven%20Semester/Software%20Quality%20Assurance%20SE431/Project/docs/sqa/inspection/) | **Prepared** (Agenda, checklist, findings log, attendance, action items) |
| **Static Analysis Report** | [`docs/sqa/static_analysis_report.md`](file:///d:/Study%20Material/Seven%20Semester/Software%20Quality%20Assurance%20SE431/Project/docs/sqa/static_analysis_report.md) | **Reconciled** (188 baseline issues $\to$ 0 errors) |
| **Alembic Database Migrations** | [`backend/alembic/`](file:///d:/Study%20Material/Seven%20Semester/Software%20Quality%20Assurance%20SE431/Project/backend/alembic/) | **Active** (12 relational tables versioned in repository) |
| **Structured Application Logging** | [`backend/app/core/logging.py`](file:///d:/Study%20Material/Seven%20Semester/Software%20Quality%20Assurance%20SE431/Project/backend/app/core/logging.py) | **Active** (Sensitive data redaction filter & exception handling) |
| **Multithreaded Concurrency Suite** | [`backend/tests/integration/test_concurrency.py`](file:///d:/Study%20Material/Seven%20Semester/Software%20Quality%20Assurance%20SE431/Project/backend/tests/integration/test_concurrency.py) | **Active** (5 parallel ThreadPoolExecutor tests) |
| **AI Usage Log** | [`docs/ai-usage-log.md`](file:///d:/Study%20Material/Seven%20Semester/Software%20Quality%20Assurance%20SE431/Project/docs/ai-usage-log.md) | **Reconciled** (Chronological AI assistance audit trail) |

---

## 3. Fast Verification Commands

To verify the submission state independently on any evaluator workstation:

```powershell
# 1. Run all 260 automated tests (Execution duration: ~112s)
backend\venv\Scripts\pytest backend\tests -q

# 2. Verify pure engine architecture isolation (AST scanner)
backend\venv\Scripts\pytest backend\tests\architecture\test_layers.py -q

# 3. Verify static analysis cleanliness
ruff check backend

# 4. Verify Batch 1 security rework regression tests
backend\venv\Scripts\pytest backend\tests\integration\test_batch1_security.py -q

# 5. Verify multithreaded concurrency safety
backend\venv\Scripts\pytest backend\tests\integration\test_concurrency.py -q
```

---

## 4. Final Submission Checklist

- [x] Both Markdown milestone reports authored under `docs/milestone2/`.
- [x] All 260 automated backend tests verified passing.
- [x] Ruff lint check clean across all backend modules (0 errors).
- [x] GoF Design Patterns verified with real code and unit tests (Factory Method, Strategy, Repository).
- [x] Real multithreaded concurrency verified with ThreadPoolExecutor test suite.
- [x] Sawaiz's 40 inspection findings reconciled; Batch 1 critical security defects fixed and verified.
- [x] Transparent SQA disclosure: Desk-based disposition documented without claiming false IEEE 1028 meeting attendance.
- [x] SQA documentation updated and synchronized (RTM, Defect Log, Test Execution Report, Risk Register).
- [x] Student defense topics clearly documented per rubric.
