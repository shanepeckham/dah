---
name: inputs
description: Capture sources and atomic, attributed input statements (SRC, IN) for a spec before writing requirements. Use after interviews, workshops, meetings, tickets, or Design Thinking sessions.
license: MIT AND CC-BY-4.0
---
# Inputs

Inputs are the evidence every requirement cites. Record what was said or observed, not what to build.

1. Store raw material (notes, transcripts, exports) under `specs/<slug>/sources/` when allowed. Use roles instead of names; never store secrets or unneeded personal data.
2. Add one `SRC-###` per source with who or what, the date, and where it lives: `- SRC-001: Interviews with 6 field reps, 2026-09-08; notes in sources/interviews.md.`
3. Add one `IN-###` per fact, need, constraint, or quote: `- IN-001 [validated] (SRC-001): Reps lose paper receipts.`
   - Confidence: `[validated]` seen in 2+ sources or measured; `[assumed]` from one or indirect source; `[unknown]` speculative.
   - Quote exact words in "double quotes" and name the source file in the SRC; the evaluator checks quotes against it.
   - No solutions, priorities, or interpretation. Split compound statements.
4. Run `python3 -m dah eval specs/<slug>/inputs.md` and fix provenance gaps until attribution and confidence reach 100%.
5. Next: the brd skill. Set `state.json` `phase` to `define`.

Template: `assets/inputs.md`. Budget: 1,500 words.
