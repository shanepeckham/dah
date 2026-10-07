# Hosts

One canonical core (`AGENTS.md`, `.agents/skills/`, `dah/`) plus thin per-host files. Host behavior was taken from official documentation retrieved 2026-10-06; the hook and MCP commands were executed locally with recorded payload shapes, not inside every live host.

| Host | Instructions | Skills | Agents | Real-time hook | MCP |
|---|---|---|---|---|---|
| Copilot in VS Code | `AGENTS.md` | `.agents/skills` | `.github/agents` | `.github/hooks/dah.json` (Local hooks are Preview) | `.vscode/mcp.json`, `.mcp.json` |
| Copilot CLI | `AGENTS.md` | `.agents/skills` | `.github/agents` | `.github/hooks/dah.json`; also reads `.claude/settings.json` | `.mcp.json` |
| Copilot cloud agent | `AGENTS.md` | `.agents/skills` | `.github/agents` | `.github/hooks/dah.json` from the default branch | repository settings (copy the `.mcp.json` entry) |
| Claude Code | `CLAUDE.md` imports `AGENTS.md` | `AGENTS.md` skill index, or `install --claude-skills` | `.claude/agents` | `.claude/settings.json` (`Edit\|Write\|MultiEdit`) | `.mcp.json` |
| Codex | `AGENTS.md` | `.agents/skills` | - | `.codex/hooks.json` (`apply_patch\|Edit\|Write`) | `.codex/config.toml` |
| Gemini CLI | `AGENTS.md` via `context.fileName` | `.agents/skills` | - | `.gemini/settings.json` `AfterTool` (`write_file\|replace`) | `.gemini/settings.json` |
| Cursor | `AGENTS.md` | `.agents/skills` | `.claude/agents` (compatibility) | `.cursor/hooks.json` `postToolUse` | `.cursor/mcp.json` |

## How the hook works

Every hook runs `cd "$(git rev-parse --show-toplevel 2>/dev/null || pwd)" && python3 -m dah hook --host <host>`, so sessions started in a subfolder work. The adapter:

- reads only known path keys (`file_path`, `filePath`, `path`, ...) and patch headers (`*** Update File:`), never file content or tool output;
- resolves the repository by walking up to `dah.json` and evaluates only `specs/<slug>/{inputs,brd,prd}.md`, adding downstream documents (an `inputs.md` edit re-scores the BRD and PRD), at most 3 per event;
- skips identical evaluations (same event, documents, and configuration) for `hook.dedupe_seconds`, so double-firing hosts and re-reads add no noise;
- writes `.eval/<kind>.json` and `history.jsonl` for score deltas, and prints one JSON object: `additionalContext`, `additional_context`, and `hookSpecificOutput.additionalContext` with `--host auto`, or only the named host's field;
- exits 0 silently on anything else. Set `hook.block_on_gate: true` to exit 2 with the scorecard when a gate fails.

Measured locally: no-op 56 ms; scoring a BRD and PRD 114 ms.

## Smoke test per host

1. Open this repository in the host and ask the agent to append a sentence to `specs/example-field-manuals/brd.md`.
2. Ask: "What did the DAH scorecard say?" It should quote a `DAH specs/example-field-manuals/brd.md NN/100` line.
3. If not: confirm `python3` is on PATH; check `.dah/hook.log`; confirm the host trusts project hooks (Codex trusted project, Cursor trusted workspace, VS Code hooks enabled); run `python3 -m dah eval <file>` directly.
4. MCP: list tools and call `dah_status`.

## Known gaps

- A host that rejects unknown output keys: switch that host's command to `--host <name>`.
- VS Code reads Claude-format hooks only when `chat.useClaudeHooks` is on, and then ignores matchers.
- Cursor edit tool names are undocumented, so its hook has no matcher; re-reads are deduplicated.
- Codex hook and MCP launch directories are not documented; the `git rev-parse` prefix covers subfolders.
- Claude Code does not scan `.agents/skills`; the `AGENTS.md` index points to skills, or use `install --claude-skills` (which duplicates skills for hosts that scan both folders).
- Windows: hooks use `sh` (Git Bash). The Copilot file includes a PowerShell variant; elsewhere replace the command with `py -3 -m dah hook --host <host>`.
