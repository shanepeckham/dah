---
spec: copilot-plugin
doc: research
status: draft
---
# Research: Copilot Plugin

## Questions

* How can both Copilot hosts discover all bundled components (FR-001, FR-002)?
* How can one installed package safely operate on separate projects (FR-003, FR-004, FR-005, NFR-001)?
* How can the package remain reproducible and exclude unrelated data (NFR-003)?
* What can be verified without a live Copilot CLI (FR-006, RSK-001)?

## Findings

* F-001 [✅] (FR-001, FR-002): Agent Plugins 1.0 uses root `plugin.json`, `skills/`, and `mcp.json`; Copilot agents and hooks live under `com.github.copilot/`. Evidence: [GitHub plugin creation](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/plugins-creating) and [VS Code plugin reference](https://raw.githubusercontent.com/microsoft/vscode-docs/main/docs/agents/reference/agent-plugin-reference.md), retrieved 2026-11-17. Implication: use the documented component locations.
* F-002 [✅] (FR-001): Both hosts support the standard and legacy Copilot formats; the legacy format permits configurable paths. Evidence: GitHub plugin creation and VS Code plugin reference, retrieved 2026-11-17. Implication: a dedicated legacy package is a viable alternative, but its skills and MCP are less portable.
* F-003 [✅] (FR-002, FR-003): Existing agents and skills reference workspace-local harness paths and `python3 -m dah`. Evidence: `.github/agents/`, `.agents/skills/`, and `AGENTS.md`. Implication: packaged instructions must resolve the plugin runtime rather than assume copied files.
* F-004 [✅] (FR-003): `dah.tools#new_spec` looks for templates in the project and has no BRD or PRD fallback. Implication: a plugin-only project must obtain complete templates from the package or fail explicitly.
* F-005 [✅] (FR-005): `dah.mcp#main` binds its root to `DAH_ROOT` or the startup directory; portable plugin MCP starts in the package by default. Evidence: [portable MCP configuration](https://agent-plugins.org/plugin-authors/mcp-servers), retrieved 2026-11-17. Implication: resolve and validate the intended project explicitly instead of treating the package as the project.
* F-006 [✅] (FR-005): MCP roots are advertised only by supporting clients and can contain multiple roots. Evidence: [MCP roots](https://modelcontextprotocol.io/specification/2025-11-25/client/roots), retrieved 2026-11-17. Implication: do not assume one root or silently select an ambiguous project.
* F-007 [✅] (FR-004): `dah.hook#locate` discovers an edited document's project through `dah.json`, while `dah.launch#BOOTSTRAP` requires the toolkit in that project. Implication: the plugin hook must load its own toolkit and resolve the edit separately.
* F-008 [✅] (NFR-003): A source checkout can contain unrelated project material. Implication: copy an explicit allowlist into a dedicated package rather than install the checkout root.
* F-009 [✅] (FR-003): `dah.budget#measure` reports missing phase files without treating them as violations. Implication: plugin checks must not present absent harness files as a successful budget measurement.
* F-010 [✅] (FR-001, FR-006): Python 3.9.6 and git are available; Copilot CLI was absent from PATH. A checksum-verified Copilot CLI 1.0.113 was run from session storage with an isolated configuration and installed the package. Implication: CLI installation and component discovery can be checked without changing the user's configuration; VS Code and interactive execution remain unverified.
* F-011 [✅] (FR-004): Plugin hooks run alongside workspace hooks. Evidence: VS Code plugin reference, retrieved 2026-11-17; `dah.hook#acquire`. Implication: preserve deduplication and document duplicate installations.
* F-012 [✅] (FR-002): The isolated CLI discovered plugin skills and MCP but ignored `.instructions.md` rules; it discovered an enabled `.mdc` rule with `alwaysApply: true`. Evidence: CLI `instruction list --json` before and after the change; [Copilot CLI issue 5440](https://github.com/github/copilot-cli/issues/5440). Implication: generate both host rule formats from one canonical source.
* F-013 [✅] (FR-007, FR-008): The supplied local HVEChannel CLI exposes search and solutions with JSON arrays and resolves its index from the checkout. Evidence: command help and `HVEChannel/src/hvechan/discovery/cli.py#register`, inspected 2026-11-19. Implication: use a configurable checkout path and isolate the current CLI contract in a skill reference rather than invent a future HTTP API.

## Options

| Option | Pros | Cons | Evidence | Pick |
|---|---|---|---|---|
| Dedicated Agent Plugins 1.0 package | Both requested clients document it; portable skills and MCP; fixed layout | Requires adapting paths and generating the package | F-001, F-003–F-005 | Yes |
| Dedicated legacy Copilot package | Configurable component paths; both requested clients document it | Copilot-specific; project-root and runtime issues remain | F-002–F-005 | No |
| Existing project installer | Already provides current integrations | Copies harness code into each project | `dah.install`; NFR-001 | No |

## Decisions

* DEC-003 (FR-001, F-001, F-002): The assistant selected the documented Agent Plugins 1.0 package format because it preserves the requested self-contained architecture and makes the standard components portable.
* DEC-004 (FR-002, F-012): The assistant selected generated `.instructions.md` and `.mdc` rules to preserve the same workflow guidance across the affected Copilot hosts.
* DEC-005 (FR-007, FR-008, F-013): The assistant selected an on-demand skill with a replaceable connection reference and invocation-local `HVECHAN_ROOT`; no new server, wrapper script or always-on rules are needed.

## Ready to plan?

Yes. CLI discovery has been observed; VS Code and interactive host execution remain review limitations (F-010).
