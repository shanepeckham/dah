---
spec: lean-guidance-benchmark
doc: brd
status: draft
owner: DAH maintainers
---
# BRD: Lean guidance and task comparison

## Summary

DAH maintainers want to determine whether a concise PRD skill can preserve document quality while reducing model-facing guidance.

## Problem

The PRD skill prescribes a multi-step drafting procedure in addition to the required document shape and evaluator gates (IN-002, IN-003).

## Stakeholders

- DAH maintainers: assess whether to extend concise skill guidance to other workflows (IN-002, IN-003).

## Objectives

- BO-001 (IN-003, IN-005): Increase completed condition records from 0 to 3 by 2026-12-07, measured by the benchmark result record.

## Scope

MVP: pilot the `dah-prd` skill and run one identical PRD task in three guidance conditions (IN-004, IN-003).
Later: apply the approach to other skills after reviewing the pilot evidence (IN-002).

## Requirements

- BR-001 (IN-002, BO-001): DAH maintainers shall have PRD guidance with a goal, required output, and done criteria.
- BR-002 (IN-003, BO-001): DAH maintainers shall compare one task across 3 conditions and report acceptance pass rate, evaluation band, context tokens, cost, and elapsed time.
- BR-003 (IN-001, BO-001): DAH maintainers shall run the requested test across 3 conditions and record the outputs.

## Constraints and Assumptions

- CON-001 (IN-003): All three conditions must use the same task input.

## Risks

- RSK-001 (IN-003): One task may not generalize to all skills; mitigation: treat this as a pilot and do not generalize without further runs.

## Open Questions

None.
