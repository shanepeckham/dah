---
spec: prd-guidance-benchmark
doc: brd
status: draft
---
# BRD: synthetic field manual access

## Business objectives

- BO-001 (IN-001): Reduce average time to locate the correct equipment manual from 20 minutes to 5 minutes by 2027-03-31, measured from job start to manual open.
- BO-002 (IN-002): Reduce repeat visits caused by use of an incorrect manual or procedure from 14% to 5% by 2027-03-31, measured from service-visit records.

## Business requirements

- BR-001 (IN-001, IN-006, BO-001): Field technicians must identify equipment by scanning its asset tag or entering its serial number.
- BR-002 (IN-003, IN-004, BO-002): Field technicians must access the current approved manual when working without a network connection.
- BR-003 (IN-004, BO-002): The service must prevent technicians from using an outdated manual revision.
- BR-004 (IN-005, BO-001): Field technicians must complete the core manual-access task while wearing work gloves.
- BR-005 (IN-007, BO-001): The service must open a locally cached manual in under 2 seconds at p95.

## Constraints

- CON-001 (IN-004): Safety procedures require use of the current approved manual revision.
- CON-002 (IN-005): Core controls must be at least 15 mm by 15 mm.

## Assumptions

- ASM-001 (IN-006): Asset tags and serial numbers are available to technicians at the point of service.

## Risks

- RSK-001 (IN-003, IN-004): Offline content may become stale; the product must make revision currency clear and avoid presenting superseded manuals as current.

## Scope

- In scope: equipment identification, current-manual retrieval, offline access, and glove-compatible core controls.
- Out of scope: appointment scheduling, dispatch planning, and service billing.

## Open questions

- Q-001 (IN-003): The owner of the source system for approved manual revisions must confirm how quickly revision changes are published.
