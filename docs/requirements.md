# AdaptLearn: Requirements Baseline

> **Document Version**: 1.0.0  
> **Source**: Transferred verbatim from official Milestone 1 Report (§4.1–§5.2)  
> **Project**: AdaptLearn (SE423 / SE431)  
> **Status**: Confirmed Baseline with Proposed M2 Interpretations Flagged

---

## 1. Functional Requirements (FR)

### Module 1: User & Course Management (Hiba)

| ID | Priority | Requirement Statement | M1 Test Cases | Proposed M2 Interpretation / Decision |
| :---: | :---: | :--- | :--- | :--- |
| **FR-01** | **Must** | The system shall allow a user to register with name, email address, password and role (Student or Instructor). Email addresses shall be unique. | TC-01-1, TC-01-2, TC-01-3 | **Decision D5**: Password 8–72 characters (bcrypt limit), name 1–100, email $\le 254$. |
| **FR-02** | **Must** | The system shall allow a registered user to log in and log out with email address and password. | TC-02-1, TC-02-2, TC-02-3 | Returns signed JWT token with 60-minute expiry (NFR-04). Identical error for unknown email or wrong password. |
| **FR-03** | **Must** | The system shall restrict each function to the permitted roles; a user shall access only data belonging to their own role and courses. | TC-03-1, TC-03-2 | Enforced server-side via `require_role` dependency (NFR-05). |
| **FR-04** | **Must** | The system shall allow a student to enrol in a course with a course code given by the instructor and to view their enrolled courses. | TC-04-1, TC-04-2, TC-04-3 | Enforces unique `(student_id, course_id)` constraint in database (NFR-09). |
| **FR-05** | **Must** | The system shall allow an instructor to create, edit and archive courses. An archived course shall not accept new quiz attempts. | TC-05-1, TC-05-2 | Instructors edit only their own courses (403 otherwise). Archived courses hidden from student enrollment. |
| **FR-06** | **Must** | The system shall allow an instructor to create, edit and delete topics within a course. | TC-06-1, TC-06-2 | Topics maintain sequential `order_index`. |
| **FR-07** | **Must** | The system shall allow an instructor to define prerequisite topics for a topic and shall reject any circular dependency. | TC-07-1 to TC-07-4 | `Course.add_prerequisite` rejects self-prerequisites (`topic_id == prereq_id`), 2-cycles, 3-cycles, and cross-course topics (409 Conflict). |

---

### Module 2: Quiz & Assessment Engine (Mustajaab)

| ID | Priority | Requirement Statement | M1 Test Cases | Proposed M2 Interpretation / Decision |
| :---: | :---: | :--- | :--- | :--- |
| **FR-08** | **Must** | The system shall allow an instructor to create, edit and delete multiple-choice questions, each with a statement, two to five options, exactly one correct option, one topic, a difficulty (Easy, Medium, Hard) and an optional explanation. | TC-08-1 to TC-08-3 | **Decision D3**: 2–5 options in JSON array, single 0-based integer `correct_option_index`. |
| **FR-09** | **Must** | The system shall not delete a question that has been answered; it shall deactivate it, so that it is not used in new quizzes but stays in the stored history. | TC-09-1, TC-09-2 | Soft-delete flag `is_active = false` applied if `attempt_answers` reference the question. |
| **FR-10** | **Must** | The system shall allow an instructor to create a quiz from the question bank and to publish or unpublish it. | TC-10-1, TC-10-2 | **Decision D2**: Questions belong to one quiz (`quiz_id` foreign key). Only published quizzes visible to students. |
| **FR-11** | **Must** | The system shall allow an enrolled student to start an attempt on a published quiz. | TC-11-1 to TC-11-3 | Rejects non-enrolled students (403) and unpublished/archived quizzes (400). |
| **FR-12** | **Must** | The system shall allow an enrolled student to start a practice quiz for a topic, with questions chosen from the active questions of that topic; the number of questions is defined by the course settings. | TC-12-1, TC-12-2 | Generates practice quiz dynamically from active questions belonging to the specified topic. |
| **FR-13** | **Must** | The system shall allow a student to select one option per question and submit the attempt, and shall grade it automatically. | TC-13-1 to TC-13-5 | **Decision D6 & NFR-08**: Submission, grading, and mastery recalculation run in **one transaction** with row locks. |
| **FR-14** | **Must** | The system shall display the result of a submitted attempt: score, the student's answer and the correct answer for each question, and the explanation where one exists. | TC-14-1, TC-14-2 | Result accessible only to attempt owner and course instructor (`GET /attempts/{id}`). |
| **FR-15** | **Must** | The system shall store every submitted attempt and response and shall let a student view their attempt history for each course. | TC-15-1, TC-15-2 | Stored in `quiz_attempts` and `attempt_answers` tables. |

---

### Module 3: Adaptive Learning Engine (Toqeer)

| ID | Priority | Requirement Statement | M1 Test Cases | Proposed M2 Interpretation / Decision |
| :---: | :---: | :--- | :--- | :--- |
| **FR-16** | **Must** | After each submitted attempt the system shall recalculate the student's mastery score for every topic in the attempt: the difficulty-weighted proportion of correct answers among the student's most recent N responses in that topic (N configurable). | TC-16-1, TC-16-2 | Default weights: Easy=1.0, Medium=1.5, Hard=2.0; Window $N=5$. Calculates score $\in [0.0, 1.0]$. |
| **FR-17** | **Must** | The system shall classify each mastery score as Weak, Developing or Proficient using configurable thresholds, and shall report Not Assessed when fewer than a configurable minimum number of responses exist for the topic. | TC-17-1 to TC-17-4 | Defaults: Weak $<0.50$, Developing $0.50-0.79$, Proficient $\ge 0.80$, Min Responses $=3$. |
| **FR-20** | **Should** | The system shall allow an instructor to view and change, for each of their courses, N, the difficulty weights, the minimum number of responses and the level thresholds. A change applies to later calculations and does not alter stored responses. | TC-20-1, TC-20-2 | Configurable per course via `GET/PUT /courses/{id}/adaptive-settings`. |

---

### Module 4: Personalized Learning Paths (Hiba)

| ID | Priority | Requirement Statement | M1 Test Cases | Proposed M2 Interpretation / Decision |
| :---: | :---: | :--- | :--- | :--- |
| **FR-18** | **Must** | The system shall generate an ordered list of recommended topics for each student in each enrolled course: Weak topics before Developing topics, Proficient topics not recommended, and a topic whose prerequisites are not yet Proficient ranked after those prerequisites. | TC-18-1 to TC-18-4 | **Decision D4 & CR-01**: Weak $\rightarrow$ Developing; mastered never. Strategy chosen per course via Factory Method. |
| **FR-19** | **Must** | The system shall display, for each recommended topic, its mastery score, level and a short text stating the rule that caused the recommendation. | TC-19-1, TC-19-2 | Each `Recommendation` object carries a human-readable `rationale` string. |

---

### Module 5: Progress Analytics & Instructor Dashboard (Toqeer)

| ID | Priority | Requirement Statement | M1 Test Cases | Proposed M2 Interpretation / Decision |
| :---: | :---: | :--- | :--- | :--- |
| **FR-21** | **Must** | The system shall provide each student with a dashboard showing, for each enrolled course, the mastery score and level of every topic, the recommended topics and the most recent attempts. | TC-21-1, TC-21-2 | Consolidates M1 progress, M3 mastery, and M4 recommendations into single endpoint. |
| **FR-22** | **Must** | The system shall allow an instructor to view, for each of their courses, the enrolled students with their mastery level in each topic. | TC-22-1, TC-22-2 | Matrix view of student mastery across course topics. |
| **FR-23** | **Must** | The system shall allow an instructor to view, for each topic in a course, the number of students at each mastery level. | TC-23-1, TC-23-2 | Aggregated topic mastery distribution (Weak, Developing, Proficient, Not Assessed). |
| **FR-24** | **Should** | The system shall allow an instructor to view, for each question in a course, how often it was answered and the percentage of correct answers. | TC-24-1, TC-24-2 | Question analytics computed from `attempt_answers`. |

---

### Cross-Cutting

| ID | Priority | Requirement Statement | M1 Test Cases | Proposed M2 Interpretation / Decision |
| :---: | :---: | :--- | :--- | :--- |
| **FR-25** | **Must** | The system shall validate all user input on the server and return a clear error message when input is missing, malformed or violates a rule (for example a duplicate email or a question with no correct option). | TC-25-1 to TC-25-3 | Handled by Pydantic schemas and centralized exception handlers in `app/core/errors.py`. |

---

## 2. Non-Functional Requirements (NFR)

| ID | Priority | Category | Requirement Statement |
| :---: | :---: | :--- | :--- |
| **NFR-01** | **Must** | Performance | In the test environment, with up to 50 concurrent users, 95% of ordinary page and API requests (excluding quiz submission) shall complete within 2 seconds. |
| **NFR-02** | **Must** | Performance | Grading and mastery recalculation for a submitted attempt of up to 30 questions shall complete within 3 seconds. |
| **NFR-03** | **Must** | Security | Passwords shall be stored only as salted hashes from a recognised algorithm (for example bcrypt or Argon2) and shall not be logged or returned by any API response. |
| **NFR-04** | **Must** | Security | Sessions shall use signed tokens with an expiry time; requests with a missing, invalid or expired token shall be rejected. |
| **NFR-05** | **Must** | Security / Arch | Access control shall be enforced on the server for every protected endpoint; restrictions in the user interface alone are not sufficient. |
| **NFR-06** | **Must** | Privacy | A student's results and mastery data shall be visible only to that student and to instructors of the courses concerned; only necessary personal data shall be stored. |
| **NFR-07** | **Must** | Security | The system shall protect against SQL injection by parameterised queries or an ORM, and the repository shall contain no secrets such as credentials or signing keys. |
| **NFR-08** | **Must** | Reliability | Storing a submitted attempt, its responses and the resulting mastery updates shall be one transaction, so that a failure leaves no partial data. |
| **NFR-09** | **Must** | Data Integrity | The database schema shall enforce referential integrity and uniqueness (for example unique email addresses, one enrolment per student per course). |
| **NFR-10** | **Must** | Reliability | Mastery and recommendation calculations shall be deterministic: the same stored responses and parameters always give the same scores and the same recommendation order. |
| **NFR-11** | **Must** | Compliance | The rules and parameters of the adaptive engine shall be documented in the repository, and the engine shall not depend on any external AI service. |
| **NFR-12** | **Should** | Usability | A student with no prior instruction shall be able to log in, start a quiz and view results without help (checked by a walkthrough with peers). |
| **NFR-13** | **Must** | Usability | The user interface shall be usable at screen widths from 360 pixels and in current Chrome, Firefox and Edge. |
| **NFR-14** | **Must** | Reliability | Error messages shall be in plain language and shall not expose stack traces or internal details. |
| **NFR-15** | **Must** | Architecture | The backend shall be organised into modules with separate responsibilities; business rules shall be separate from request handling and database access. |
| **NFR-16** | **Must** | Code Quality | The backend code shall pass Ruff checks with no errors under the configuration stored in the repository. |
| **NFR-17** | **Must** | Testing | Tests shall be written with Pytest; line coverage of the backend business logic, measured with pytest-cov, shall reach at least 80% by the final submission. |
| **NFR-18** | **Must** | CI/CD | A GitHub Actions workflow shall run Ruff and the test suite on every pull request; changes shall not be merged into main when it fails. |
| **NFR-19** | **Must** | Documentation | The API shall be documented by the OpenAPI specification generated by FastAPI, and the repository shall contain setup instructions for running the system locally. |
| **NFR-20** | **Must** | Config | Environment-specific settings shall be supplied through environment variables or a configuration file excluded from version control. |
| **NFR-21** | **Should** | Maintainability | The database structure shall be created and changed through versioned migration scripts stored in the repository. |

