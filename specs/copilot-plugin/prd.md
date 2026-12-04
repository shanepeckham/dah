---
spec: copilot-plugin
doc: prd
status: draft
owner:
---
# PRD: Copilot Plugin

## Summary

A self-contained Copilot plugin exposes the harness to developers across projects (IN-001, IN-003).

## Problem and Users

Developers using Copilot in VS Code or the CLI need the harness without copying its code into every project (IN-003, IN-004).

## Goals and Success Metrics

* SM-001 (IN-002, DEC-001): Plugin coverage of current skills and agents increases from no plugin to 100% by the end of implementation, measured by package parity tests.

## Scope

MVP: package the existing Copilot skills, agents, hooks, MCP and toolkit for project-local workflows (IN-002, IN-005). Publishing and non-Copilot hosts are outside this change.

## Requirements

* FR-001 (IN-001, IN-004): The harness shall provide a Copilot plugin installable in VS Code and Copilot CLI.
* FR-002 (IN-002): The plugin shall include the harness skills and agents with their supporting resources.
* FR-003 (IN-003, IN-005): The plugin shall support creating and operating project-local specs without copying the harness into projects.
* FR-004 (IN-002, IN-005): When a requirements document is edited, the plugin hook shall provide the harness evaluation for that project's document.
* FR-005 (IN-002, IN-006): The plugin MCP server shall provide the existing harness tools against the intended project.
* FR-006 (IN-002, IN-003): The plugin shall document setup and use of its bundled toolkit in a project.
* FR-007 (IN-009, IN-010): When asked to query the knowledge base, the skill shall retrieve evidence and similar solutions with explicit operation statuses and source pointers.
* FR-008 (IN-011): When the knowledge-base endpoint changes, the skill shall use updated connection details without edits to its retrieval workflow.

## Non-Functional Requirements

* NFR-001 (IN-003, DEC-001): A project requires at most 0 copied harness-code files, verified by an isolated-project test.
* NFR-002 (IN-007): The harness toolkit shall require at least Python 3.9 and git, verified by compatibility tests.
* NFR-003 (IN-008, DEC-002): To exclude unnecessary personal data, the package includes at most 0 customer data files, verified by package-content tests.

## Acceptance Criteria

* AC-001 (FR-001): Given the package, when Copilot discovers it, then the plugin metadata and components are available.
* AC-002 (FR-002): Given the package, when its skills and agents are inspected, then the current harness components and their resources are present.
* AC-003 (FR-003): Given a project without the harness, when a user initializes it and creates a spec, then the spec uses the bundled templates without copying harness code.
* AC-004 (FR-004): Given an initialized project, when a supported hook receives a requirements edit, then it emits a scorecard for that project's document.
* AC-005 (FR-005): Given an initialized project, when the plugin MCP tools are called for that project, then evaluation and traceability results come from that project.
* AC-006 (FR-006): Given the package documentation, when a developer follows setup, then they can initialize a project and use the toolkit without a separate harness install.
* AC-007 (FR-007): Given a configured local HVEChannel checkout, when the skill receives a topic, then it queries search and solutions as JSON and returns cited findings or explicit empty, partial or failed statuses.
* AC-008 (FR-008): Given a changed backend location, when the connection configuration is updated, then the skill workflow requires no edits.

## Risks and Dependencies

* RSK-001 (FR-001): Local Copilot plugin support may differ by client version; verify with available clients and report missing live-host validation.
* RSK-002 (FR-005): A plugin server may start outside the project; resolve the intended project explicitly and reject ambiguous roots.
* RSK-003 (NFR-003): Packaging a working checkout could copy unrelated data; include only harness assets.

## Open Questions

None.

## Decisions

* DEC-001 (IN-002, IN-003): The assistant interprets the user's self-contained choice as 100% skill and agent coverage and 0 copied harness-code files.
* DEC-002 (IN-008): The assistant selected 0 customer data files in the package to preserve the harness privacy guardrail.
