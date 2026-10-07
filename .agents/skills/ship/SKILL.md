---
name: ship
description: Commit and open pull requests with trace trailers and passing checks. Use when a task or loop is ready to commit or publish.
license: MIT
---
# Ship

1. Check: run the project tests and `python3 -m dah check` (add `--strict` before review). Fix failures; never bypass hooks.
2. Commit one task at a time with Conventional Commits:

   ```text
   feat(scope): imperative summary under 72 characters

   - optional, at most 3 short bullets

   Refs: <slug>/T-003, <slug>/FR-002
   ```

   Types: feat, fix, refactor, perf, test, docs, build, ci, chore. Add any co-author trailer your host requires.
3. Branch per spec or task (`<slug>/<topic>`); keep diffs small.
4. Pull request: fill `.github/pull_request_template.md`, link `specs/<slug>/`, paste the `python3 -m dah eval` and `python3 -m dah trace <slug>` summaries, and list what needs human review.
5. Never push, merge, or publish unless the user asks. Never commit secrets or `.eval/` files.
