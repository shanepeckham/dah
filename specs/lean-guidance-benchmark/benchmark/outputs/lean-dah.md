```yaml
---
spec: field-manual-access
doc: prd
status: draft
owner: unassigned
---
```

# PRD: Field Manual Access

## Summary

Enable field technicians to identify equipment and access its current approved manual, including offline. (BR-001, BR-002, CON-001)

## Problem and Users

Technicians spend an average of 20 minutes locating a manual, and 14% of visits require a repeat visit because an incorrect manual or procedure was used. Three out of five jobs have no network connection. (IN-001, IN-002, IN-003)

## Goals and Success Metrics

- **SM-001** (BO-001): Reduce average time from job start to manual open from 20 minutes to 5 minutes by 2027-03-31. Measurement source: job-start and manual-open records; collection source to be confirmed.
- **SM-002** (BO-002): Reduce repeat visits caused by an incorrect manual or procedure from 14% to 5% by 2027-03-31, measured from service-visit records.

## Scope

**MVP:** Equipment identification, current-manual retrieval, offline access, and glove-compatible core controls. (BR-001–BR-005)

**Later:** No BRs are explicitly deferred. Appointment scheduling, dispatch planning, and service billing are out of scope.

## Requirements

- **FR-001** (BR-001): When a technician scans an asset tag or enters a serial number, the service shall identify the equipment.
- **FR-002** (BR-002, CON-001): When a technician requests a manual without a network connection, the service shall provide the current approved manual for the identified equipment.
- **FR-003** (BR-003, CON-001): When a manual revision is known to be superseded, the service shall prevent its use.
- **FR-004** (BR-003, CON-001): When the service cannot establish a manual’s revision currency, the service shall identify its currency as unverified and prevent its use.
- **US-001** (BR-001, BR-002): As a field technician, I want to identify equipment and access its current approved manual, so that I can perform the job using the correct instructions.
- **US-002** (BR-004): As a field technician wearing gloves, I want to complete the core manual-access task, so that I can access instructions at the job site.

## Non-Functional Requirements

- **NFR-001** (BR-004, CON-002): Each core control shall measure **at least 15 mm by 15 mm**, verified by physical measurement.
- **NFR-002** (BR-005, IN-007): Locally cached manual-open time shall be **less than 2 seconds at p95**, verified by timed manual-open tests.

## Acceptance Criteria

- **AC-001** (FR-001): Given equipment with a scannable tag, when the technician scans it, then the service identifies that equipment.
- **AC-002** (FR-001): Given equipment identified by serial number, when the technician enters its serial number, then the service identifies that equipment.
- **AC-003** (FR-002): Given identified equipment, no network connection, and a locally available manual confirmed as current and approved, when the technician requests the manual, then the service opens that manual.
- **AC-004** (FR-003): Given a manual known to be superseded, when the technician attempts to open it for use, then the service prevents its use.
- **AC-005** (FR-004): Given a manual whose currency cannot be established, when the technician requests it, then the service identifies its currency as unverified and prevents its use.
- **AC-006** (US-001): Given identifiable equipment and its current approved manual, when the technician identifies the equipment and requests the manual, then the service opens that manual.
- **AC-007** (US-002): Given a technician wearing work gloves and equipment with an available current approved manual, when the technician completes the core manual-access task, then the service opens the manual.

## Risks and Dependencies

- **RSK-001** (IN-003, IN-004): Offline content may become stale. Mitigation: show unverified currency and prevent use when currency cannot be established.
- The service depends on an authoritative source of approved revisions and on asset tags or serial numbers being available at the point of service. (IN-004, IN-006)

## Open Questions

- **Q-001** (IN-003, IN-004): How quickly are approved revision changes published? Owner: approved-revision source-system owner.
- **Q-002** (BR-002, BR-003, CON-001): How can currency be established offline, and what happens when it cannot? Owner: product and safety owners.
- **Q-003** (BO-001): What source will provide job-start and manual-open timestamps? Owner: product owner.

## Decisions

- No decisions are recorded as agreed. The unverified-currency behavior in FR-004 is proposed pending Q-002.

## Simulation Trace and Evidence Gaps

**Simulated; partial.** Covered both business outcomes, BR-001–BR-005, both constraints, MVP scope, acceptance criteria, and the offline-currency risk.

The synthetic inputs and BRD were supplied inline; the matching PRD template was observed in the workspace. No files were written. `dah eval` and the `dah-rpi` handoff were not executed; readiness and gate results are therefore unverified. No profile or host-binding evidence was supplied. Offline currency cannot be verified from the supplied material.
