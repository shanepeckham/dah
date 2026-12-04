# Log: Copilot Plugin

<!-- One entry per task, newest last:
## YYYY-MM-DD T-001
- Change: ... Checks: `<test>` failed first, then passed; `<command>` passed. Deviation: none or DEC-...
-->

## 2026-11-17 T-001

* Change: Added project initialization, bundled templates, strict configuration validation, and plugin budget measurements.
* Checks: `python -m unittest tests.test_plugin.PluginProjectTests` and the full suite passed. Project-path validation tests failed before the guards were added. Initial red evidence for the other scaffolding tests was not retained.
* Deviation: Not committed or ticked because the unrelated repository gate fails (RSK-007).

## 2026-11-17 T-002

* Change: Added project-scoped plugin MCP and hook execution, rejecting nested projects and linked documents outside the selected project.
* Checks: Nested-project, linked-spec, output-link, and cache-link tests failed before the guards and passed afterward; the full suite passed.
* Deviation: Not committed or ticked because of RSK-007.

## 2026-11-17 T-003

* Change: Generated an allowlisted plugin with the current harness components and host-specific rule formats (DEC-004).
* Checks: Package parity and drift tests passed. The CLI rule-format test failed before generation and passed afterward. An isolated Copilot CLI installed the final plugin from a path with spaces and discovered its skills, MCP server, and enabled rule.
* Deviation: VS Code and interactive execution remain unverified (RSK-004). Independent review dispatch was rejected (RSK-008); not committed or ticked because of RSK-007.

## 2026-11-17 T-004

* Change: Documented plugin installation and usage in the package, root README, and host guide.
* Checks: A Copilot-installed package initialized a project, created a spec, and evaluated its BRD through the bundled MCP and hook with spaces in both paths. Initial red evidence for the workflow test was not retained.
* Deviation: Not committed or ticked because of RSK-007.

## 2026-11-17 RSK-007

* Change: With user approval, moved unrelated untracked specs out of the active specs directory without changing their contents.
* Checks: `python -m dah check --strict`, `python -m dah check`, the test suite, plugin parity, and strict plugin trace passed.
* Deviation: The independent review and behavior gate remain outstanding (RSK-008).

## 2026-11-19 T-005

* Change: Added `dah-knowledge-base` and a replaceable HVEChannel connection reference; regenerated the plugin and documented optional setup. The checkout is supplied through invocation-local `HVECHAN_ROOT` or the user's explicit path.
* Checks: Live search and solutions commands returned JSON arrays with source pointers; only aggregate validation results were displayed. The skill-roster conformance test failed before its expected roster was updated; the full test suite, requirement scorecards, strict repository gate, strict trace and package parity then passed.
* Review: Direct inspection covered query argument handling, missing configuration, partial failures, empty results, source attribution and backend replacement. This is not independent static or model-behavior evidence.
* Deviation: Independent static review and behavior validation remain deferred; rerun them against the canonical skill and connection reference when available. Not committed or ticked.
