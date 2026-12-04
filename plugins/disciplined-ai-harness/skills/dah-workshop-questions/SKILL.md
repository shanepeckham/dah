---
name: dah-workshop-questions
description: Generate grounded, prioritised questions for a customer scoping or discovery workshop from the material gathered so far (scoping notes, transcripts, goals, prior Q&A). Use before a workshop to produce a points-to-confirm pre-read and a facilitator question guide.
license: MIT
---
# Workshop questions

Goal: every workshop question closes a gap, confirms an assumption, or settles a decision named in the gathered material, so the team leaves the room with what it needs.

1. Read every source the user names. For `.docx`, try `textutil -convert txt -stdout <file>` (macOS) or `pandoc`. If the file is encrypted or rights-protected, read it only through a channel that enforces its label (for example the Microsoft 365 Word or Copilot tools); otherwise ask for a permitted export. Never strip protection.
2. Extract, with a pointer to where each item was said:
   - Facts already known, such as volumes, actors, systems, numbers and quotes.
   - Workshop goals or exit criteria, and the downstream document each one feeds (for example SoW sections).
   - Gaps, contradictions, assumptions, risks and open decisions.
   - Who will be in the room, by role.
   - One block per use case or workshop when there are several.
3. Plan coverage. Give each goal an ID (`G1`, `G2`…) and map it to the lenses in `references/lenses.md`. Each goal needs a question; skip lenses the source already settles, and turn settled facts into playback statements instead.
4. Write questions by the craft rules in `references/lenses.md`. Use the template in `assets/questions.md`:
   - **Part A, points to confirm.** Send this ahead. It plays back our understanding as statements the customer can answer yes, no or clarify, and it lists materials to request.
   - **Part B, facilitator guide.** One section per workshop, grouped by lens. Each lead question carries `[G#]` tags, an *Ask / Request / Tests* note and short follow-ups.
   - **Coverage table.** Each goal maps to its question IDs, plus gaps and contradictions to raise.
5. Output path: inside a spec, `specs/<slug>/workshop/questions.md`. Otherwise, next to the source as `<source name> - workshop questions.md`. Keep the source's sensitivity: refer to customer people by role, and copy no raw personal or client data.
6. Self-check before replying:
   - Every goal is covered.
   - No question asks for something the source already answers.
   - Each lead question carries one decision.
   - Numbers and quotes match the source.
   - Nothing is invented.

Number questions per workshop (`CM-01`, `LG-01`…). These are working labels, not spec IDs. After the workshop, record the answers as `SRC`/`IN` with the `dah-inputs` skill.

## Done and stop
- Done: both parts and the coverage table are written, every goal is covered, and the self-check passes. Reply with the path, the question count per workshop, any uncovered goal and the top gaps.
- If there is no goal or exit criterion in the sources, propose goals from the lenses and ask the user to confirm them before writing questions.
- Stop and ask if a source cannot be read through a permitted channel.

## Plugin runtime

Use the Disciplined AI Harness plugin rules when this skill refers to `AGENTS.md`. Run `python3 -m dah` commands through the `dah_run` MCP tool with the same arguments and the absolute project workspace. See the plugin README for direct CLI use.
