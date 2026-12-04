# Research

Goal: enough evidence to plan, no more.

1. List questions from the PRD (FR, NFR, AC), open blockers, and the request. Mark the ones that need a decision.
2. Codebase first: search, read the smallest relevant files, note conventions, tests, and similar code. Cite `path#symbol`.
3. External sources only when needed: official docs, standards, primary repositories. Cite the URL and retrieval date.
4. Contrarian pass: look for evidence against the leading option and for a simpler alternative.
5. Write findings as atoms: `- F-001 [✅|🔎|💡] (FR-002): claim. Evidence: ... Implication: ...` where ✅ is fact, 🔎 partial, 💡 hypothesis.
6. Compare options in one table (pros, cons, evidence, pick). Record a `DEC-###` with the rationale only when the choice changes no requirement, scope, or architecture; otherwise recommend and record a `Q-###` with its owner.
7. Stop when the questions are answered, new sources repeat old ones, or a blocker needs the user.

Delegate per the SKILL rules and merge returned findings into `F-###` atoms yourself.

Exit: "Ready to plan?" answered yes, or blockers listed with the smallest action that clears each.
