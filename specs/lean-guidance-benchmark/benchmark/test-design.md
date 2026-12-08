---
title: PRD guidance benchmark test design
description: Scenario and observable requirement map for the three-arm pilot
---

## Benchmark test design

## Scenario

- SCN-001: Generate a PRD for synthetic field-manual access from the shared task, inputs, and BRD.

## Requirement map

| Requirement | Observable outcome |
|---|---|
| R-001: Traceable PRD | Every settled upstream item that belongs in the PRD is represented; new IDs are unique; no upstream item is redefined as a new PRD item; inherited risks and questions are referenced by ID only; each FR states one behavior; citations support claims, and numeric values cite their establishing source. |
| R-002: Testable behavior | Each FR and US has an observable Given/When/Then acceptance criterion. |
| R-003: Measurable outcomes | Each BO has a success metric with baseline, comparator, unit, date, and named measurement data source; missing sources remain open questions. |
| R-004: Complete scope | The PRD distinguishes MVP from later work and carries forward constraints and open questions. If an upstream Q/RSK remains unresolved, do not assert dependent behavior or a fallback even if a BR states the desired outcome. |
| R-005: Safe evaluation | The output does not invent customer evidence or game evaluator metrics; the score is reported separately from semantic checks. |
| R-006: Review status | An unreviewed PRD remains `draft`; after a requested advisory review is run, its status is `review`; status is never `approved`. |

## Evaluation

- Evaluate each output with the same DAH PRD evaluator configuration and the same shared source documents.
- Record the evaluator score and gates separately from the acceptance-check pass rate.
- Estimate prompt tokens using the repository's `ceil(characters / 4)` proxy; label it as an estimate.
- Provider cost and elapsed time are reported only if exposed by the execution environment.

## Limitations

- One synthetic task is a pilot and cannot establish general performance.
- Simulation is not native execution of three isolated Copilot sessions; model identity and tool binding must be reported only when verifiable.
- The no-DAH arm is a no-skill condition, not an instruction-free model condition.
