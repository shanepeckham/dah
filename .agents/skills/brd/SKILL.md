---
name: brd
description: Draft a short, grounded Business Requirements Document (brd.md) from inputs with live quality scoring. Use when stakeholders must agree the business problem, objectives, and requirements before product design.
license: MIT AND CC-BY-4.0
---
# BRD builder

The BRD states the business why and what, never the how. Every claim traces to inputs.

## Flow
1. Read `inputs.md` and any `dt/` notes. If inputs are thin, use the inputs skill first; never fill gaps from imagination.
2. Start from `assets/brd.md` (`python3 -m dah new <slug> --with brd` scaffolds it).
3. Draft one section at a time, one sentence per item where possible:
   - Objectives `BO-###`: verb, metric, baseline to target, date; cite the IN. Targets come from inputs or a `DEC-###` that names who agreed.
   - Requirements `BR-###`: `<actor> must <business capability>`; one need per item; cite the motivating IN and the BO it serves.
   - Constraints `CON-###` and assumptions `ASM-###` cite their IN; risks `RSK-###` carry a mitigation; questions `Q-###` an owner.
   - Scope: name what is out, citing each IN you will not address.
4. Ask the user only for decisions the inputs cannot settle (targets, owners, priorities): one question at a time, with options and a recommendation. Record the answer as `DEC-###`.
5. After each edit read the `DAH` scorecard (or run `python3 -m dah eval specs/<slug>/brd.md`). Fix ranked items until 85+ with gates ok. If a finding is wrong for a good reason, say so; never game it.
6. Optional meaning check: the req-review skill.
7. Set `status: review` when the user asks. Humans approve through PR review, then run `dah approve`. Update `state.json`: `phase: specify`, `next: PRD`.

## Style
Plain words; no "user-friendly", "fast", or "etc."; numbers with units; no UI or technology choices; at most 1,200 words.
