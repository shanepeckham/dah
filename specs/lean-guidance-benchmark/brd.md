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

- BR-001 (IN-002, IN-006, IN-007, IN-010, IN-017, BO-001): DAH maintainers shall have concise PRD guidance with a goal, required output, and done criteria that uses unique item IDs, supporting citations, and measurable success metrics without redefining upstream risks or questions or re-emitting upstream assumptions.
- BR-002 (IN-003, BO-001): DAH maintainers shall compare one task across 3 conditions and report acceptance pass rate, evaluation band, context tokens, cost, and elapsed time.
- BR-003 (IN-001, BO-001): DAH maintainers shall run the requested test across 3 conditions and record the outputs.
- BR-004 (IN-008, IN-011, IN-018, BO-001): DAH maintainers shall keep unresolved upstream questions open and not assert fallback behavior unless an authorized decision establishes it.
- BR-005 (IN-009, BO-001): DAH maintainers shall require PRD guidance to cite only the source that establishes each numeric threshold.
- BR-006 (IN-012, BO-001): DAH maintainers shall require PRD metrics to name a measurement data source or record the missing source as an open question.
- BR-007 (IN-013, BO-001): DAH maintainers shall require PRD guidance to represent every settled upstream item that belongs in the PRD.
- BR-008 (IN-014, BO-001): DAH maintainers shall require each functional requirement to express one behavior.
- BR-009 (IN-015, BO-001): DAH maintainers shall require PRD guidance to set status to `review` only after a requested advisory review is run, and otherwise retain `draft`.

## Constraints and Assumptions

- CON-001 (IN-003): All three conditions must use the same task input.
- CON-002 (IN-016): The follow-up behavior-test fixture uses a synthetic job-event log as the source for job-start-to-manual-open.

## Risks

- RSK-001 (IN-003): One task may not generalize to all skills; mitigation: treat this as a pilot and do not generalize without further runs.

## Open Questions

None.
