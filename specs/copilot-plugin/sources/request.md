# Request

On 2026-11-17, the user requested: "create a copilot plugin got this harness".

The user selected the self-contained option: bundle the skills, agents, hooks, MCP and toolkit so the plugin can work across projects without copying the harness into each one.

The user selected auto mode for implementation and review, with the existing unrelated `dah check` failures disclosed.

On 2026-11-19, the user requested a skill to query an existing local HVEChannel knowledge base whose endpoint may change. The supplied operations were `uv run hvechan search "agent evaluation" --json` and `uv run hvechan solutions "agent evaluation" --json`, run from the HVEChannel checkout.
