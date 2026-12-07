# Log: Lean guidance and task comparison

<!-- One entry per task, newest last:
## YYYY-MM-DD T-001
- Change: ... Checks: `<test>` failed first, then passed; `<command>` passed. Deviation: none or DEC-...
-->

## 2026-12-07 T-001

- Change: Replaced the procedural PRD skill with Goal, Required output, and Done and stop sections; restored exact FR, US, NFR, and AC formats and the no-score-gaming safeguard after static review.
- Test-first: The baseline skill from commit `70613ba` was loaded into a temporary fixture and `RepoTests.test_prd_skill_uses_three_part_contract` was run with `unittest.TextTestRunner`; it failed as expected with headings `['Flow', 'Done and stop', 'Style']` instead of `['Goal', 'Required output', 'Done and stop']`. The candidate command `python3 -m unittest tests.test_repo.RepoTests.test_prd_skill_uses_three_part_contract` passed.
- Checks: `python3 -m unittest discover tests` passed (102 tests, 3 skipped); `python3 plugins/disciplined-ai-harness/dah/plugin_entry.py check --strict` passed; `python3 -m dah.plugin` passed with source and generated plugin matching.
- Evaluator: PRD score 100/100, ready, gates ok. Plugin drift check passed.
- Deviation: Benchmark T-002 remains in progress; provider cost and elapsed time will be reported only if directly available.

## 2026-12-07 T-002

- Change: Ran SCN-001 once in no-DAH, full-DAH, and lean-DAH conditions; saved the exact simulated PRD outputs and evaluator results under `benchmark/`.
- Results: DAH evaluator scores were 15/100, 99/100, and 98/100 respectively; all arms were blocked by evaluator gates. Independent grading returned Revise with seven required findings and two advisory improvements.
- Context estimate: Baseline skill 1,704 characters; lean skill 1,623 characters; 81-character or approximately 20-token reduction using the repository proxy. The estimate excludes the executor wrapper and is not provider telemetry.
- Model and duration: Full and lean used host-selected `gpt-6.1-terra`; no-DAH used the agent default, with binding unavailable. Host-reported elapsed durations were 16, 52, and 57 seconds; provider cost and provider latency were unavailable.
- Deviation: T-002 remains incomplete because a same-model comparison was not verified. See `benchmark/results.md` and `.copilot-tracking/hve-builder/2026-12-07/dah-prd-behavior-test-01.md`.
