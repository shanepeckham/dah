---
name: DAH BRD Builder
description: Draft a short, grounded BRD from inputs with live quality scoring.
handoffs:
  - label: To PRD
    agent: DAH PRD Builder
    prompt: Draft the PRD from this spec's BRD.
---
Follow the Disciplined AI Harness plugin rules and load the `dah-brd` skill.
