---
name: dah-workshop-questions
description: Generate grounded, prioritised questions for a customer scoping or discovery workshop from the material gathered so far (scoping notes, transcripts, goals, prior Q&A). Use before a workshop to produce a points-to-confirm pre-read and a facilitator question guide.
license: MIT
---
# Workshop questions

Goal: every workshop question closes a gap, confirms an assumption, or settles a decision named in the gathered material, so the team leaves the room with what it needs.

## Guidance
At the start, run `python3 -m dah guidance --model <host model ID>`. Omit `--model` when the host does not report its model; never guess it.
- `full`: follow `references/procedure.md` and the lenses and craft rules in `references/lenses.md`.
- `lean`: work from this file and `assets/questions.md` only, and choose your own method.

## Required output
Use the template in `assets/questions.md`. Give each workshop goal an ID (`G1`, `G2`…).
- **Part A, points to confirm.** Send this ahead. It plays back our understanding as statements the customer can answer yes, no or clarify, and it lists materials to request.
- **Part B, facilitator guide.** One section per workshop. Each lead question carries `[G#]` tags, an *Ask / Request / Tests* note and short follow-ups. Number questions per workshop (`CM-01`, `LG-01`…); these are working labels, not spec IDs.
- **Coverage table.** Each goal maps to its question IDs, plus gaps and contradictions to raise.

Output path: inside a spec, `specs/<slug>/workshop/questions.md`. Otherwise, next to the source as `<source name> - workshop questions.md`.

Both modes:
- Keep the source's sensitivity: refer to customer people by role, and copy no raw personal or client data.
- If a source is encrypted or rights-protected, read it only through a channel that enforces its label (for example the Microsoft 365 Word or Copilot tools); otherwise ask for a permitted export. Never strip protection.
- After the workshop, record the answers as `SRC`/`IN` with the `dah-inputs` skill.

## Done and stop
- Done: both parts and the coverage table are written and this self-check passes:
  - Every goal is covered.
  - No question asks for something the source already answers.
  - Each lead question carries one decision.
  - Numbers and quotes match the source.
  - Nothing is invented.
- Reply with the path, the guidance mode, the question count per workshop, any uncovered goal and the top gaps.
- If there is no goal or exit criterion in the sources, propose goals and ask the user to confirm them before writing questions.
- Stop and ask if a source cannot be read through a permitted channel.

## Plugin runtime

Use the Disciplined AI Harness plugin rules when this skill refers to `AGENTS.md`. Run `python3 -m dah` commands through the `dah_run` MCP tool with the same arguments and the absolute project workspace. See the plugin README for direct CLI use.
