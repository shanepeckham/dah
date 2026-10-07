---
name: prd
description: Draft a short, testable Product Requirements Document (prd.md) from the BRD with acceptance criteria and live quality scoring. Use once the BRD is in review or approved, or for a product change with clear inputs.
license: MIT AND CC-BY-4.0
---
# PRD builder

The PRD states product behavior precisely enough to test, traced to the BRD.

## Flow
1. Read `brd.md` and `inputs.md`. Every PRD item cites the BR, BO, CON, or IN it serves.
2. Start from `assets/prd.md` (`python3 -m dah new <slug> --with prd` scaffolds it).
3. Draft:
   - Success metrics `SM-###`, one or more per BO: metric, baseline to target, date, and how it is measured.
   - Functional `FR-###`: `[When <trigger>,] the <system> shall <response>.` One behavior each.
   - Stories `US-###` where a user view helps: `As a <role>, I want <goal>, so that <benefit>.`
   - Non-functional `NFR-###`: threshold with unit and comparator, plus how it is verified (`p95 under 2 s, measured by synthetic tests`).
   - Acceptance `AC-###` for every FR and US: `Given <context>, when <action>, then <observable result>.` Cite the FR or US.
   - Scope: MVP versus later; cite deferred BR items.
4. Numbers come from cited items or a `DEC-###` that names who decided; ask the user for missing targets.
5. Fix the `DAH` scorecard findings until 85+ with gates ok. Then hand over to the rpi skill and set `state.json` `phase: research`.

## Style
No implementation design or pixel detail; no vague terms; at most 1,800 words; one sentence per item where possible.
