---
title: PRD guidance benchmark run state
description: Candidate, conditions, model binding, and containment record
---

## Benchmark run state

- Purpose: Compare PRD quality and prompt-context overhead for no-DAH, full-DAH, and lean-DAH guidance.
- Candidate: Revised `.agents/skills/dah-prd/SKILL.md`; source hash recorded in the results.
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
