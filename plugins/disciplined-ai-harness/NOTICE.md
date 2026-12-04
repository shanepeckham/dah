# Notices

## Code

All code in this repository (`dah/`, `tests/`, host configuration files) is original and licensed under the MIT License in `LICENSE`.

## Content derived from microsoft/hve-core

Some prose condenses and adapts original content from [microsoft/hve-core](https://github.com/microsoft/hve-core).
That content is Copyright (c) Microsoft Corporation and licensed under
[Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/).
It was shortened, restructured, rewritten, and combined with original material. Microsoft does not endorse this project.
The derived portions remain under CC BY 4.0; original additions in the same files are MIT. Those files carry the SPDX expression `MIT AND CC-BY-4.0`.

| File or directory | Derived from (hve-core) | Changes |
|---|---|---|
| `AGENTS.md` | guardrails in shared instructions (untrusted content, human review) | condensed to rules |
| `.agents/skills/dah-rpi/` | RPI agent and `rpi-*` skills | rewritten as one skill with short phase references |
| `.agents/skills/dah-design-thinking/` | DT coach agent, `dt-coaching-foundation`, `dt-methods` | condensed method tables, hints, quality rules |
| `.agents/skills/dah-inputs/` | DT-to-RPI handoff confidence markers | rewritten as input-atom capture |
| `.agents/skills/dah-brd/`, `.agents/skills/dah-prd/` | BRD/PRD builders, `requirements-author` (ID families, SMART, acceptance-criteria rules) | new short templates and evaluator-driven loop |
| `.github/agents/` | RPI, DT coach, BRD and PRD builder agent concepts | thin pointers to skills |

## Standards and research cited by name only

The evaluator implements original checks inspired by published work. No standard text, templates, examples,
or word lists were copied: ISO/IEC/IEEE 29148 (characteristic names), EARS (Mavin et al., 2009), INCOSE Guide
to Writing Requirements, NASA SATC ARM indicators, Requirements Smells (Femmer et al., 2017), the Quality User
Story framework (Lucassen et al., 2016), Ragas faithfulness and context recall, G-Eval, Flesch Reading Ease, and
Gherkin keywords. Sources are listed in `docs/metrics.md`. This notice is not legal advice.

## Plugin package paths

The plugin places the listed skills under `skills/`, Copilot and Claude agent definitions under `com.github.copilot/agents/`, and the harness rules under `com.github.copilot/rules/`. Plugin runtime guidance and paths have been adapted.
