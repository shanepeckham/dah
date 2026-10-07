---
spec: example-field-manuals
doc: prd
status: review
owner: Product owner
---
# PRD: Field manuals app

## Summary

A phone app opens the current manual for an asset from its tag, works offline for assigned jobs, and suits gloved hands.

## Problem and Users

Field technicians (primary) waste time finding manuals and risk using old revisions (BR-001, BR-002). Safety officers (secondary) need proof that the current revision was shown (CON-001).

## Goals and Success Metrics

- SM-001 (BO-001): Median time to open the right manual falls from 20 minutes to 2 minutes per job by 2027-03-31, measured by app telemetry.
- SM-002 (BO-002): Repeat visits citing wrong or missing manuals fall from 14% to 4% by 2027-03-31, measured from service desk tickets.

## Scope

MVP: scan to open, current revision only, offline cache for assigned jobs, glove-friendly controls.
Later: vendor manual APIs (Q-001).

## Requirements

- FR-001 (BR-001): When a technician scans an asset tag, the app shall open the current manual for that asset.
- FR-002 (BR-002, CON-001): The app shall show only the current revision and display its revision date on every page.
- FR-003 (BR-003): The app shall cache the manuals for each assigned job on the phone before the job starts.
- FR-004 (BR-004, DEC-002): The app shall provide scan and search controls of at least 15 mm by 15 mm so technicians wearing gloves can find a manual.
- US-001 (BR-001, RSK-001): As a technician, I want to search manuals by asset ID, so that a damaged tag does not stop the job.

## Non-Functional Requirements

- NFR-001 (BR-001, DEC-002): A cached manual opens in at most 2 seconds at p95 on supported phones, measured by synthetic tests.
- NFR-002 (BR-003, DEC-002): Cached manuals for 5 jobs fit in under 500 MB, verified by a weekly storage report.

## Acceptance Criteria

- AC-001 (FR-001): Given a cached asset, when the technician scans its tag, then the current manual opens.
- AC-002 (FR-002): Given a manual with a newer revision, when the technician opens it, then only the newer revision and its date are shown.
- AC-003 (FR-003): Given a job assigned for tomorrow, when the phone has signal tonight, then the job's manuals are cached before the job starts.
- AC-004 (FR-004): Given a technician wearing work gloves, when they tap scan or search, then the control responds on the first tap.
- AC-005 (US-001): Given a damaged tag, when the technician searches by asset ID, then the matching manual opens.

## Risks and Dependencies

- RSK-002 (FR-003): Phones with little free storage; mitigation: cache only the next two jobs.

## Open Questions

- Q-002 (FR-003): Which fleet phones have less than 2 GB free storage? Owner: IT asset manager.

## Decisions

- DEC-002 (BR-003, BR-004): Targets of 15 mm controls, 2 seconds to open a cached manual, and a 500 MB cache for 5 jobs agreed by product owner Mei Tan on 2026-09-02.
