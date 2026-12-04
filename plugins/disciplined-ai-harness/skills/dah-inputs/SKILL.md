---
name: dah-inputs
description: Capture sources and atomic, attributed input statements (SRC, IN) for a spec before writing requirements. Use after interviews, workshops, meetings, tickets, or Design Thinking sessions.
license: MIT AND CC-BY-4.0
---
# Inputs

Goal: every requirement can cite a sourced, atomic input. Record what was said or observed, not what to build.

1. Store raw material (notes, transcripts, exports) under `specs/<slug>/sources/` when allowed. Use roles instead of names.
2. Add one `SRC-###` per source with who or what, the date, and where it lives: `- SRC-001: Interviews with 6 field reps, 2026-09-08; notes in sources/interviews.md.`
3. Add one `IN-###` per fact, need, constraint, or quote: `- IN-001 [validated] (SRC-001): Reps lose paper receipts.`
   - Confidence: `[validated]` seen in 2+ sources or measured; `[assumed]` from one or indirect source; `[unknown]` speculative.
   - Quote exact words in "double quotes" and name the source file in the SRC; the evaluator checks quotes against it.
   - No solutions, priorities, or interpretation. Split compound statements.
4. Run the quality loop (AGENTS.md) after each edit. Next: the `dah-brd` skill; set `state.json` `phase: define`, `next: BRD`.

Template: `assets/inputs.md`.

## Done and stop
- Done: band `ready`, gates ok, and attribution and confidence at 100%.
- A statement with no source is not an input: ask for its source or record a `Q-###`.

## Plugin runtime

Use the Disciplined AI Harness plugin rules when this skill refers to `AGENTS.md`. Run `python3 -m dah` commands through the `dah_run` MCP tool with the same arguments and the absolute project workspace. See the plugin README for direct CLI use.
