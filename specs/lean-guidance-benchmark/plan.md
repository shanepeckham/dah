---
spec: lean-guidance-benchmark
doc: plan
status: draft
---
# Plan: Lean guidance and task comparison

## Tasks

- [x] T-001 (FR-001, AC-001): Replace the procedural `dah-prd` skill with a concise outcome contract while preserving its PRD content requirements, evaluator loop, and approval boundary. Files: `.agents/skills/dah-prd/SKILL.md`. Verify: `python3 -m unittest tests.test_repo` and plugin drift check.
- [ ] T-002 (FR-002, FR-003, NFR-001, AC-002, AC-003): Create one synthetic PRD task, run no-DAH, full-DAH, and lean-DAH conditions with one model, and record scores and available overhead measures. Files: `specs/lean-guidance-benchmark/benchmark/`. Verify: DAH evaluation for all three PRDs and a complete three-row results record. Depends: T-001.

## Risk handling

- Apply BRD RSK-001: report this single-task result as a pilot.
- Apply research DEC-003: mark unavailable provider cost or time rather than infer it.

## Critique

- The benchmark must reuse identical task files and model identity in all arms; each result must point to its exact instructions and output.
- An automatic score is not a full semantic judgment; record acceptance pass criteria and the DAH evaluator score separately.
- The lean skill must remain the only source changed between its arm and the full arm.
