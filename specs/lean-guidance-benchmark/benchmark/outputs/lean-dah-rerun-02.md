---
spec: prd-guidance-benchmark
doc: prd
status: draft
owner:
---
# PRD: Field Manual Access

## Summary

Enable field technicians to identify equipment and access its current approved manual, including when working offline.

## Problem and Users

Field technicians spend an average of 20 minutes per job locating the correct manual, and 14% of visits require a repeat visit because an incorrect manual or procedure was used (IN-001, IN-002). They often work without network connectivity and wear gloves while using rugged tablets (IN-003, IN-005).

## Goals and Success Metrics

- SM-001 (BO-001): Reduce average time from job start to opening the correct manual from 20 minutes to ≤5 minutes by 2027-03-31, measured using job-start and manual-open timestamps.
- SM-002 (BO-002): Reduce the proportion of service visits requiring a repeat visit because an incorrect manual or procedure was used from 14% to ≤5% by 2027-03-31, measured from service-visit records.

## Scope

**MVP:** Equipment identification, current-manual retrieval, offline access, and glove-compatible core controls (BR-001, BR-002, BR-003, BR-004).

**Later:** No business requirements are identified for deferral. Appointment scheduling, dispatch planning, and service billing are out of scope.

## Requirements

- FR-001 (BR-001): When a technician scans an equipment asset tag, the manual-access service shall identify the equipment.
- FR-002 (BR-001): When a technician enters an equipment serial number, the manual-access service shall identify the equipment.
- FR-003 (BR-002): When a technician requests a manual for identified equipment without a network connection, the manual-access service shall provide the current approved manual when its currency can be established.
- FR-004 (BR-003): When a manual is known to be outdated or its currency cannot be established, the manual-access service shall prevent the technician from using it.
- FR-005 (BR-004): When a technician wears work gloves, the manual-access service shall allow the technician to complete the core manual-access task.
- FR-006 (BR-005): When a technician opens a locally cached manual, the manual-access service shall open it within the threshold in NFR-001.
- US-001 (BR-001, BR-002): As a field technician, I want to identify equipment and access its current approved manual, so that I can perform the job using the correct information.
- US-002 (BR-004): As a field technician, I want to access manuals while wearing gloves, so that I can use them during field work.

## Non-Functional Requirements

- NFR-001 (BR-005, IN-007): Locally cached manuals shall open in <2 seconds at p95, measured from an open request to the manual being available to read.
- NFR-002 (BR-004, CON-002): Each core control shall be ≥15 mm wide and ≥15 mm high, verified by physical measurement on the tablet.

## Acceptance Criteria

- AC-001 (FR-001): Given equipment with a scannable asset tag, when a technician scans the tag, then the service identifies that equipment.
- AC-002 (FR-002): Given equipment with a serial number, when a technician enters the serial number, then the service identifies that equipment.
- AC-003 (FR-003): Given identified equipment and a locally available manual established as current and approved, when a technician requests the manual without a network connection, then the service provides that manual.
- AC-004 (FR-004): Given a manual known to be outdated, when a technician requests it, then the service prevents its use.
- AC-005 (FR-004): Given a manual whose currency cannot be established, when a technician requests it, then the service prevents its use.
- AC-006 (FR-005): Given a technician wearing work gloves, when the technician completes the core manual-access task, then the technician can identify equipment and access its current approved manual.
- AC-007 (FR-006): Given locally cached manuals, when their open times are measured, then the p95 open time is <2 seconds.
- AC-008 (US-001): Given equipment that can be identified and a current approved manual, when a technician identifies the equipment and requests its manual, then the service provides that manual.
- AC-009 (US-002): Given a technician wearing work gloves and equipment with an available current approved manual, when the technician completes the manual-access task, then the manual is available to read.

## Risks and Dependencies

- RSK-002 (RSK-001, BR-002, BR-003): Offline content may become stale; mitigation: prevent use when currency cannot be established.
- RSK-003 (Q-001, BR-002, BR-003): Offline access depends on knowing whether an approved revision has changed; mitigation: resolve how revision currency is established and communicated.

## Open Questions

- Q-002 (Q-001): How quickly are approved manual revision changes published? Owner: approved-revision source-system owner.
- Q-003 (BR-002, BR-003): How can manual currency be established while offline, and what should technicians do when it cannot be established? Owner: product owner.

## Decisions

None.
