---
spec: example-field-manuals
doc: plan
status: review
---
# Plan: Field manuals

## Approach

Build the scan-to-open path first, then revision control, the offline cache, and glove-friendly controls (DEC-002).

## Tasks

- [x] T-001 (FR-001, AC-001, US-001, AC-005): Scanning or searching opens the asset's manual. Files: app/scan.py. Verify: `pytest tests/test_scan.py`.
- [x] T-002 (FR-002, AC-002): Only the current revision is served, dated on every page. Files: app/revisions.py. Verify: `pytest tests/test_revisions.py`.
- [x] T-003 (FR-003, AC-003, NFR-002): Manuals for assigned jobs are cached before the job. Files: app/cache.py. Verify: `pytest tests/test_cache.py`.
- [x] T-004 (FR-004, AC-004, NFR-001): Controls meet the size and open-time targets. Files: app/ui.py. Verify: `pytest tests/test_ui.py`.

## Deferred

None.

## Risks

- RSK-003 (T-003): Cache sync could drain batteries; mitigation: sync only while charging on Wi-Fi.

## Critique

One pass: every FR, US, and NFR is planned; each task has a verify command; vendor APIs stay out of scope (Q-001).
