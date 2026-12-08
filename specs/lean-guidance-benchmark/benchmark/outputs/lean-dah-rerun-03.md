---
spec: prd-guidance-benchmark
doc: prd
status: draft
owner:
---

# PRD: Field manual access

## Summary

Provide field technicians with access to the current approved equipment manual, including when working offline.

## Problem and Users

Field technicians spend an average of 20 minutes per job locating the correct manual, and 14% of visits require a repeat visit because an incorrect manual or procedure was used (IN-001, IN-002). Three out of five jobs have no network connection; technicians must use current approved revisions and work on tablets while wearing gloves (IN-003, IN-004, IN-005).

## Goals and Success Metrics

- SM-001 (BO-001): Reduce average time from job start to opening the correct manual from 20 minutes to ≤ 5 minutes by 2027-03-31, measured from job start to manual open.
- SM-002 (BO-002): Reduce visits requiring a repeat visit because an incorrect manual or procedure was used from 14% to ≤ 5% by 2027-03-31, measured from service-visit records.

## Scope

**MVP:** Equipment identification, current-manual retrieval, offline access, and glove-compatible core controls (BR-001, BR-002, BR-003, BR-004, BR-005).

**Later:** No business requirements are identified for deferral. Appointment scheduling, dispatch planning, and service billing are out of scope.

## Requirements

- FR-001 (BR-001): When a technician scans an equipment asset tag, the manual-access service shall identify the equipment.
- FR-002 (BR-001): When a technician enters an equipment serial number, the manual-access service shall identify the equipment.
- FR-003 (BR-002): When a technician requests a manual for identified equipment without a network connection, the manual-access service shall provide the current approved manual.
- FR-004 (BR-003): When a technician attempts to use an outdated manual revision, the manual-access service shall prevent its use.
- FR-005 (BR-003, RSK-001): When the manual-access service cannot establish that a manual is current, the manual-access service shall not present it as current or allow its use.
- FR-006 (BR-004): The manual-access service shall allow technicians wearing work gloves to complete the core manual-access task.
- FR-007 (BR-005): When a technician opens a locally cached manual, the manual-access service shall open the manual.

- US-001 (BR-001): As a field technician, I want to identify equipment by tag or serial number, so that I can find its manual.
- US-002 (BR-002, BR-003): As a field technician, I want to access the current approved manual offline, so that I can use the correct procedure at a job.
- US-003 (BR-004): As a field technician, I want to complete the core manual-access task while wearing gloves, so that I can access the manual during field work.

## Non-Functional Requirements

- NFR-001 (BR-005, IN-007): Locally cached manual opening time shall be < 2 seconds at p95, measured from open request to manual open.
- NFR-002 (BR-004, CON-002): Each core control shall be ≥ 15 mm wide and ≥ 15 mm high, verified by measuring the controls.

## Acceptance Criteria

- AC-001 (FR-001): Given equipment with a scannable asset tag, when a technician scans the tag, then the service identifies the equipment.
- AC-002 (FR-002): Given equipment with a serial number, when a technician enters the serial number, then the service identifies the equipment.
- AC-003 (FR-003): Given identified equipment and its current approved manual available offline, when a technician requests the manual without a network connection, then the service provides that manual.
- AC-004 (FR-004): Given a manual revision known to be outdated, when a technician attempts to use it, then the service prevents its use.
- AC-005 (FR-005): Given a manual whose currency cannot be established, when a technician requests it, then the service does not present it as current or allow its use.
- AC-006 (FR-006, NFR-002): Given a technician wearing work gloves, when the technician completes the core manual-access task, then the task is completed and each core control is at least 15 mm wide and 15 mm high.
- AC-007 (FR-007, NFR-001): Given locally cached manuals, when manual-opening times are measured, then the p95 opening time is less than 2 seconds.
- AC-008 (US-001): Given equipment with a scannable tag or serial number, when a technician scans the tag or enters the serial number, then the service identifies the equipment.
- AC-009 (US-002): Given identified equipment and its current approved manual available offline, when a technician requests it without a network connection, then the service provides the current approved manual.
- AC-010 (US-003): Given a technician wearing work gloves, when the technician performs the core manual-access task, then the task is completed.

## Risks and Dependencies

- RSK-001: Offline content may become stale. Mitigation: make revision currency clear and prevent use when currency cannot be established.
- The service depends on approved manual revision information and on asset tags or serial numbers being available at the point of service (IN-004, ASM-001). Revision publication timing remains open (Q-001).

## Open Questions

- Q-001: How quickly are approved manual revision changes published? Owner: owner of the source system for approved manual revisions.
- Q-002 (BR-002, BR-003, RSK-001): How will the service establish that a manual remains current while offline? Owner: product owner.

## Decisions

None.
