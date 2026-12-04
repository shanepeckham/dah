# Disciplined AI Harness

A lean, portable agent harness for disciplined AI coding: Design Thinking, inputs, BRD, and PRD feed a Research → Plan → Implement → Review loop, with stable IDs from source to commit and **real-time quality scoring** of every requirements document an agent writes.

Built for teams: everything lives in git, hooks score edits as they happen, and `dah check` gates pull requests. No dependencies beyond Python 3.9+ and git.

## Why

| Load per session (tokens, ceil(chars/4)) | This harness | microsoft/hve-core | Smaller by |
|---|---|---|---|
| RPI research | 1,888 | 32,318 | 17.1x |
| RPI plan | 1,912 | 30,670 | 16.0x |
| RPI implement | 1,715 | 19,304 | 11.3x |
| RPI review | 1,840 | 22,648 | 12.3x |
| Design Thinking session | 2,163 | 14,102 | 6.5x |
| BRD / PRD session | 1,422 / 1,441 | 20,096 / 23,499 | 14.1x / 16.3x |
| BRD / PRD template | 264 / 276 | 3,276 / 3,122 | 12.4x / 11.3x |

Reproduce with `python3 -m dah budget --compare ../hve-core`. Smaller context is not only cheaper: a 2026 study found that verbose repository context files raise agent cost by over 20% without improving task success ([Gloaguen et al.](https://arxiv.org/abs/2602.11988)).

## What is inside

| Part | Files |
|---|---|
| Always-on rules (691 tokens) | `AGENTS.md`, `CLAUDE.md` (imports it) |
| Skills, loaded on demand | `.agents/skills/dah-{knowledge-base,workshop-questions,deck,design-thinking,inputs,brd,prd,req-review,rpi,ship}` |
| Host agents | `.github/agents/*.agent.md` (Copilot), `.claude/agents/*.md` (Claude subagents) |
| Toolkit (stdlib only) | `dah/`: `eval`, `trace`, `check`, `status`, `budget`, `new`, `next-id`, `judge-pack`, `approve`, `watch`, `install`, `hook`, `mcp`, `shims` |
| Real-time wiring | hooks and MCP for Copilot, Claude Code, Codex, Gemini CLI, Cursor (see [docs/hosts.md](docs/hosts.md)) |
| Worked example | [specs/example-field-manuals/](specs/example-field-manuals/) |

## Quick start

```bash
# Use this repository directly, or install into yours (additive; never overwrites settings):
python3 -m dah install ../your-repo --dry-run
python3 -m dah install ../your-repo

python3 -m dah new field-app --with brd,prd   # scaffold specs/field-app/
python3 -m dah eval specs/field-app/brd.md     # score a document
python3 -m dah trace field-app --matrix        # generated trace matrix
python3 -m dah check --strict                  # the CI gate
```

Then work with your agent: "DAH DT Coach, help me scope field-app", "DAH BRD Builder, draft the BRD", "DAH PRD Builder, draft the PRD", "DAH RPI, plan and build it". After every edit to `inputs.md`, `brd.md`, or `prd.md` the hook feeds back a scorecard:

```text
DAH specs/field-app/brd.md 78/100 needs-work Δ+6 · gates ok
structure 100 · grounding 71 · clarity 80 · objectives 72 · concision 95
fix: [1] citation_coverage: BR-003 citations do not support it (IN-002) · [2] ambiguity: BR-004 vague: user-friendly
```

## Copilot plugin

Use the [self-contained Copilot plugin](plugins/disciplined-ai-harness/README.md) in VS Code or Copilot CLI without copying harness code into each project. Its setup guide covers installation, project initialization, and toolkit commands.

For local evidence and similar solutions, invoke [dah-knowledge-base](.agents/skills/dah-knowledge-base/SKILL.md). Set `HVECHAN_ROOT` to an existing HVEChannel checkout or provide its absolute path with your request. The optional CLI backend needs `uv`, its existing dependencies and a populated index; connection details live in the skill's [replaceable adapter](.agents/skills/dah-knowledge-base/references/connection.md).

To build or update a slide deck, invoke [dah-deck](.agents/skills/dah-deck/SKILL.md) or the **DAH Deck Builder** agent. It writes a JSON slide spec, builds the `.pptx` with `python-pptx` (`pip install python-pptx`), and lints overflow, off-slide shapes, missing notes and restricted terms before a visual check.

## Workflow

```mermaid
flowchart LR
    DT[Design Thinking] --> IN[inputs.md SRC/IN]
    IN --> BRD[brd.md BO/BR]
    BRD --> PRD[prd.md FR/US/NFR/AC/SM]
    PRD --> R[research.md F]
    R --> P[plan.md T]
    P --> I[code + log.md\nRefs: slug/T-###]
    I --> V[review.md RV]
    V -->|follow-ups| R
```

Details: [docs/workflow.md](docs/workflow.md). Metrics, formulas, and sources: [docs/metrics.md](docs/metrics.md). Design choices and the harnesses they borrow from: [docs/design.md](docs/design.md).

## Validate

```bash
python3 -m unittest discover -s tests          # no network
python3 -m dah check --strict && python3 -m dah budget
```

## License

Code is MIT. Some prose is condensed from [microsoft/hve-core](https://github.com/microsoft/hve-core) under CC BY 4.0; see [NOTICE.md](NOTICE.md).
