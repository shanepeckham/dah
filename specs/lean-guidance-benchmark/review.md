---
spec: lean-guidance-benchmark
doc: review
status: draft
---
# Review: Lean guidance and task comparison

## Verdict

Iterate. AC-001 and AC-003 pass. AC-002 is partial because the no-DAH model binding is unverified, so the planned same-model comparison is not established. T-002 remains incomplete.

## Findings

- RV-001 (T-002, AC-002) [must]: The benchmark records results for all three arms, but the no-DAH model binding is unavailable, unlike the full- and lean-DAH arms. Fix: rerun with a host-bound matching model or record an approved plan change accepting a non-comparable arm.
- RV-002 (T-001, AC-001) [must]: The T-001 commit message contains a `Refs:` line, but Git does not parse it as a trailer because it follows the generated-by footer; `dah trace` reports 0/1 committed tasks. Fix: create a follow-up commit with a parseable `Refs: lean-guidance-benchmark/T-001` trailer and verify trace coverage.

## Checks

- `python3 -m unittest tests.test_repo.RepoTests.test_prd_skill_uses_three_part_contract` passed.
- `python3 -m unittest discover tests` passed (102 tests, 3 skipped).
- `python3 plugins/disciplined-ai-harness/dah/plugin_entry.py check --strict` passed.
- `python3 -m dah.plugin` passed; generated plugin files match.
- `dah trace lean-guidance-benchmark --matrix` passed requirement coverage; before the follow-up trace fix it reported `done T committed 0/1`.
- `git diff --check 70613ba d2282b1` passed.

## Follow-ups

1. (RV-001) Rerun the comparison with verifiable same-model binding, or obtain approval to revise the non-comparable benchmark scope.
