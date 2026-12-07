---
spec: lean-guidance-benchmark
doc: research
status: draft
---
# Research: Lean guidance and task comparison

## Findings

- F-001 [✅] (FR-001): The `dah-prd` skill contains a goal, a five-step drafting flow, completion conditions, and style rules. Evidence: `.agents/skills/dah-prd/SKILL.md#PRD builder`. Implication: combine essential behavior into the three requested contract sections without dropping PRD requirements.
- F-002 [✅] (FR-001): The PRD evaluator scores structure, traceability, clarity, testability, measurability, and concision, and requires FR/US, AC, NFR, and SM items. Evidence: `dah.json#weights.prd`, `dah.json#required_families.prd`. Implication: preserve evaluator use and PRD content requirements.
- F-003 [✅] (FR-003): DAH estimates tokens from characters divided by four; this is a consistent context-size proxy, not provider usage. Evidence: `dah/budget.py#tokens`. Implication: label context figures as estimates and use provider telemetry for cost and elapsed time.
- F-004 [✅] (FR-002): The existing field-manual PRD scores 100/100 and can serve as the source for a sanitized benchmark task. Evidence: `specs/example-field-manuals/prd.md`, `specs/example-field-manuals/inputs.md`. Implication: remove personal names and reuse only its generic scenario facts for all arms.

## Decisions

- DEC-001 (IN-004): Pilot only `dah-prd`, selected by the user on 2026-12-07.
- DEC-002: Hold model identity constant across arms so guidance is the intended variable, decided by the DAH maintainer on 2026-12-07.
- DEC-003: Report cost and elapsed time only from provider records; otherwise mark them unavailable, decided by the DAH maintainer on 2026-12-07.

## Options

| Option | Pros | Cons | Decision |
|---|---|---|---|
| Trim every skill now | Broad reach | No single workflow provides a controlled first validation | Defer; user selected `dah-prd` pilot |
| Trim only `dah-prd` and compare three arms | Objective PRD scorecard; smallest scope | One-task results do not generalize | Select for this pilot |

## Contrarian check

One task can show whether the scorecard detects a regression, but cannot establish statistical or cross-skill performance. The result will be reported as a pilot; cost and elapsed time will not be inferred if unavailable.
