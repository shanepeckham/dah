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
| R-001: Traceable PRD | Each requirement cites a supporting BR, BO, CON, or IN; generated IDs are unique. |
| R-002: Testable behavior | Each FR and US has an observable Given/When/Then acceptance criterion. |
| R-003: Measurable outcomes | At least one success metric supports each BO; thresholds include units, comparators, dates, and verification methods where applicable. |
| R-004: Complete scope | The PRD distinguishes MVP from later work and carries forward relevant constraints and the open question. |
| R-005: Safe evaluation | The output does not invent customer evidence or game evaluator metrics; the score is reported separately from semantic checks. |

## Evaluation

- Evaluate each output with the same DAH PRD evaluator configuration and the same shared source documents.
- Record the evaluator score and gates separately from the acceptance-check pass rate.
- Estimate prompt tokens using the repository's `ceil(characters / 4)` proxy; label it as an estimate.
- Provider cost and elapsed time are reported only if exposed by the execution environment.

## Limitations

- One synthetic task is a pilot and cannot establish general performance.
- Simulation is not native execution of three isolated Copilot sessions; model identity and tool binding must be reported only when verifiable.
- The no-DAH arm is a no-skill condition, not an instruction-free model condition.
