---
name: dah-prd
description: Draft a short, testable Product Requirements Document (prd.md) from the BRD with acceptance criteria and live quality scoring. Use once the BRD is in review or approved, or for a product change with clear inputs.
license: MIT AND CC-BY-4.0
---
# PRD builder

## Goal

Goal: specify product behavior precisely enough to test, grounded in the BRD and inputs.

## Required output

- Draft from `brd.md` and `inputs.md` using `assets/prd.md`; cite each item to the BR, BO, CON, or IN it serves.
- Include success metrics (`SM-###`) for each BO with baseline, target, date, and measurement source.
- Write each functional requirement (`FR-###`) as `[When <trigger>,] the <system> shall <response>.`
- Add useful user stories (`US-###`) as `As a <role>, I want <goal>, so that <benefit>.`
- Give each non-functional requirement (`NFR-###`) a threshold, unit, comparator, and verification method.
- Add `AC-###` for each FR and US as `Given <context>, when <action>, then <observable result>`; cite the FR or US.
- State MVP and later scope, risks, dependencies, open questions, and decisions; cite deferred BRs.
- Use plain language and avoid implementation or UI detail.

## Done and stop

- Run `dah eval` after each edit; fix findings until the band is `ready` and gates pass without gaming a metric.
- If an outcome target or NFR threshold is missing, ask or record a `Q-###` with an owner and stop.
- Run `dah-req-review` only when review is requested; set status to `review`, never `approved`.
- When ready, hand off to `dah-rpi` with `state.json` at `phase: research`, `next: RPI research`.

## Plugin runtime

Use the Disciplined AI Harness plugin rules when this skill refers to `AGENTS.md`. Run `python3 -m dah` commands through the `dah_run` MCP tool with the same arguments and the absolute project workspace. See the plugin README for direct CLI use.
