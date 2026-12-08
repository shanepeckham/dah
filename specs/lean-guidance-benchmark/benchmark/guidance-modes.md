# Guidance modes by model and stage

Compares `lean` and `full` guidance for two models across the workshop-questions skill and each RPI phase. Customer material is not included.

## Setup

- Models: `claude-opus-5.5` and `gpt-6.2-sol`, each in `lean` and `full` (4 arms).
- Workshop: each arm generated questions from one bank's scoping notes (redacted here).
- RPI: each arm ran Research, Plan, Implement, and Review, one phase at a time, on a synthetic receipts spec. Each arm worked in its own sandbox repository. The brief: build a stdlib-only Python core with tests, and no human answers open questions.
- Grading: for each stage, a fresh blind grader scored the anonymised outputs. Answer keys were kept separately. All arms also passed pytest and `dah check --strict`.
- Limits: one run per cell and one grader per stage. No provider token or cost data was available.

## Results

| Stage | opus-lean | opus-full | sol-lean | sol-full |
|---|---|---|---|---|
| Workshop questions (/40) | 33 | 34 | **37** | 34 |
| Research (/30) | 23 | 24 | **26** | 24 |
| Plan (/30) | **27** | 23 | 25 | 23 |
| Implement (/30) | 20 | 19 | 19 | **25** |
| Review (/30) | 18 | 23 | 15 | **27** |

## Findings

- In the writing stages (workshop questions, research, plan), `lean` scored higher than `full` for Sol. Opus scored about the same in both modes.
- In Implement and Review, `full` produced fewer defects and stronger reviews. The sol-full implementation had no bugs found by probing, and its review found the known defects. The lean reviews missed real bugs, for example a receipt that could be attached to two claims.
- Opus invented decisions in both modes, for example readability thresholds, a deletion policy, and an answer to an open question, and sometimes credited them to a named owner.
- Three arms put task `Refs:` trailers on plan or docs commits. As a result, `dah trace` counts those tasks as committed even though the commits did not implement them.

## Change

- `gpt-6*-sol*` moved from `full_models` to `lean_models`.
- New `guidance.full_phases` setting, default `["implement", "review"]`. When the mode is `auto`, these phases use `full` whatever the model.
- `dah guidance` now takes `--phase`. The RPI skill resolves guidance at the start of each phase.

## Next

- Rerun with 3 or more runs per cell before relying on the Opus results.
- Make `dah check` flag task `Refs:` on commits that do not change code or tests.
