---
spec: copilot-plugin
doc: plan
status: draft
---
# Plan: Copilot Plugin

## Approach

Build a dedicated, reproducible Agent Plugins 1.0 package from an allowlist; keep runtime assets in the package and project data in the selected workspace (F-001, F-003–F-009, DEC-003). Preserve the existing repository installer and host integrations.

## Tasks

* [ ] T-001 (FR-003, AC-003, NFR-001, NFR-002): Initialize a project without copying harness code; create complete specs using bundled templates and make budget checks report missing assets rather than a false pass. Files: `dah/`, `tests/`. Verify: focused initialization, template, budget and Python compatibility tests. Depends: none.
* [ ] T-002 (FR-004, AC-004, FR-005, AC-005): Run the bundled hook and MCP tools against the intended project, rejecting missing or ambiguous project roots. Files: `dah/`, `tests/`. Verify: focused hook and MCP subprocess tests with separate projects and invalid paths. Depends: T-001.
* [ ] T-003 (FR-001, AC-001, FR-002, AC-002, NFR-003): Produce an installable package containing all current Copilot agents, skills, resources, toolkit, hooks and MCP, without unrelated data, and detect package drift. Files: `plugins/`, `dah/`, `tests/`. Verify: component-parity, package-content and isolated copied-package tests; inspect actual Copilot discovery when a client is available. Generate both rule formats from one source (DEC-004). Depends: T-001, T-002.
* [ ] T-004 (FR-006, AC-006): Document installation, project initialization, toolkit use and host limitations; exercise the documented local workflow outside this checkout. Files: `README.md`, `docs/`, `plugins/`, `tests/`. Verify: documented commands against a disposable project and plugin path containing spaces. Depends: T-003.
* [ ] T-005 (FR-002, AC-002, FR-007, AC-007, FR-008, AC-008): Add and bundle a local knowledge-base skill with a configurable connection adapter. Files: `.agents/skills/dah-knowledge-base/`, `plugins/`, `README.md`. Verify: live search and solutions JSON, package parity, budgets and behavior checks for missing configuration, empty results and failures. Depends: T-003.

## Deferred

None. Publishing and non-Copilot hosts remain outside the PRD scope.

## Risks

* RSK-004 (AC-001, F-010): CLI installation and discovery were observed; VS Code and interactive hook and MCP execution remain unverified and must not be reported as passes.
* RSK-005 (AC-004, F-011): Existing and plugin hooks can both fire; preserve deduplication and document the overlap.
* RSK-006 (NFR-003, F-008): Generated copies can drift or include unrelated files; allowlist sources and test parity and package contents.
* RSK-007 (T-001): Resolved: unrelated untracked specs were moved out of the active specs directory with user approval; the repository gate passes.
* RSK-008 (T-003): Independent review dispatch was rejected; the required independent review and behavior gate remain outstanding.

## Critique

One pass checked every FR, AC and NFR, task dependencies, isolated project and package paths, failure behavior, and the simpler legacy format. Added explicit budget validation, drift and data-exclusion checks, duplicate-hook handling, and a live-host limitation; structural tests alone do not prove host discovery.

T-005 critique: a skill and connection reference suffice; avoid a new MCP server or HTTP abstraction. Keep local setup outside retrieval and distinguish command failures from empty arrays.
