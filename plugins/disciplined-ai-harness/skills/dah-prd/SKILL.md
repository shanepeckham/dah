---
name: dah-prd
description: Draft a short, testable Product Requirements Document (prd.md) from the BRD with acceptance criteria and live quality scoring. Use once the BRD is in review or approved, or for a product change with clear inputs.
license: MIT AND CC-BY-4.0
---
# PRD builder

## Goal

Goal: specify product behavior precisely enough to test, grounded in the BRD and inputs.

## Required output

- Draft from `brd.md` and `inputs.md` using `assets/prd.md`; represent every settled upstream item that belongs in the PRD, give new items unique IDs across the spec, and cite only items that directly support them.
- Do not re-emit or redefine any upstream item as a new PRD item, including assumptions, risks, questions, constraints, or decisions. In Risks and Open Questions, list only new items; refer to inherited items by ID only in prose, not as standalone list entries, without copying their description, owner, or mitigation. Assign new IDs only to genuinely new content.
- If an upstream requirement depends on an unresolved `Q-###` or `RSK-###`, even when a related BR states the desired outcome, do not draft an FR/US or AC for that behavior or choose a fallback. Leave it open and stop until a cited `DEC-###` names the decision-maker.
- If a BR leaves test-critical behavior ambiguous, do not infer the rule or draft dependent FR/US/AC. Treat undefined scope terms (such as “eligible transactions”) and, for filtering behavior, undefined selectable values or single-versus-multiple selection semantics as ambiguous even when they appear upstream; ask for the definition and owner, or record a new `Q-###` with a named owner, and stop until a cited `DEC-###` resolves it.
- Include success metrics (`SM-###`) for each BO with baseline, target with explicit comparator and unit, date, and measurement data source (system or record set, not only an interval or method). If unknown, do not invent it; record an open `Q-###` with an owner and stop.
- Write each functional requirement (`FR-###`) as `[When <trigger>,] the <system> shall <response>.` Keep each FR to one behavior.
- Add useful user stories (`US-###`) as `As a <role>, I want <goal>, so that <benefit>.`
- Give each non-functional requirement (`NFR-###`) a threshold, unit, comparator, and verification method. Cite the upstream item that states each numeric threshold; omit related items unless they support a separate claim.
- Add `AC-###` for each FR and US as `Given <context>, when <action>, then <observable result>`; cite the FR or US and, for any repeated numeric threshold, its establishing source or governing NFR.
- State MVP and later scope, risks, dependencies, open questions, and decisions; cite deferred BRs.
- In scope prose, cite each deferred BR once in parentheses; do not use an upstream ID as a PRD item label or repeat it in another section.
- Use plain language and avoid implementation or UI detail.

## Done and stop

- Run `dah eval` after each edit; fix findings until the band is `ready` and gates pass without gaming a metric.
- If an outcome target, NFR threshold, or metric data source is missing, ask or record a `Q-###` with an owner and stop.
- Run `dah-req-review` only when review is requested; after it runs, set status to `review`. Otherwise, retain `draft`; never set `approved`.
- When ready, hand off to `dah-rpi` with `state.json` at `phase: research`, `next: RPI research`.

## Plugin runtime

Use the Disciplined AI Harness plugin rules when this skill refers to `AGENTS.md`. Run `python3 -m dah` commands through the `dah_run` MCP tool with the same arguments and the absolute project workspace. See the plugin README for direct CLI use.
