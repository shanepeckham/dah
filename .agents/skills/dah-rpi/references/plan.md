# Plan

Goal: the smallest credible plan that proves every requirement.

1. Read the PRD, research decisions, and the code conventions it found.
2. Write tasks that each produce one observable outcome in one reviewable commit: `- [ ] T-001 (FR-001, AC-002): <observable outcome>. Files: <paths>. Verify: <command>. Depends: T-...`.
3. Cover every FR, US, and NFR with a task (directly or through its AC), or list it under Deferred with a reason. Check with `python3 -m dah trace <slug>`.
4. Order by dependency, then riskiest first. Each task carries the tests that prove it.
5. Record risks (`RSK-###`) with mitigations and decisions (`DEC-###`).
6. No code in the plan: state outcomes, interfaces, and checks; implementation chooses the details.
7. Critique once before implementing, ideally in a fresh context. Report only gaps that would change the plan (missing requirements, unverifiable tasks, hidden dependencies, simpler alternatives); ignore wording. Apply the fixes and note them under Critique. Do not repeat the critique.

Exit: `trace` shows no planning gaps and the critique is recorded. Auto mode continues; manual and plan-only modes stop here.
