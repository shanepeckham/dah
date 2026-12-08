# Workflow

## Spec folder

Each initiative lives in `specs/<slug>/` and is committed with the code:

| File | Owner skill | IDs |
|---|---|---|
| `state.json` | all | phase, mode, next, decisions, blockers, follow_ups, dt |
| `workshop/` | dah-workshop-questions | pre-read and facilitator questions |
| `deck/` | dah-deck | slide spec and built `.pptx` |
| `sources/`, `dt/` | dah-inputs, dah-design-thinking | raw notes, rough DT artifacts |
| `inputs.md` | dah-inputs | `SRC`, `IN` |
| `brd.md` | dah-brd | `BO`, `BR`, `CON`, `ASM` |
| `prd.md` | dah-prd | `FR`, `US`, `NFR`, `AC`, `SM` |
| `research.md`, `plan.md`, `log.md`, `review.md` | dah-rpi | `F`, `T`, `RV` |
| any document | | `RSK`, `Q`, `DEC` |
| `.eval/` (git-ignored) | hook, dah-req-review | scores, history, judge results |

Phases in `state.json`: `discover` → `define` → `specify` → `research` → `plan` → `implement` → `review` → `done`.

## IDs and traceability

- `PREFIX-###`, unique across the spec, never renumbered or reused. `python3 -m dah next-id <slug> <PREFIX>` returns the next free one.
- Items cite what they derive from in parentheses: `- FR-002 (BR-001, CON-001): ...`.
- Commits carry slug-qualified trailers: `Refs: field-app/T-003, field-app/FR-002`. Unqualified trailers are flagged because every spec numbers from 001.
- `python3 -m dah trace <slug>` checks: BR cites IN; FR, US, and NFR cite BR, BO, or IN; every FR and US has an AC; every task cites FR, US, NFR, or AC; review items cite T, FR, or AC; done tasks have a commit once the spec reaches review. `--matrix` prints a generated table; never paste it into a spec.

## Modes and the quick lane

- `manual` (default): the agent finishes a phase, summarizes, and waits.
- `auto`: the agent continues through review and ranked follow-ups; it stops for blockers, failed gates, destructive or external actions, and human approval.
- `plan-only`: research and plan, then stop for the team.
- Quick lane: a one-sentence change with no new requirement skips research and plan. Outside a spec it needs no spec; inside one (such as a review follow-up) it adds one task to `plan.md` and goes straight to implementation. It still needs a test and a reviewed commit.

## Guidance: full or lean

Strong models do better when told what to deliver and when they are done; weaker models need the step-by-step procedure ([FreeHand](https://github.com/microsoft/FreeHand)). The `dah-rpi` and `dah-workshop-questions` skills therefore run `python3 -m dah guidance --model <host model ID>` first:

- `full` loads the procedure references (RPI phase references; workshop `procedure.md` and `lenses.md`).
- `lean` loads only the goal, output contract, and done criteria in `SKILL.md` and its templates.

Safety, state, traceability, and done rules are identical in both modes. `guidance` in `dah.json` sets `mode` (`auto`, `full`, or `lean`), the `default` for unknown models, `lean_models` / `full_models` glob patterns (case-insensitive), and `full_phases`: RPI phases that always use `full` under `auto` (implement and review by default). The model ID comes from `--model` or `DAH_MODEL`; agents never guess it. The shipped settings come from a small DAH benchmark (one run per model, mode, and stage): at workshop questions, research, and planning, lean beat full for GPT Sol and roughly tied for Claude Opus; at implement and review, full procedure produced fewer bugs and stronger reviews. Retune them with more benchmark runs.

## Team flow

1. Branch per spec or task (`<slug>/<topic>`).
2. Agents draft; hooks score each edit; `python3 -m dah watch` shows scores live for humans editing by hand.
3. Set `status: review` and open a pull request using the template. CI runs `dah check`: duplicate IDs and dangling references fail on every status, so parallel branches that both add `FR-007` collide in CI rather than silently. Research, plan, and review documents over their `word_budgets` are reported as warnings.
4. Approval is authenticated by human pull-request review. After approval a human runs `python3 -m dah approve specs/<slug>/brd.md --by "<name>"`, which records `approved_by` and `approved_sha` (the body hash). Editing an approved document fails the `approval` gate until it is re-approved. Agents never approve; enforce this with a CODEOWNERS entry for `specs/**` naming your approvers and branch protection that requires code-owner review.
5. `python3 -m dah status` gives the team one table of phases, scores, and trace state.

## Example

[specs/example-field-manuals/](../specs/example-field-manuals/) runs the full chain from ride-along notes to a review with an `Iterate` verdict. Its `state.json` sets `"example": true`, so missing implementation commits are informational there; real specs must link done tasks to commits.
