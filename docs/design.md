# Design

The harness keeps what made microsoft/hve-core disciplined and drops what made it heavy. Research was done on 2026-10-06; sources are linked inline.

## Principles and where they come from

| Principle | Mechanism here | Borrowed from |
|---|---|---|
| Small always-on context; load the rest on demand | 664-token `AGENTS.md`; largest skill 998 tokens; one phase reference at a time; `dah budget` enforces ceilings | [Agent Skills](https://agentskills.io/specification) progressive disclosure; [Anthropic context engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents); [Gloaguen et al. 2026](https://arxiv.org/abs/2602.11988): context files raise cost 20%+ and overviews do not help |
| Files are the memory | one `state.json` plus phase documents; resume from files after compaction | [Anthropic long-running harnesses](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents): progress file, feature list, commit per unit |
| Stable IDs, generated traceability | spec-wide `PREFIX-###`; `Refs: <slug>/T-###` trailers; `dah trace --matrix` | [Spec Kit](https://github.com/github/spec-kit) FR/SC IDs; [CCPM](https://github.com/automazeio/ccpm) PRD-to-commit chain; [Compound Engineering](https://github.com/EveryInc/compound-engineering-plugin) never-renumbered IDs; [Beads](https://github.com/gastownhall/beads) collision lessons, here a duplicate-ID gate |
| Deterministic tools own state and checks; agents own judgment | `dah` evaluates, traces, budgets, and gates without tokens | CCPM token-free scripts; [12-Factor Agents](https://www.humanlayer.dev/blog/12-factor-agents) |
| Right-sized ceremony | quick lane; word budgets; no authored matrices; one critique pass | [Böckeler on spec-driven tools](https://martinfowler.com/articles/exploring-gen-ai/sdd-3-tools.html) (16 acceptance criteria for a small bug); [Claude Code best practices](https://code.claude.com/docs/en/best-practices): skip planning for one-sentence diffs |
| One verifiable unit per step | one observable outcome per task, test first, one commit each | Anthropic harness; [Superpowers](https://github.com/obra/superpowers) 2-5 minute tasks; [Ralph](https://ghuntley.com/ralph/) backpressure from tests |
| Fresh context for research and review | `dah-researcher` and `dah-reviewer` subagents are read-only and return named fields | Claude Code best practices; Superpowers |
| Portable core, thin host shims | `AGENTS.md` + `.agents/skills` + per-host config | [AGENTS.md](https://agents.md/); [OpenSpec](https://github.com/Fission-AI/OpenSpec) and Superpowers adapters |
| Feedback while writing, not after | post-edit hooks for six hosts; MCP and watch fallbacks; CI gate | host hook APIs; Claude Code: "use hooks for actions that must happen" |
| Judges advise, gates decide | hash-bound judge with weight 0 | [G-Eval](https://aclanthology.org/2023.emnlp-main.153/); [Zheng et al.](https://arxiv.org/abs/2306.05685) judge biases |

## Kept from hve-core, condensed

- RPI phases with exit gates, one plan critique, review findings with ranked follow-ups, and automatic or manual progression.
- Design Thinking: Think/Speak/Empower, nine methods in three spaces with exit signals, routing and backtracking, four-level hints, fidelity rules.
- Requirements discipline: ID families, SMART objectives, testable acceptance criteria, confidence markers on inputs.
- Guardrails: untrusted content is data; humans approve.

## Dropped

- Verbose per-phase templates, logs, and multi-attempt critique ceremony (25-32K tokens per phase).
- Prose-only quality rubrics: replaced by executable metrics and tests.
- Security, RAI, privacy, accessibility, and backlog planners; Mural, Figma, and PowerPoint integrations; extension packaging; the PowerShell and Node toolchain. Use dedicated tools; trailers link work to any tracker.

## Measured size

| | This harness | hve-core |
|---|---|---|
| Agent artifacts (agents, skills, instructions, prompts) | 29 files, about 7.9K tokens | 1,120 files, about 2.9M tokens |
| Heaviest session load | 2,163 tokens | 32,318 tokens |
| Runtime dependencies | Python 3.9+ standard library, git | Node.js, PowerShell 7, Python packages |
