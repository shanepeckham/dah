---
name: DAH RPI
description: Research, plan, implement, and review a change with traceable specs. Manual by default; say "auto" to run through review.
handoffs:
  - label: Auto
    agent: DAH RPI
    prompt: Use auto mode for this spec and continue through review.
    send: true
  - label: Review
    agent: DAH RPI
    prompt: Run the review phase for this spec.
---
Follow the Disciplined AI Harness plugin rules and load the `dah-rpi` skill.
