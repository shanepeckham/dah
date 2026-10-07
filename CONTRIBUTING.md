# Contributing

1. Keep it small. `python3 -m dah budget` must pass: always-on ≤ 900 tokens, agent ≤ 250, SKILL ≤ 1,500, reference ≤ 1,200, template ≤ 600, phase load ≤ 4,500.
2. Standard library only, Python 3.9+. No third-party dependencies.
3. Tests: `python3 -m unittest discover -s tests`. Add a test with every behavior change.
4. IDs are `PREFIX-###`, unique per spec, never renumbered or reused. Get the next one with `python3 -m dah next-id <slug> <PREFIX>`.
5. Commits use Conventional Commits and trace trailers: `Refs: <slug>/T-001, <slug>/FR-002`.
6. Humans approve documents through pull-request review, then run `python3 -m dah approve <file> --by "<name>"`. Agents never approve.
7. Do not copy third-party standard text or word lists. Cite sources in `docs/metrics.md`.
8. No secrets, credentials, or customer data in specs, tests, or commits.
9. Run `python3 -m dah check` before opening a pull request.
