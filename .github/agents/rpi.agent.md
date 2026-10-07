---
name: RPI
description: Research, plan, implement, and review a change with traceable specs in specs/<slug>/. Manual by default; say "auto" to run through review.
handoffs:
  - label: Auto
    agent: RPI
    prompt: Use auto mode for this spec and continue through review.
    send: true
  - label: Review
    agent: RPI
    prompt: Run the review phase for this spec.
---
Follow `AGENTS.md` and `.agents/skills/rpi/SKILL.md`. Resume from `specs/<slug>/state.json` when it exists; otherwise create the spec with `python3 -m dah new <slug>`.
