---
name: dah-req-review
description: Run an advisory, hash-bound LLM judge on inputs.md, brd.md, or prd.md to find meaning-level issues the deterministic evaluator cannot see. Use before asking humans to review a BRD or PRD.
license: MIT
---
# Requirements semantic review

The deterministic scorecard checks structure, traceability, and wording. Goal: an advisory check of meaning (grounded, necessary, unambiguous, feasible, consistent, complete, concise) before human review.

1. Build the pack: `python3 -m dah judge-pack specs/<slug>/<doc>.md` (or the MCP tool `dah_judge_pack`).
2. Judge in a fresh context (a subagent when available) using only the pack and its rules.
3. The judge writes the JSON exactly as the pack shows to `specs/<slug>/.eval/<kind>.judge.json`, including `doc_sha`, and edits nothing else.
4. `python3 -m dah eval <file>` then shows `judge x/5 fresh`; any later edit makes it stale.
5. Report each issue that would change the document, highest impact first, with IDs and a proposed fix.

## Done and stop
- Done: a fresh judge result and the reported issues. The judge is advisory; it never replaces gates or human approval.
- Stop if `judge-pack` fails and report its error.

## Plugin runtime

Use the Disciplined AI Harness plugin rules when this skill refers to `AGENTS.md`. Run `python3 -m dah` commands through the `dah_run` MCP tool with the same arguments and the absolute project workspace. See the plugin README for direct CLI use.
