# Review

Goal: an independent verdict on whether the change meets its acceptance criteria.

1. Use a fresh context (Claude: `dah-reviewer` subagent) with the PRD, plan, `log.md`, and the diff (`git diff <base>...HEAD` from the commit before the first reviewed task).
2. Verify each AC with evidence: a test name, command output, or a manual step; `log.md` shows each new test failed first.
3. Check correctness, error handling, security basics (input handling, secrets, permissions), and simplicity. Judge changed lines only; list older issues as follow-ups. Ignore style unless it breaks a stated requirement or convention.
4. Run `python3 -m dah check --strict` and `python3 -m dah trace <slug>`.
5. Findings: `- RV-001 (T-002, AC-003) [must|should|nit]: finding. Fix: ...`. `must` (blocks): an AC, requirement, or security basic fails, including an unhandled error on its input path; `should`: other defects; `nit`: optional. The parent records them in `review.md`.
6. Verdict: Complete (all planned AC pass, no `must`), Iterate (rank follow-ups by impact), or Blocked (needs a decision or access).

Do not edit code during review.
