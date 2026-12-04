---
description: Current knowledge-base adapter, configuration and result contract.
---
# Knowledge-base connection

This reference is the replaceable adapter. The current backend is the existing local HVEChannel CLI, not an HTTP endpoint. Change this reference when the backend or transport changes; verify its commands and output contract before using a replacement. Do not infer a future API.

## Configuration

Use `HVECHAN_ROOT`, an absolute path to the existing HVEChannel checkout, or the user's explicit checkout path for this invocation. If both are supplied and differ, ask which to use. Check that the selected directory and its `pyproject.toml` exist and `uv` is available.

For the commands below, set `HVECHAN_ROOT` in the command environment to the resolved path. Do not persist it to shared settings or change the project's working directory.

The backend needs its own preinstalled dependencies and an existing local index. These are optional prerequisites for this skill, not dependencies of the harness toolkit.

## Read operations

Run these commands from any working directory. Replace the example query with the user's topic, passed as one literal argument. Prefer an argument-vector execution tool; when using a shell, quote values safely rather than interpolating raw query text into command syntax.

```bash
uv run --offline --no-sync --directory "$HVECHAN_ROOT" hvechan search --json -- "agent evaluation"
uv run --offline --no-sync --directory "$HVECHAN_ROOT" hvechan solutions --json -- "agent evaluation"
```

`--directory` makes HVEChannel load its own configuration and index. `--offline --no-sync` prevents uv from downloading or synchronizing dependencies during a lookup; it does not restrict backend network access. Use only a trusted local backend configuration. Do not run these queries against a remote embedding service without permission.

If dependencies or the index are missing, report the error and request setup by the owner. Do not run `uv sync`, `hvechan index`, ingestion, authentication, or service-start commands as a fallback.

## Result contract

Each successful command emits a JSON array:

* `search`: evidence records with `doc_id`, `kind`, `entity_id`, `channel`, `title`, `url`, `snippet` and ranking fields
* `solutions`: customer-grouped matches with `customer_id`, `customer`, `channels`, `solutions`, `technologies`, `patterns`, `contacts` and `score`; each nested solution includes `id`, `name`, `type`, `url` and `snippet`

Use search snippets and nested solution snippets as evidence, citing their URL or identifier. Omit contacts and customer identities unless necessary and authorized for the requested output. A score is a retrieval rank, not confidence in the claim.

An empty array is a valid no-match result. Nonzero exit status, invalid JSON, a non-array response or malformed records are errors, not no matches. Report stderr diagnostics without secrets and identify the affected operation. Missing fields needed to support or cite a finding are evidence gaps; do not fill them in.

HVEChannel can fall back to keyword-only search when embeddings are unavailable, and its JSON output does not always include that notice. Do not label results as semantically retrieved unless there is separate evidence.
