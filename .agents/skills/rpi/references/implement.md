# Implement

Goal: working, tested changes, one task at a time, each traceable to a commit.

For each unchecked task, in order:
1. Read the task, its FR and AC, and the files it names.
2. Write a failing test that proves the AC, then the smallest change that passes it.
3. Run the task's Verify command and the project tests; run `python3 -m dah check` when specs changed.
4. Commit with the ship skill: a Conventional Commit subject and `Refs: <slug>/T-001, <slug>/FR-001`.
5. Tick the task (`- [x]`) and add a log entry of at most 3 lines to `log.md`: change, checks, deviation.
6. If reality differs from the plan, make the smallest fix and record `DEC-###` in the plan and log. Stop and ask when the fix changes a requirement, scope, or architecture.

Rules: never skip or delete failing tests; no unrelated refactors; no secrets; keep diffs reviewable. In auto mode continue to the next task; after two failed attempts at a check, record a blocker and stop.
