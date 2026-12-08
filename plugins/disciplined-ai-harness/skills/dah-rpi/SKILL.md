---
name: dah-rpi
description: Research, plan, implement, and review a change with durable, traceable artifacts in specs/<slug>/. Use for any change that adds a requirement or cannot be stated in one sentence; supports manual, auto, and plan-only modes.
license: MIT AND CC-BY-4.0
---
# RPI: research, plan, implement, review

Goal: each planned acceptance criterion proven by recorded evidence; files, not chat, are the memory. Adapted from microsoft/hve-core (CC BY 4.0); see NOTICE.md.

## Start or resume
1. Open `specs/<slug>/state.json` and read `phase`, `mode`, `next`, `blockers`.
2. Modes: `manual` (default; finish a phase, summarize, wait for "next"), `auto` (continue through review; stop only for a blocker, a failed gate, a destructive or external action, or human approval), `plan-only` (research and plan, then stop). A request for one phase runs only that phase.
3. Guidance: at the start of each phase, run `python3 -m dah guidance --model <host model ID> --phase <phase>` (omit `--model` when the host does not report its model; never guess it) and record the result as `guidance` in `state.json`. Implement and Review default to `full`.

## Phases
| Phase | Load (`full` only) | Writes | Exit gate |
|---|---|---|---|
| Research | `references/research.md` | `research.md` (`F-###`) | Questions answered or blockers listed |
| Plan | `references/plan.md` | `plan.md` (`T-###`) | Every FR/US/NFR planned or deferred; one critique pass |
| Implement | `references/implement.md` | code, tests, `log.md` | Each task tested, ticked, and committed with `Refs:` |
| Review | `references/review.md` | `review.md` (`RV-###`) | Verdict recorded; `python3 -m dah check --strict` passes |

Templates live in `assets/` and apply in both modes. With `full` guidance, load one phase reference at a time. With `lean`, skip the phase references: the Writes and Exit gate columns, the templates, and the rest of this file are the contract, and you choose the method.

## State discipline
- Update `state.json` (`phase`, `mode`, `guidance`, `next`, `updated`, short `decisions`, `blockers`, `follow_ups` with IDs) at each phase or mode change; commit it and the spec's changed files when the phase ends.
- Record decisions as `DEC-###` in the phase document, naming who decided.
- When context gets heavy, update the files, compact, and resume from `state.json`.

## Delegation
- Delegate only independent work that would flood your context: one research question per worker, and the review (Claude: `dah-researcher`, `dah-reviewer`). Give each worker its question or diff and scope.
- Workers are read-only, return findings with evidence pointers, and do not dispatch other workers; you merge their findings into the phase document.
- Never delegate decisions or approvals.

## Done and stop
- Done: review verdict `Complete` with every planned AC passing; set `phase: done` with deferred items in `next`.
- `Iterate`: rank required follow-ups; in auto mode start the next loop for the top one (quick lane when it fits). Skip optional polish.
- Stop and record a blocker with the smallest action that clears it when a decision or evidence is missing, or a loop makes no progress on the same finding.

## Reply
`RPI <slug> · <phase> · <guidance> · <status>`, then the AGENTS.md reply.

## Plugin runtime

Use the Disciplined AI Harness plugin rules when this skill refers to `AGENTS.md`. Run `python3 -m dah` commands through the `dah_run` MCP tool with the same arguments and the absolute project workspace. See the plugin README for direct CLI use.
