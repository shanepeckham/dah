# Implement

Goal: working, tested changes, one task at a time, each traceable to a commit.

For each unchecked task, in order:
1. Read the task, its FR and AC, and the files it names.
2. Write a failing test that proves the AC, then the smallest change that passes it.
3. Run the task's Verify command.
4. Tick the task (`- [x]`) and add one `log.md` entry: change, checks, deviation.
5. Commit the code, tick, and log entry together with the `dah-ship` skill.
6. If reality differs from the plan, make the smallest fix and record `DEC-###` in the plan and log. Stop and ask when the fix changes a requirement, scope, or architecture.

Rules: never skip or delete failing tests; no unrelated refactors. In auto mode continue to the next task. If a retry leaves a check failing the same way, record a blocker and stop.
