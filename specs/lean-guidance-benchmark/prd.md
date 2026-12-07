---
spec: lean-guidance-benchmark
doc: prd
status: draft
owner: DAH maintainers
---
# PRD: Lean guidance and task comparison

## Summary

Replace the procedural `dah-prd` skill with a concise outcome contract and record a controlled three-condition PRD comparison.

## Problem and Users

DAH maintainers need to know whether less prescriptive model guidance can preserve PRD quality while reducing context overhead (BR-001, BR-002).

## Goals and Success Metrics

- SM-001 (BO-001): Complete 3 benchmark condition records by 2026-12-07, measured by the benchmark result record.

## Scope

MVP: `dah-prd` and one shared PRD task evaluated with no DAH guidance, the current full skill, and the concise skill (BR-001, BR-002, IN-004).
Later: other skills, multiple tasks, and claims about model populations.

## Requirements

- FR-001 (BR-001, IN-002): The PRD skill shall present its contract as a goal, required output, and done criteria.
- FR-002 (BR-002, BR-003): The benchmark shall run one task in 3 conditions: no-DAH, lean-DAH, and full-DAH.
- FR-003 (BR-002, IN-003): The benchmark shall report quality, context tokens, provider cost, and elapsed time per condition.

## Non-Functional Requirements

- NFR-001 (BR-003): 3 records shall be present, verified by counting the benchmark condition results.

## Acceptance Criteria

- AC-001 (FR-001): Given the PRD skill, when a task runs, then its main sections are `Goal`, `Required output`, and `Done and stop`.
- AC-002 (FR-002, FR-003): Given one shared task, when all three conditions run, then each has quality and overhead results.
- AC-003 (NFR-001): Given the benchmark results, when the condition records are counted, then exactly 3 records are present.

## Risks and Dependencies

See BRD risk RSK-001.

## Open Questions

None.
