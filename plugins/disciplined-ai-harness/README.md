---
title: Disciplined AI Harness plugin
description: Install and use the self-contained Copilot plugin.
---

## Requirements

Use Python 3.9 or newer and git. The MCP server and Unix hook require `python3` on PATH; the Windows hook uses `py -3`. Plugin support, hooks, and MCP must be enabled and permitted by your Copilot host and organization.

## Install

In VS Code, choose the Copilot harness, run **Chat: Install Plugin from Source**, and enter this plugin directory's absolute path. Start a new session after installation.

For Copilot CLI:

```bash
copilot plugin install "/absolute/path/to/disciplined-ai-harness"
copilot plugin list
```

Copilot CLI currently warns that direct path installs are deprecated; a marketplace may be required in a future release.

Review the bundled code before installation. Installing a plugin makes its MCP server and hooks available to run.

## Initialize a project

Open the intended project and ask Copilot to initialize it with the plugin's `dah_run` tool. The tool requires the absolute project root and arguments `["init"]`; it creates `dah.json` and adds runtime-state exclusions to `.gitignore`, without copying harness code. Existing configuration is preserved.

Ask the agent to create a spec with `dah_run` arguments `["new", "field-app", "--with", "brd,prd"]`. Each plugin MCP call requires the intended absolute project `workspace`; if more than one project is open, select the correct one explicitly.

## Use the toolkit directly

Run the bundled entry point from the project. Replace the placeholder with the directory containing this README and `plugin.json`.

```bash
cd "/absolute/path/to/project"
python3 "/absolute/path/to/disciplined-ai-harness/dah/plugin_entry.py" init
python3 "/absolute/path/to/disciplined-ai-harness/dah/plugin_entry.py" new field-app --with brd,prd
python3 "/absolute/path/to/disciplined-ai-harness/dah/plugin_entry.py" eval specs/field-app/brd.md
python3 "/absolute/path/to/disciplined-ai-harness/dah/plugin_entry.py" trace field-app --matrix
python3 "/absolute/path/to/disciplined-ai-harness/dah/plugin_entry.py" check --strict
```

`dah_run` supports `init`, `new`, `eval`, `next-id`, `judge-pack`, `trace`, `status`, `check`, and `budget`. Run other toolkit commands directly. Human approval remains a human action.

## Query a local knowledge base

Invoke `dah-knowledge-base` to retrieve evidence and similar solutions. Set `HVECHAN_ROOT` in the agent's environment to the absolute path of an existing HVEChannel checkout, or supply that path in your request:

```text
Use dah-knowledge-base to find evidence and similar solutions for agent evaluation.
```

This optional skill requires `uv`, HVEChannel's preinstalled dependencies and an existing index. It does not install or index anything automatically. The [connection reference](skills/dah-knowledge-base/references/connection.md) owns the current CLI adapter; update the canonical skill reference and regenerate the plugin when changing backends. HVEChannel code, indexes and retrieved data are not bundled.

## Build a slide deck

Invoke `dah-deck` or the **DAH Deck Builder** agent to create or update a `.pptx` from a JSON slide spec:

```text
Use dah-deck to build a five-slide readout from specs/field-app/brd.md.
```

The bundled builder needs `python-pptx` in the Python that runs it (`pip install python-pptx`). It lints text overflow, off-slide shapes, missing notes and terms passed with `--deny`; the fit check is estimated, so still review an exported image or PDF.

## Verify and troubleshoot

In a new Copilot session, confirm the plugin's agents, skills, hooks, and `dah` MCP server are enabled. Edit an initialized project's requirements document and check for a `DAH` scorecard. Host policy or workspace trust may prevent hooks or MCP from running.

Plugin hooks run alongside any workspace hooks. Existing harness hooks deduplicate identical evaluations; disable duplicate integrations if necessary. Check the host's MCP and hook output for startup errors. On Windows, ensure `python3` resolves to Python 3.9 or newer for the MCP server.
