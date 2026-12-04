---
name: dah-brd
description: Draft a short, grounded Business Requirements Document (brd.md) from inputs with live quality scoring. Use when stakeholders must agree the business problem, objectives, and requirements before product design.
license: MIT AND CC-BY-4.0
---
# BRD builder

The BRD states the business why and what, never the how. Goal: a BRD stakeholders can approve, every claim traced to inputs.

## Flow
1. Read `inputs.md` and any `dt/` notes. If inputs are thin, use the `dah-inputs` skill first.
2. Start from `assets/brd.md`.
3. Draft one section at a time, one sentence per item where possible:
   - Objectives `BO-###`: verb, metric, baseline to target, date; cite the IN.
   - Requirements `BR-###`: `<actor> must <business capability>`; one need per item; cite the motivating IN and the BO it serves.
   - Constraints `CON-###` and assumptions `ASM-###` cite their IN; risks `RSK-###` carry a mitigation; questions `Q-###` an owner.
   - Scope: name what is out, citing each IN you will not address.
4. Run the quality loop (AGENTS.md) after each edit; never game a metric.
5. When the user asks for review, run the `dah-req-review` skill (advisory), then set `status: review`; humans approve through PR review. Update `state.json`: `phase: specify`, `next: PRD`.

## Done and stop
- Done: band `ready` with gates ok, and `status: review` once the user asks.
- Draft every section the inputs settle. For each decision they cannot settle (targets, owners, priorities), ask or record a `Q-###` with an owner, then stop; record answers as `DEC-###` naming who decided.

## Style
Plain words; no "user-friendly", "fast", or "etc."; numbers with units; no UI or technology choices.

## Plugin runtime

Use the Disciplined AI Harness plugin rules when this skill refers to `AGENTS.md`. Run `python3 -m dah` commands through the `dah_run` MCP tool with the same arguments and the absolute project workspace. See the plugin README for direct CLI use.
