---
spec: lean-guidance-benchmark
doc: inputs
status: draft
---
# Inputs: Lean guidance and task comparison

## Sources

- SRC-001: User request, 2026-12-07; `sources/request.md`.
- SRC-002: Tracked repository search at HEAD `70613ba`, 2026-12-07; `sources/repo-baseline.md`.
- SRC-003: PRD guidance behavior results, 2026-12-07; `benchmark/results.md` and the full- and lean-DAH outputs.
- SRC-004: Lean PRD behavior test report, 2026-12-07; `.copilot-tracking/hve-builder/2026-12-07/dah-prd-behavior-test-02.md` and `benchmark/outputs/lean-dah-rerun-02.md`.
- SRC-005: Corrected lean PRD behavior test report, 2026-12-07; `.copilot-tracking/hve-builder/2026-12-07/dah-prd-behavior-test-03.md` and `benchmark/outputs/lean-dah-rerun-03.md`.
- SRC-006: Independent static review of the revised PRD skill, 2026-12-07; `.copilot-tracking/hve-builder/2026-12-07/dah-prd-static-review-01.md`.
- SRC-007: User clarification for the behavior-test fixture, 2026-12-07; chat response for behavior-test-05.
- SRC-008: PRD skill behavior-test-05 simulation and independent grade, 2026-12-07; `.copilot-tracking/hve-builder/2026-12-07/dah-prd-behavior-test-05.md` and `.copilot-tracking/sandbox/2026-12-07-prd-guidance-benchmark-05/`.

## Inputs

- IN-001 [validated] (SRC-001): The user requested implementation of recommendations 1 and 3 from the preceding DAH/FreeHand comparison and asked that the test be run.
- IN-002 [validated] (SRC-001): The selected recommendation 1 separates model-facing instructions from human-facing deliverables and reduces primary skill guidance to its goal, required output, and done criteria.
- IN-003 [validated] (SRC-001): The selected recommendation 3 compares the same task in 3 conditions (no DAH, lean DAH, and full DAH) and records acceptance-criteria pass rate, DAH evaluation band, context tokens, cost, and elapsed time.
- IN-004 [validated] (SRC-001): The user selected `dah-prd` as the first pilot skill.
- IN-005 [validated] (SRC-002): The tracked repository at HEAD `70613ba` contains 0 completed condition records for a no-DAH, lean-DAH, and full-DAH guidance comparison.
- IN-006 [validated] (SRC-003): The full- and lean-DAH outputs redefine identifiers already present in the benchmark BRD, and the DAH evaluator flags duplicate IDs.
- IN-007 [validated] (SRC-003): The independent behavior grade found that numeric success targets in the guided outputs lack explicit threshold comparators.
- IN-008 [validated] (SRC-004): The lean PRD rerun specifies behavior for unknown offline-manual currency while leaving that behavior as an open question.
- IN-009 [validated] (SRC-004): The lean PRD rerun cites a glove-use business requirement as well as the control-size constraint for the 15 mm threshold.
- IN-010 [validated] (SRC-005): The corrected PRD assigns its risk and open-question definitions identifiers already assigned to source BRD items.
- IN-011 [validated] (SRC-005): The corrected PRD prohibits use when manual currency cannot be established, but the source BRD leaves that offline-currency fallback unanswered.
- IN-012 [validated] (SRC-005): The first success metric names job-start and manual-open endpoints but no data source, while the second metric names service-visit records.
- IN-013 [assumed] (SRC-006): The independent review found that the skill does not require representing every settled upstream item that belongs in the PRD.
- IN-014 [assumed] (SRC-006): The independent review found that the skill does not require each functional requirement to express one behavior.
- IN-015 [assumed] (SRC-006): The independent review found that the skill does not specify that review status follows a requested advisory review while an unreviewed PRD remains draft.
- IN-016 [assumed] (SRC-007): For the follow-up behavior-test fixture, the user specified "synthetic job-event log" as the measurement data source for job-start-to-manual-open.
- IN-017 [assumed] (SRC-008): The simulated PRD redefined existing assumptions, questions, and risks from its benchmark BRD, causing the DAH evaluator's duplicate-ID gate to fail.
- IN-018 [assumed] (SRC-008): The simulated PRD asserted offline access to a current approved manual while the benchmark BRD leaves revision currency unresolved.
