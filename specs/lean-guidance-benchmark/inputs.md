---
spec: lean-guidance-benchmark
doc: inputs
status: draft
---
# Inputs: Lean guidance and task comparison

## Sources

- SRC-001: User request, 2026-12-07; `sources/request.md`.
- SRC-002: Tracked repository search at HEAD `70613ba`, 2026-12-07; `sources/repo-baseline.md`.

## Inputs

- IN-001 [validated] (SRC-001): The user requested implementation of recommendations 1 and 3 from the preceding DAH/FreeHand comparison and asked that the test be run.
- IN-002 [validated] (SRC-001): The selected recommendation 1 separates model-facing instructions from human-facing deliverables and reduces primary skill guidance to its goal, required output, and done criteria.
- IN-003 [validated] (SRC-001): The selected recommendation 3 compares the same task in 3 conditions (no DAH, lean DAH, and full DAH) and records acceptance-criteria pass rate, DAH evaluation band, context tokens, cost, and elapsed time.
- IN-004 [validated] (SRC-001): The user selected `dah-prd` as the first pilot skill.
- IN-005 [validated] (SRC-002): The tracked repository at HEAD `70613ba` contains 0 completed condition records for a no-DAH, lean-DAH, and full-DAH guidance comparison.
