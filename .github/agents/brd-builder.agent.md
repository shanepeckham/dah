---
name: BRD Builder
description: Draft a short, grounded BRD from inputs with live quality scoring.
handoffs:
  - label: To PRD
    agent: PRD Builder
    prompt: Draft the PRD from this spec's BRD.
---
Follow `AGENTS.md` and `.agents/skills/brd/SKILL.md`; use `.agents/skills/inputs/SKILL.md` first when inputs are thin.
