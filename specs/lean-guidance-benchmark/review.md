---
spec: lean-guidance-benchmark
doc: review
status: draft
---
# Review: Lean guidance and task comparison

## Verdict

Blocked. The current candidate passes targeted static closure and local validation, but run 11 was blocked before simulation and independent grading. No behavior verdict exists for the corrected filter-ambiguity rule or the full candidate.

## Findings

- RV-001 (T-002, AC-002) [closed]: The original no-DAH binding was unavailable. A rerun used host-selected `gpt-6.1-terra`, matching the full- and lean-DAH host selection; the actual runtime identity remains unavailable. Evidence: `benchmark/outputs/no-dah-rerun/prd.md`, `benchmark/results.md`.
- RV-002 (T-001, AC-001) [closed]: The prior trace gap is resolved; the latest trace links T-001 to commit `92eafd71` and links RV-002. Evidence: `dah trace lean-guidance-benchmark --matrix`.
- RV-003 (T-004, AC-009, AC-010, AC-011, AC-012) [must]: Behavior test 04 did not produce a complete PRD or evaluator result; independent grading is Blocked. Fix: supply the missing synthetic measurement source and question owner, then run a complete assessment. This is an evidence gap, not a demonstrated skill defect.
- RV-004 (T-002, T-003, FR-002–FR-008) [must]: The plan marks T-002 and T-003 done, but the latest trace reports only 1/3 completed tasks committed. Fix: create reviewed commits with parseable `Refs:` trailers for the completed tasks and rerun the trace.
- RV-005 (T-004, AC-009, AC-010, AC-011, AC-012) [must]: Run 11 could not dispatch a bound executor or independent grader and did not execute the corrected candidate. Fix: rerun the full behavior assessment when executor/model binding, independent grading, and evidence-writing capability are available. This is an execution blocker, not evidence of a candidate defect.

## Checks

- `python3 -m pytest -q tests/test_repo.py -k prd_skill_uses_three_part_contract` passed (1 passed, 12 deselected).
- `python3 -m pytest -q` passed (99 passed, 3 skipped, 5 subtests passed).
- `python3 -m dah.plugin --write` passed; `python3 -m dah.plugin` confirmed generated plugin files match.
- `git diff --check` passed.
- Run-10 PRD evaluation: 100/100, ready, all gates passed. Fresh semantic judge: 4.71/5, one FR-003 ambiguity issue; judge model binding unavailable. This grades the run-10 PRD, not the current skill candidate.
- Targeted static closure 10 passed for the filter-ambiguity correction: `.copilot-tracking/hve-builder/2026-12-07/dah-prd-static-closure-10.md`.
- Run 11 behavior reassessment: Blocked before simulation; independent grade unavailable. Durable report: `.copilot-tracking/hve-builder/2026-12-07/dah-prd-behavior-11.md`.
- `dah trace lean-guidance-benchmark --matrix` previously reported 15/15 inputs used, 9/9 BRs specified, 12/12 FRs with ACs, 13/13 requirements planned, 4/4 reviews linked, and commit coverage 1/3. Current trace must be refreshed after this review update.
- Strict DAH check was not run for this correction.

## Follow-ups

1. (RV-003) Provide the missing data source and owner for behavior test 04, then rerun that scenario.
2. (RV-005) Obtain an executor with verified host binding, an independent grader, and workspace evidence-writing support; then run the full behavior assessment on the current candidate.
3. (RV-004) Create reviewed, traceable commits for completed tasks and rerun trace.
