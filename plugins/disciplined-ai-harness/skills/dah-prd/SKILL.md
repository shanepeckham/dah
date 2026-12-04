---
name: dah-prd
description: Draft a short, testable Product Requirements Document (prd.md) from the BRD with acceptance criteria and live quality scoring. Use once the BRD is in review or approved, or for a product change with clear inputs.
license: MIT AND CC-BY-4.0
---
# PRD builder

Goal: product behavior precise enough to test, traced to the BRD.

## Flow
1. Read `brd.md` and `inputs.md`. Every PRD item cites the BR, BO, CON, or IN it serves.
2. Start from `assets/prd.md`.
3. Draft:
   - Success metrics `SM-###`, one or more per BO: metric, baseline to target, date, and how it is measured.
   - Functional `FR-###`: `[When <trigger>,] the <system> shall <response>.` One behavior each.
   - Stories `US-###` where a user view helps: `As a <role>, I want <goal>, so that <benefit>.`
   - Non-functional `NFR-###`: threshold with unit and comparator, plus how it is verified (`p95 under 2 s, measured by synthetic tests`).
   - Acceptance `AC-###` for every FR and US: `Given <context>, when <action>, then <observable result>.` Cite the FR or US.
   - Scope: MVP versus later; cite deferred BR items.
4. Run the quality loop (AGENTS.md) after each edit; never game a metric.
5. When the user asks for review, run the `dah-req-review` skill (advisory), then set `status: review`.

## Done and stop
- Done: band `ready` with gates ok; hand over to the `dah-rpi` skill with `state.json` `phase: research`, `next: RPI research`.
- Draft every item the BRD and inputs settle. For a missing target or threshold, ask or record a `Q-###` with an owner, then stop; record answers as `DEC-###`.

## Style
No implementation design or pixel detail; no vague terms; one sentence per item where possible.

## Plugin runtime

Use the Disciplined AI Harness plugin rules when this skill refers to `AGENTS.md`. Run `python3 -m dah` commands through the `dah_run` MCP tool with the same arguments and the absolute project workspace. See the plugin README for direct CLI use.
