# AGENTS.md — Rules for AI-Assisted Engineering

> **Scope**: Applies to all autonomous agents, code generators, and AI assistants (including Antigravity, Claude, ChatGPT, GitHub Copilot) working in the AdaptLearn repository.  
> **Core Principle**: Absolute veracity, pedagogical clarity, and strict adherence to software quality assurance standards.

---

## 1. Operating Rules & Boundaries

1. **Inspect Before Editing**:
   - Always run inspection commands (`git status`, read target files) before making changes.
   - Never assume a file's existence, content, or branch state.
2. **Respect Architecture & Layer Boundaries**:
   - Web / API Routers (`app/api/`) may call **Services only**.
   - Services (`app/services/`) may call **Repositories and the Engine only**.
   - Repositories (`app/repositories/`) are the **only** code that imports database models and executes SQL/sessions.
   - **Engine Isolation (NFR-05)**: The adaptive learning engine (`app/engine/`) must **never** import FastAPI, SQLAlchemy, or Pydantic. It must remain pure Python dataclasses and functions.
3. **One Task at a Time**:
   - Focus exclusively on the single authorized task.
   - Restrict edits strictly to the files explicitly authorized by the user prompt.
   - Never prematurely start future tasks or refactor unrelated code.
4. **Test-Driven Development (TDD First)**:
   - For algorithmic and domain logic, write the failing test first (**RED**).
   - Write the minimum code needed to pass the test (**GREEN**).
   - Clean up code without altering behavior (**REFACTOR**).
5. **Zero Fabrication Policy**:
   - **Never invent** requirement IDs, rubric marks, test results, performance numbers, inspection notes, or coverage percentages.
   - If an edge case or requirement is unspecified, document it explicitly as an **Unresolved Decision** rather than guessing.
6. **No Autonomous Commits or Pushes**:
   - Never run `git commit` or `git push` unless the user prompt explicitly requests a commit or push in that specific task.
   - Leave changes staged or unstaged as directed; report the Git status cleanly.
7. **Educational & Beginner-Friendly Communication**:
   - Explain what is being built in simple, accessible language.
   - Explain *why* AdaptLearn needs it before introducing code.
   - Provide line-by-line explanations for complex logic and highlight common pitfalls.
   - Never provide code that the student cannot defend or explain during their university evaluation.
8. **Preserve Team Consensus & Baseline**:
   - Do not override or conflict with confirmed decisions from M1, Hiba, or Mustajaab.
   - Follow the hierarchy of truth: Official Guidelines $\rightarrow$ Confirmed M1 specs $\rightarrow$ Team decisions $\rightarrow$ Existing codebase $\rightarrow$ AI recommendations (clearly labeled).

