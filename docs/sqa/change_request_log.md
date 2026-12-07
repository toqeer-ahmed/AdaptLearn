# Software Change Request (CR) Log

> **Document Status**: Active Change Request Baseline
> **Project**: AdaptLearn
> **Course**: Software Quality Assurance (SE431)
> **Purpose**: Formal tracking of scope, design, and architecture changes across sprints.

---

## 1. Change Control Process
1. **Submission**: Team member identifies need for modification to existing requirement, schema, or architecture.
2. **Impact Analysis**: Evaluate impact on timeline, dependent modules, database schema, and test cases.
3. **Team Review**: Review in team meeting or PR discussion.
4. **Approval**: Unanimous or team lead sign-off required prior to implementation.
5. **Traceability**: Update RTM and documentation upon completion.

---

## 2. Change Request Table

| Change ID | Reason for Change | Affected Requirement | Affected Module | Impact Analysis | Approval Status (Approved / Rejected / Pending) | Implementation Status (Pending / In Progress / Implemented / Verified) |
| :--- | :--- | :--- | :---: | :--- | :---: | :---: |
| **CR-01** | SE423 Rubric Mandate for Creational Design Pattern (at least 1 creational pattern): Introduce GoF Factory Method pattern for recommendation strategies. | NFR-05, FR-18, DEF-ARCH-001 | M4, Architecture, Core Engine | Refactored AdaptiveService and recommendation_strategy.py to use RecommendationStrategyCreator abstraction. Pure engine isolation preserved. | **Approved** *(team lead sign-off, Toqeer Ahmed, 7 Dec 2026)* | **Implemented & Verified** *(18/18 tests passing in test_recommendation_strategy.py)* |
| **CR-02** | SE423 Concurrency Rubric Requirement: Introduce managed background task worker (ThreadPoolExecutor) for asynchronous instructor report generation. | NFR-08, NFR-14, FR-23 | M5, Infrastructure | Would add POST /courses/{id}/reports, GET /reports/{job_id}, and report_jobs database table. Requires thread-isolated sessions. | **Proposed (Requires Instructor / Team Confirmation)** | **Not Implemented / Unbuilt** *(Halted at approval gate per AGENTS.md Rule 5 & 8)* |

---

## 3. Detailed Change Request Records

### [CR-01]: Factory Method Creational Pattern for Recommendation Strategies
- **Date Submitted**: 2026-11-21
- **Requested By**: Toqeer Ahmed (Lead Engine Architect)
- **Affected Module(s)**: M4 (Adaptive Learning Engine), Architecture, Core Engine
- **Affected Requirement(s)**: NFR-05 (Pure Engine Isolation), FR-18 (Recommendation Ordering), DEF-ARCH-001

#### Reason for Change
The SE423 Milestone 2 Rubric mandates at least three distinct design patterns, including at least one Creational Design Pattern. Milestone 1 Section 7.3 originally relied on a flat dictionary lookup for strategy selection, which did not satisfy the formal creational design pattern grading criteria.

#### Proposed Modification
Introduce the Gang of Four (GoF) **Factory Method** creational pattern:
1. **Abstract Creator**: RecommendationStrategyCreator defining abstract create_strategy() -> RecommendationStrategy factory method and template method
ecommend(...).
2. **Concrete Creator**: RuleBasedStrategyCreator overriding create_strategy() to instantiate and return RuleBasedRecommendationStrategy.
3. **Creator Registry**: STRATEGY_CREATORS mapping identifiers to concrete creator types, accessed via get_strategy_creator().
4. **Client Refactoring**: AdaptiveService receives or resolves a RecommendationStrategyCreator and delegates object instantiation through the factory method.

#### Impact Analysis
- **Architecture & Interfaces**: RecommendationStrategy interface unchanged; callers can inject custom creators for extensibility.
- **Database Schema**: No database schema changes or migrations required.
- **Engine Isolation (NFR-05)**: Strictly preserved; zero web framework or ORM imports in app/engine/.
- **Schedule & Effort**: Implemented and verified in 2 hours.

#### Approval & Decision
- **Approval Status**: **Approved**. Signed off by the team lead, Toqeer Ahmed, on 7 Dec 2026 (step 4 of the change control process allows team lead sign-off). It was implemented and verified before sign-off, which is recorded here rather than hidden.
- **Implementation Status**: **Implemented & Verified**
- **Verification Evidence**: 18 passing tests in backend/tests/unit/test_recommendation_strategy.py (test_creator_abstraction_cannot_be_instantiated, test_rule_based_creator_returns_expected_strategy, test_creator_recommend_delegates_to_factory_method_product, test_polymorphic_subclass_creator, etc.).

---

### [CR-02]: Asynchronous Background Job Runner for Report Exports
- **Date Submitted**: 2026-11-21
- **Requested By**: Toqeer Ahmed (Lead SQA Engineer)
- **Affected Module(s)**: M5 (Analytics & Reporting), Backend Infrastructure
- **Affected Requirement(s)**: NFR-08 (Transaction Boundaries), NFR-14 (Reliability), FR-23 (Exportable Analytics)

#### Reason for Change
The SE423 Rubric requires a documented concurrency strategy matching real code. While synchronous request handling with ACID transactions is functional, generating heavy semester-wide student analytics exports on large cohorts could block HTTP worker threads.

#### Proposed Modification
Introduce an asynchronous job processing system:
1. When an instructor requests an export via POST /api/v1/courses/{id}/reports, return HTTP 202 Accepted with a job_id.
2. Offload the export compilation to a background worker pool (concurrent.futures.ThreadPoolExecutor).
3. Persist job progress in a report_jobs database table (PENDING, RUNNING, COMPLETED, FAILED).
4. Poll status via GET /api/v1/reports/{job_id}.

#### Impact Analysis
- **Architecture & Interfaces**: Requires new job management module backend/app/jobs/ and two new REST endpoints.
- **Database Schema**: Requires new database migration for report_jobs table.
- **Concurrency & Thread Safety**: Each thread must manage its own independent SQLAlchemy session; SQLite database lock timeout must be maintained.
- **Schedule & Effort**: Estimated 6-8 hours of implementation, migration, and concurrency testing.

#### Approval & Decision
- **Approval Status**: **Proposed (Requires Instructor / Team Confirmation)**
- **Implementation Status**: **Not Implemented / Unbuilt**
- **Governance Gate**: In strict compliance with AGENTS.md Rules 5 & 8, implementation has not commenced and is halted at the approval gate until formal team consensus or course faculty authorization is granted.

---

## 4. Change Request Submission Template

When submitting a future change request, copy and complete this block:

`markdown
### [CR-XXX]: Short Descriptive Title
- **Date Submitted**: YYYY-MM-DD
- **Requested By**: [Hiba / Mustajaab / Toqeer]
- **Affected Module(s)**: [M1 / M2 / M3 / M4 / M5 / Core / Architecture]
- **Affected Requirement(s)**: [REQ-ID]

#### Reason for Change
Explain why the change is necessary (e.g., technical limitation, requirement clarification, rubric alignment).

#### Proposed Modification
Describe the exact modification to specifications, interfaces, or code.

#### Impact Analysis
- **Architecture & Interfaces**: What schemas or endpoints change?
- **Database Schema**: Are database migrations required?
- **Dependent Modules**: Which teammate's module is impacted?
- **Schedule & Effort**: Estimated hours to implement and test.

#### Approval & Decision
- **Status**: Approved / Rejected / Deferred
- **Approved By**: [Team signatures]
- **Approval Date**: YYYY-MM-DD
- **Implementation Commit**: [Commit Hash once completed]
`

