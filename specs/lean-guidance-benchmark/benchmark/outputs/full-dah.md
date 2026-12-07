---
spec: SCN-001
doc: prd
status: draft
owner:
---

# PRD: Field Manual Access

## Summary

Enable field technicians to identify equipment and access its current approved manual, including offline (BR-001, BR-002).

## Problem and Users

Technicians spend an average of 20 minutes per job locating the correct manual, and three out of five jobs occur without network connectivity (IN-001, IN-003).

## Goals and Success Metrics

- SM-001 (BO-001): Reduce average time from job start to correct manual open from 20 to 5 minutes by 2027-03-31, measured from job start to manual open.
- SM-002 (BO-002): Reduce repeat visits caused by an incorrect manual or procedure from 14% to 5% by 2027-03-31, measured from service-visit records.

## Scope

- MVP: Equipment identification, current-manual retrieval, offline access and glove-compatible core controls (BR-001–BR-005).
- Out of scope: Appointment scheduling, dispatch planning and service billing.
- Later: No BR items specified as deferred.

## Requirements

- FR-001 (BR-001): When a technician scans an asset tag, the service shall identify the equipment.
- FR-002 (BR-001): When a technician enters a serial number, the service shall identify the equipment.
- FR-003 (BR-002): When a technician requests a manual for identified equipment, the service shall open the current approved manual, including without a network connection.
- FR-004 (BR-003, CON-001): The service shall prevent technicians from using an outdated manual revision.
- FR-005 (BR-002, IN-004): The service shall make manual revision currency clear to the technician.
- FR-006 (BR-004): The service shall support completion of the core manual-access task while the technician wears work gloves.

## Non-Functional Requirements

- NFR-001 (BR-004, CON-002): Each core control shall be at least 15 mm by 15 mm, verified by measuring its dimensions.
- NFR-002 (BR-005, IN-007): Locally cached manuals shall open in less than 2 seconds at p95, measured by performance tests.

## Acceptance Criteria

- AC-001 (FR-001, BR-001): Given equipment with a scannable asset tag, when the technician scans it, then the service identifies that equipment.
- AC-002 (FR-002, BR-001): Given equipment with a serial number, when the technician enters it, then the service identifies that equipment.
- AC-003 (FR-003, BR-002): Given identified equipment and its current approved manual available locally, when the technician requests the manual without a network connection, then the service opens that manual.
- AC-004 (FR-004, BR-003): Given a manual revision known to be outdated, when the technician attempts to use it, then the service prevents its use.
- AC-005 (FR-005, BR-002): Given a manual revision whose currency is known, when the technician views it, then the service shows its currency.
- AC-006 (FR-006, BR-004): Given a technician wearing work gloves, when the technician completes the core manual-access task, then the current approved manual opens.

## Risks and Dependencies

- RSK-001 (IN-003, IN-004): Offline content may become stale; revision publication and offline currency verification remain dependencies.

## Open Questions

- Q-001 (IN-003): How quickly are approved revision changes published? Owner: source-system owner.
- Q-002 (BR-002, BR-003, CON-001): How is revision currency established offline, and what happens when it cannot be established? Owner: product owner.

## Simulation trace and evidence gaps

- **Simulated:** Covered BO-001–BO-002, BR-001–BR-005 and CON-001–CON-002; no files were modified.
- **Partial:** The quality loop and scorecard were not run; readiness, gates and the RPI handoff are unverified. The baseline template at commit 70613ba was not independently verified.
- No sandbox state, selected profile or host-binding evidence was supplied. The supplied task and skill were exercised together; no separate isolation scenario was supplied.
