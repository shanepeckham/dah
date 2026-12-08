---
spec: lean-guidance-benchmark
doc: plan
status: draft
---
# Plan: Lean guidance and task comparison

## Tasks

- [x] T-001 (FR-001, AC-001): Replace the procedural `dah-prd` skill with a concise outcome contract while preserving its PRD content requirements, evaluator loop, and approval boundary. Files: `.agents/skills/dah-prd/SKILL.md`. Verify: `python3 -m unittest tests.test_repo` and plugin drift check.
- [x] T-002 (FR-002, FR-003, NFR-001, AC-002, AC-003): Run no-DAH, full-DAH, and lean-DAH conditions and record scores and available overhead measures; bind the no-DAH rerun to the same host-selected model as the other arms. Files: `specs/lean-guidance-benchmark/benchmark/`. Verify: all three PRDs evaluated, results and available overhead recorded, and unavailable provider cost/runtime identity disclosed. Depends: T-001.
- [x] T-003 (FR-004, FR-005, FR-006, FR-007, FR-008, AC-004, AC-005, AC-006, AC-007, AC-008): Address behavior findings about upstream IDs, unresolved decisions, numeric-threshold citations, and metric data sources; synchronize the plugin projection. Files: `.agents/skills/dah-prd/SKILL.md`, `plugins/disciplined-ai-harness/skills/dah-prd/SKILL.md`, `tests/test_repo.py`, `specs/lean-guidance-benchmark/benchmark/`. Verify: focused contract test passed; PRD evaluation ready with gates ok.
- [ ] T-004 (FR-004, FR-006, FR-009, FR-010, FR-011, FR-012, AC-004, AC-006, AC-009, AC-010, AC-011, AC-012): Close static findings HVE-PRD-01 and HVE-PRD-02 and behavior findings F-01/F-02 by preventing upstream-item redefinitions and dependent requirements under unresolved questions; clarify that unspecified filter values and single/multiple selection semantics require a named decision; retain one-behavior FRs and conditional review status; synchronize and retest the candidate. Files: `.agents/skills/dah-prd/SKILL.md`, `plugins/disciplined-ai-harness/skills/dah-prd/SKILL.md`, `tests/test_repo.py`, `specs/lean-guidance-benchmark/benchmark/`. Verify: targeted static closure, focused/full tests, strict DAH check, plugin projection check, isolated PRD evaluation, and independent behavior grade. Depends: T-003.

## Risk handling

- Apply BRD RSK-001: report this single-task result as a pilot.
- Apply research DEC-003: mark unavailable provider cost or time rather than infer it.

## Critique

- The benchmark must reuse identical task files and model identity in all arms; each result must point to its exact instructions and output.
- An automatic score is not a full semantic judgment; record acceptance pass criteria and the DAH evaluator score separately.
- The lean skill must remain the only source changed between its arm and the full arm.
