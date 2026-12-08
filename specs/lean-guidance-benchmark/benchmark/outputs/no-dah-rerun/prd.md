# PRD: Field Manual Access

## Problem and objectives

Technicians spend an average of 20 minutes per job locating the correct manual, and 14% of visits require a repeat visit because an incorrect manual or procedure was used. Three out of five jobs occur without network connectivity.

By 2027-03-31:

- Reduce average time from job start to manual open to **5 minutes**, from 20 minutes.
- Reduce repeat visits caused by an incorrect manual or procedure to **5%**, from 14%, using service-visit records.

## Users and scope

**User:** Field technicians using rugged tablets, often while wearing gloves.

**In scope:** Equipment identification, current-manual retrieval, offline access, and glove-compatible core controls.

**Out of scope:** Appointment scheduling, dispatch planning, and service billing.

## Product requirements

| ID | Requirement | Acceptance criteria |
|---|---|---|
| PR-001 | Identify equipment by scanning an asset tag or entering its serial number. | A valid tag scan or serial number identifies the matching equipment. An unknown identifier produces a clear error without opening a manual. |
| PR-002 | Retrieve the approved manual for identified equipment. | The opened manual matches the identified equipment and its approved revision. The manual’s identity and revision are visible. |
| PR-003 | Support offline manual access. | Without a network connection, a technician can identify equipment and open its locally cached manual **when its current approved status can be established**. Otherwise, the service does not present it as current and explains that access cannot be verified. |
| PR-004 | Prevent use of superseded revisions. | When a revision is known to be superseded, the service does not open it for use; it directs the technician to the current approved revision when available. |
| PR-005 | Support glove use. | Every core control for identification and manual opening has a physical touch target of at least 15 mm × 15 mm on supported tablets. A technician wearing work gloves can complete the core task. |
| PR-006 | Open cached manuals promptly. | Locally cached manual open time is under 2 seconds at p95 on supported tablets. |

## Offline safety dependency

A disconnected device cannot inherently know whether a new revision has been approved since its last update. The revision-system owner must confirm publication timing, and the safety owner must define how offline currency is established and how long that evidence remains valid. Until then, offline access cannot be accepted as meeting the current-revision requirement.

## Measurement and validation

- Measure job-start-to-manual-open time across service jobs and compare the average with the 5-minute objective.
- Measure the percentage of service visits requiring a repeat because an incorrect manual or procedure was used.
- Test cached-manual open time from the open action to the manual being displayed; report p95, sample size, tablet models, and test conditions.
- Test tag and serial identification, unknown identifiers, offline verified and unverifiable content, superseded revisions, and glove-operated controls.

## Assumptions and open decisions

- Asset tags or serial numbers are available at the point of service.
- Confirm how quickly approved revision changes are published.
- Define offline currency verification, cache preparation, supported tablet models, and the measurement population and reporting owner.
