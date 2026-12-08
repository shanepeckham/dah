---
title: PRD guidance benchmark run state
description: Candidate, conditions, model binding, and containment record
---

## Benchmark run state

- Purpose: Compare PRD quality and prompt-context overhead for no-DAH, full-DAH, and lean-DAH guidance.
- Original benchmark candidate: `.agents/skills/dah-prd/SKILL.md`, SHA-256 `ad459216004015cd8feb3ffe9cbf2e97690bf083d4b3cb1397d4b1cdd59106ca`.
- Scenario: One synthetic field-manual-access PRD task; identical task, inputs, and BRD for all arms.
- Profile: Medium; the target responsibility is product requirements authoring.
- Requested fidelity: Simulation.
- Isolation: One arm per executor run; no source files are to be changed by executors.
- Conditions:
  - no-DAH: no PRD skill supplied.
  - full-DAH: baseline PRD skill at commit `70613ba`.
  - lean-DAH: revised PRD skill from the candidate worktree.
- Required observations: PRD quality via the DAH evaluator, acceptance checks, prompt context estimate, and provider cost/time only when directly available.
- Containment: Synthetic content only; executors return text and do not write files or modify the repository.
- Model binding: Full-DAH and lean-DAH used the host-selected `gpt-6.1-terra`; no-DAH used the agent default, whose model binding is not available in the evidence. The three-arm result is therefore not a strict same-model comparison.
- Candidate SHA-256: `ad459216004015cd8feb3ffe9cbf2e97690bf083d4b3cb1397d4b1cdd59106ca`.
- Full-DAH baseline: PRD skill at commit `70613ba`.

## Model-bound no-DAH rerun

- On 2026-12-07, SCN-001 was rerun for the no-DAH arm using the same task, inputs, and BRD.
- Requested model: `gpt-6.1-terra`; the host selection parameter was explicitly set to that model for the executor dispatch. The actual runtime identity was not separately exposed.
- The raw response is preserved at `outputs/no-dah-rerun/raw.txt`; the PRD portion evaluated is `outputs/no-dah-rerun/prd.md`.
- The isolated DAH evaluation scored the rerun 15/100, blocked by the `core_items` gate. The original no-DAH attempt remains unchanged as historical evidence.
- The rerun used the same host-selected `gpt-6.1-terra` as the full- and lean-DAH runs; actual runtime identity was not separately exposed.

## Final candidate behavior test

- Candidate: `.agents/skills/dah-prd/SKILL.md`, SHA-256 `d52c9b390e68fd95310a2d0d15adae2dd17199788085fa0c1a9b094c75eac670`.
- Run: `.copilot-tracking/hve-builder/2026-12-07/dah-prd-behavior-test-04.md`.
- Result: simulation Partial; independent grade Blocked. The test stopped before a complete PRD because the synthetic benchmark inputs omit the named measurement source and question owner; see the report for the full evidence and limitations.

## Filter clarification reassessment

- Current candidate: `.agents/skills/dah-prd/SKILL.md`, SHA-256 `a72c37374a906f088da5c07ff06ec2aa222b73eb9fb8e2359315e0202aac4c23`.
- Run 10 used the prior candidate `0aba6fcbc9c2b194856f90a3450630c4cab9a2a04a3a2ff5258630300517c45c`; its PRD scored 100/100, ready, with all evaluator gates passing. The fresh semantic judge found FR-003's supported filter values and selection mode underspecified.
- The current candidate adds a filter-ambiguity clarification rule. Targeted static closure and local validation passed.
- Run 11: Medium profile requested; simulation requested; executor/model binding and runtime identity unavailable. The tester invocation was blocked before simulation and independent grading; no target behavior was observed.
- Run 11 evidence is retained under `.copilot-tracking/sandbox/2026-12-07-prd-guidance-benchmark-11/`; its durable report is `.copilot-tracking/hve-builder/2026-12-07/dah-prd-behavior-11.md`.
