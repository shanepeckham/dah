# Review

Goal: an independent verdict on whether the change meets its acceptance criteria. Budget: `review.md` within 600 words.

1. Use a fresh context (Claude: `reviewer` subagent) with the PRD, plan, `log.md`, and the diff (`git diff <base>...HEAD`).
2. Verify each AC with evidence: a test name, command output, or a manual step. Confirm tests fail without the change.
3. Check correctness, error handling, security basics (input handling, secrets, permissions), and simplicity. Judge changed lines only; list older issues separately.
4. Run `python3 -m dah check --strict` and `python3 -m dah trace <slug>`.
5. Write findings as `- RV-001 (T-002, AC-003) [must|should|nit]: finding. Fix: ...`. Only `must` blocks.
6. Verdict: Complete (all AC pass, no `must`), Iterate (rank follow-ups by impact), or Blocked (needs a decision or access).

Do not edit code during review; fixes go through a new task or loop.
