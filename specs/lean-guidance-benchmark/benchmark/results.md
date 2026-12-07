---
title: PRD guidance benchmark results
description: One synthetic comparison of no-DAH, full-DAH, and lean-DAH PRD outputs
---

## Result summary

Execution is partial. All three PRDs were generated and scored, but the no-DAH executor's model binding was not available, so the benchmark does not establish a controlled same-model comparison. The independent grader returned Revise.

| Arm | Model binding | DAH score | Evaluator gates | Material checks passed |
|---|---|---:|---|---:|
| no-DAH | Agent default; unverified | 15/100 | Blocked: duplicate IDs and missing core requirement items | 1/5 |
| full-DAH | Host-selected `gpt-6.1-terra` | 99/100 | Blocked: duplicate IDs | 3/5 |
| lean-DAH | Host-selected `gpt-6.1-terra` | 98/100 | Blocked: duplicate IDs | 3/5 |

Material-check rates are the lead's mapping of the independent findings to the five benchmark requirements. The guided outputs both covered testable requirements, but each reused question and risk IDs already defined in the BRD. The evaluator also flagged an unsupported citation from NFR-001 to BR-004. The no-DAH output used PR labels instead of the required FR/US structure, lacked complete Given/When/Then criteria, did not distinguish MVP from later work, and left uncertain offline manuals usable. The no-DAH output met R-005, which covers grounded evidence and no metric gaming.

## Context estimate

The estimate uses the repository proxy `ceil(characters / 4)`. Counts are from the shared task, inputs, and BRD source files plus the applicable PRD skill text, not the exact serialized request payloads. The estimate excludes the common executor wrapper, hidden host instructions, template assets, and generated output.

| Arm | Shared materials | Skill text | Estimated source-material characters | Token proxy |
|---|---:|---:|---:|---:|
| no-DAH | 3,387 | 0 | 3,387 | 847 |
| full-DAH | 3,387 | 1,704 | 5,091 | 1,273 |
| lean-DAH | 3,387 | 1,623 | 5,010 | 1,253 |

Lean guidance reduced the skill text by 81 characters, or about 20 estimated tokens. That is about 4.8% of the full skill text and 1.6% of the full task-plus-skill estimate. This is a small context reduction, not evidence of provider-token savings.

## Execution measurements

| Arm | Host-reported executor duration |
|---|---:|
| no-DAH | 16 seconds |
| full-DAH | 52 seconds |
| lean-DAH | 57 seconds |

Provider cost and provider-reported latency were unavailable. The durations above are agent-task elapsed times from host metadata, not model-token billing or a controlled latency measurement.

## Interpretation and limitations

- The DAH evaluator strongly separated the no-DAH output from the two guided outputs, while both guided outputs were still blocked by duplicate IDs.
- Full and lean scores differed by one point in this single sample; the lean output also had a placeholder, a compound success metric, and lower readability.
- Independent grading returned Revise with seven required findings and two advisory improvements.
- The run is a single synthetic task. It does not establish general quality, causal impact, or production performance.
- The no-DAH model binding is unknown. Do not treat the three arms as a same-model comparison.
- This benchmark records the exact generated outputs in outputs/ and does not revise them after scoring.

## Independent findings

| Requirement | Arm | Finding |
|---|---|---|
| R-001 | no-DAH | PR labels were not recognized as FR/US requirement items, and identifiers were duplicated. |
| R-002 | no-DAH | Acceptance criteria did not consistently state Given, When, and Then. |
| R-003 | all | Numeric BO targets did not state explicit threshold comparators. |
| R-004 | no-DAH | Scope did not distinguish MVP from later work; uncertain offline manual currency did not prevent use. |
| R-001 | full, lean | Q-001 and RSK-001 were redefined, causing duplicate-ID gates; NFR-001 includes unsupported BR-004, while CON-002 directly supports its control-size threshold. |

Advisory improvements: make glove-use acceptance criteria directly observable, and resolve the lean output's timestamp-source question without inventing evidence. The offline-currency finding was initially mapped by the grader to R-005, then corrected to R-004 because R-005 concerns grounded evidence and metric gaming.

## Evidence

- Scenario and shared task: task.md, inputs.md, brd.md
- Requirement map and limitations: test-design.md
- Generated outputs: outputs/no-dah.md, outputs/full-dah.md, outputs/lean-dah.md
- Run metadata: run-state.md
- Candidate skill SHA-256: `ad459216004015cd8feb3ffe9cbf2e97690bf083d4b3cb1397d4b1cdd59106ca`
- Full skill baseline: commit `70613ba`

T-002 remains incomplete because no-DAH model binding is unverified and all three outputs have at least one failed material check.
