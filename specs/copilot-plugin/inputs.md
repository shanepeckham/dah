---
spec: copilot-plugin
doc: inputs
status: draft
---
# Inputs: Copilot Plugin

## Sources

* SRC-001: User requests and choices, 2026-11-17 and 2026-11-19; `sources/request.md`.
* SRC-002: Existing harness documentation, read 2026-11-17; `README.md` and `docs/hosts.md`.
* SRC-003: Existing toolkit implementation, read 2026-11-17; `dah/mcp.py` and `dah/launch.py`.
* SRC-004: Harness guardrails, read 2026-11-17; `AGENTS.md`.

## Inputs

* IN-001 [assumed] (SRC-001): The user wants a Copilot plugin for this harness.
* IN-002 [assumed] (SRC-001): The user chose a self-contained plugin that bundles the skills, agents, hooks, MCP and toolkit.
* IN-003 [assumed] (SRC-001): The plugin should work across projects without copying the harness into each project.
* IN-004 [validated] (SRC-002): The harness supports Copilot in VS Code and Copilot CLI.
* IN-005 [validated] (SRC-002): The harness uses project-local specs and evaluates requirements documents after edits.
* IN-006 [validated] (SRC-003): The harness provides MCP tools for evaluation, traceability, identifiers, judging and status.
* IN-007 [validated] (SRC-002): The existing harness requires Python 3.9 or newer and git.
* IN-008 [validated] (SRC-004): The harness excludes secrets and unnecessary personal data from committed artifacts.
* IN-009 [assumed] (SRC-001): The user wants a skill to query an existing local knowledge base.
* IN-010 [assumed] (SRC-001): The supplied CLI operations are HVEChannel search and solutions with JSON output.
* IN-011 [assumed] (SRC-001): The knowledge-base endpoint may change in the future.
