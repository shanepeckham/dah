# Disciplined AI Harness

A lean, portable agent harness for disciplined AI coding: Design Thinking, inputs, BRD, and PRD feed a Research → Plan → Implement → Review loop, with stable IDs from source to commit and **real-time quality scoring** of every requirements document an agent writes.

Built for teams: everything lives in git, hooks score edits as they happen, and `dah check` gates pull requests. No dependencies beyond Python 3.9+ and git.

## Why

| Load per session (tokens, ceil(chars/4)) | This harness | microsoft/hve-core | Smaller by |
|---|---|---|---|
| RPI research | 1,767 | 32,318 | 18.3x |
| RPI plan | 1,756 | 30,670 | 17.5x |
| RPI implement | 1,616 | 19,304 | 11.9x |
| RPI review | 1,673 | 22,648 | 13.5x |
| Design Thinking session | 1,981 | 14,102 | 7.1x |
| BRD / PRD session | 1,351 / 1,323 | 20,096 / 23,499 | 14.9x / 17.8x |
| BRD / PRD template | 268 / 309 | 3,276 / 3,122 | 12.2x / 10.1x |

Reproduce with `python3 -m dah budget --compare ../hve-core`. Smaller context is not only cheaper: a 2026 study found that verbose repository context files raise agent cost by over 20% without improving task success ([Gloaguen et al.](https://arxiv.org/abs/2602.11988)).

## What is inside

| Part | Files |
|---|---|
| Always-on rules (540 tokens) | `AGENTS.md`, `CLAUDE.md` (imports it) |
| Skills, loaded on demand | `.agents/skills/{design-thinking,inputs,brd,prd,req-review,rpi,ship}` |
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

Then work with your agent: "DT Coach, help me scope field-app", "BRD Builder, draft the BRD", "PRD Builder, draft the PRD", "RPI, plan and build it". After every edit to `inputs.md`, `brd.md`, or `prd.md` the hook feeds back a scorecard:

```text
DAH specs/field-app/brd.md 78/100 needs-work Δ+6 · gates ok
structure 100 · grounding 71 · clarity 80 · objectives 72 · concision 95
fix: [1] citation_coverage: BR-003 citations do not support it (IN-002) · [2] smart: BO-002 not time-bound
```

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
python3 -m unittest discover -s tests          # 68 tests, no network
python3 -m dah check --strict && python3 -m dah budget
```

## License

Code is MIT. Some prose is condensed from [microsoft/hve-core](https://github.com/microsoft/hve-core) under CC BY 4.0; see [NOTICE.md](NOTICE.md).
