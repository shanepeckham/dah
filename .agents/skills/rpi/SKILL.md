---
name: rpi
description: Research, plan, implement, and review a change with durable, traceable artifacts in specs/<slug>/. Use for any change bigger than one sentence; supports manual, auto, and plan-only modes.
license: MIT AND CC-BY-4.0
---
# RPI: research, plan, implement, review

Adapted from microsoft/hve-core (CC BY 4.0); see NOTICE.md. Files are the memory: resume from them, not from chat.

## Start or resume
1. Open `specs/<slug>/state.json`; if missing, run `python3 -m dah new <slug>`. Read `phase`, `mode`, `next`, `blockers`.
2. Modes: `manual` (default; finish a phase, summarize, wait for "next"), `auto` (continue through review; stop only for a blocker, a failed gate, a destructive or external action, or human approval), `plan-only` (research and plan, then stop).
3. Quick lane: a one-sentence change with no new requirement skips research and plan; implement with a test, then review.

## Phases
| Phase | Load | Writes | Exit gate |
|---|---|---|---|
| Research | `references/research.md` | `research.md` (`F-###`) | Questions answered or blockers listed |
| Plan | `references/plan.md` | `plan.md` (`T-###`) | Every FR/US/NFR planned or deferred; one critique pass |
| Implement | `references/implement.md` | code, tests, `log.md` | Each task tested, committed with `Refs: <slug>/T-###`, ticked |
| Review | `references/review.md` | `review.md` (`RV-###`) | Verdict recorded; `python3 -m dah check --strict` passes |

Templates live in `assets/`. Load one phase reference at a time.

## State discipline
- Before and after each phase change, update `state.json`: `phase`, `next`, `updated`, and short `decisions`, `blockers`, `follow_ups` entries with IDs.
- Record decisions as `DEC-###` in the phase document; human decisions name the person.
- When context gets heavy, update the files, then compact or restart and resume from `state.json`.

## Delegation
- Send each independent research question, and the review, to a fresh-context subagent (Claude: `researcher`, `reviewer`). Workers write evidence to the phase document and return at most 10 lines.
- Never delegate decisions or approvals.

## After review
- `Complete`: set `phase` to `done` when every acceptance criterion passes.
- `Iterate`: rank required follow-ups; in auto mode start the next loop for the top item (quick lane when it fits). Skip optional polish.
- If a loop makes no progress on the same finding, stop and record a blocker.

## Reply contract
`RPI <slug> · <phase> · <status>`, then up to 5 lines: changes (IDs, paths), checks run, blockers, next step. Ask one question at a time, only for decisions.
