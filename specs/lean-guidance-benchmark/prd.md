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
- FR-004 (BR-001, IN-017): The PRD skill shall require unique spec-wide item IDs and references to existing upstream definitions rather than re-emitting them as PRD items.
- FR-005 (BR-001, IN-007): The PRD skill shall require success metrics with baselines, explicit comparators and units, dates, and measurement sources.
- FR-006 (BR-004, IN-008, IN-018): The PRD skill shall not re-emit upstream questions or risks as PRD items or assert dependent behavior while an upstream question remains unresolved.
- FR-007 (BR-005, IN-009): The PRD skill shall cite numeric thresholds only to the source that establishes each value and omit related but non-supporting items.
- FR-008 (BR-006, IN-012): The PRD skill shall require success metrics to name their measurement data source or record the missing source as an open question.
- FR-009 (BR-007, IN-013): The PRD skill shall represent every settled upstream item that belongs in the PRD.
- FR-010 (BR-008, IN-014): The PRD skill shall express each functional requirement as one behavior.
- FR-011 (BR-009, IN-015): When a requested advisory review is run, the PRD skill shall set the PRD status to `review`.
- FR-012 (BR-009, IN-015): When an advisory review is not run, the PRD skill shall retain the PRD status as `draft`.

## Non-Functional Requirements

- NFR-001 (BR-003): 3 records shall be present, verified by counting the benchmark condition results.

## Acceptance Criteria

- AC-001 (FR-001): Given the PRD skill, when a task runs, then its main sections are `Goal`, `Required output`, and `Done and stop`.
- AC-002 (FR-002, FR-003): Given one shared task, when all three conditions run, then each has quality and overhead results.
- AC-003 (NFR-001): Given the benchmark results, when the condition records are counted, then exactly 3 records are present.
- AC-004 (FR-004): Given the lean PRD skill and shared benchmark sources, when the task runs, then newly authored items use unique IDs, cite only supporting upstream items, and do not redefine upstream items.
- AC-005 (FR-005): Given a business objective, when its success metric is drafted, then the metric states a baseline, explicit comparator and unit, date, and measurement source.
- AC-006 (FR-006): Given an unresolved upstream question or risk, when the PRD carries it forward, then it is referenced without redefinition and no fallback is stated without a cited decision naming the decision-maker.
- AC-007 (FR-007): Given an upstream numeric threshold, when an NFR or acceptance criterion repeats it, then only its establishing source is cited for the value and the criterion also cites its FR or US.
- AC-008 (FR-008): Given a success metric whose data source is unspecified, when the PRD is drafted, then the source is left as an open question rather than invented.
- AC-009 (FR-009): Given settled upstream items, when the PRD is drafted, then every item that belongs in the PRD is represented.
- AC-010 (FR-010): Given a PRD with functional requirements, when each FR is reviewed, then it describes one behavior.
- AC-011 (FR-011): Given a drafted PRD, when a requested advisory review is run, then its status is `review`.
- AC-012 (FR-012): Given a drafted PRD, when no advisory review is run, then its status remains `draft`.

## Risks and Dependencies

See BRD risk RSK-001.

## Open Questions

None.
