---
name: dah-ship
description: Commit and open pull requests with trace trailers and passing checks. Use when a task or loop is ready to commit or publish.
license: MIT
---
# Ship

Goal: small, passing, traceable commits and pull requests.

1. Check: run the project tests and `python3 -m dah check` (add `--strict` before review). Fix failures; never bypass hooks.
2. Branch per spec or task (`<slug>/<topic>`, or `<topic>` outside a spec); keep diffs small.
3. Commit one task at a time with Conventional Commits:

   ```text
   feat(scope): imperative summary under 72 characters

   - optional body: why, when the diff does not show it

   Refs: <slug>/T-003, <slug>/FR-002
   ```

   GitHub truncates a longer subject when it becomes a pull request title. Types: feat, fix, refactor, perf, test, docs, build, ci, chore. Add any co-author trailer your host requires.
4. Pull request (when asked): fill `.github/pull_request_template.md`, link `specs/<slug>/`, paste the `python3 -m dah eval` and `python3 -m dah trace <slug>` summaries, and list what needs human review.

## Done and stop
- Done: checks pass and each spec commit carries `Refs:` trailers.
- Stop when a check fails for a reason outside the task and report it; never work around it. Never commit `.eval/` files.

## Plugin runtime

Use the Disciplined AI Harness plugin rules when this skill refers to `AGENTS.md`. Run `python3 -m dah` commands through the `dah_run` MCP tool with the same arguments and the absolute project workspace. See the plugin README for direct CLI use.
