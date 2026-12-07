# Product Requirements Document: Offline Equipment Manual Access

## 1. Purpose

Enable field technicians to identify equipment and access its current approved manual, including when working without a network connection.

## 2. Goals and success measures

| ID | Goal | Measure | Target |
|---|---|---|---|
| BO-001 | Reduce time to locate the correct equipment manual | Average time from job start to manual open | From 20 minutes to 5 minutes by 2027-03-31 |
| BO-002 | Reduce repeat visits caused by an incorrect manual or procedure | Percentage of service visits requiring a repeat visit for this reason, measured from service-visit records | From 14% to 5% by 2027-03-31 |

## 3. Scope

**In scope:** Equipment identification, retrieval of current approved manuals, offline access, and glove-compatible core controls.

**Out of scope:** Appointment scheduling, dispatch planning, and service billing.

## 4. Users and operating context

- Primary users are field technicians using rugged tablets while wearing work gloves.
- Technicians may work without a network connection; 3 out of 5 jobs in the scenario take place offline.
- Asset tags are scannable for 80% of equipment. Technicians can identify the remaining equipment by serial number.
- Asset tags and serial numbers are available to technicians at the point of service.

## 5. Product requirements

### PR-001 — Identify equipment

A technician must be able to identify equipment by scanning its asset tag or entering its serial number.

**Acceptance criteria**
- Given equipment with a scannable asset tag, scanning the tag identifies the equipment.
- Given equipment identified by serial number, entering the serial number identifies the equipment.
- When the provided identifier cannot be matched, the service indicates that identification failed and does not present a manual as belonging to that equipment.

### PR-002 — Retrieve the approved manual

After equipment is identified, the service must provide the manual for that equipment’s current approved revision.

**Acceptance criteria**
- Given identified equipment with a current approved manual available, the service presents that manual and makes its revision identifiable.
- The service does not present a superseded revision as current.

### PR-003 — Provide offline access with revision safeguards

A technician must be able to access a locally available current approved manual without a network connection. The service must make revision currency clear and avoid presenting superseded manuals as current.

**Acceptance criteria**
- Given a locally cached manual whose revision is confirmed current, the technician can open it while offline.
- Given a cached manual known to be superseded, the service prevents it from being used as the current manual.
- When the service cannot establish whether an offline manual is current, it does not label or present that manual as confirmed current.
- The service communicates the manual’s revision and its currency status to the technician.

**Dependency / open question:** The owner of the source system for approved manual revisions must confirm how quickly revision changes are published (Q-001). Until that is known, the product’s ability to establish offline currency cannot be fully validated.

### PR-004 — Support glove use

Technicians must be able to complete the core manual-access task while wearing work gloves.

**Acceptance criteria**
- Core controls used for equipment identification and manual access measure at least 15 mm by 15 mm.
- A technician can complete equipment identification and open the applicable manual using those controls.

### PR-005 — Meet cached manual open-time target

The service must open a locally cached manual in under 2 seconds at p95.

**Acceptance criteria**
- In a test of locally cached manual opens, p95 open time is less than 2 seconds.

## 6. Constraints and assumptions

- Safety procedures require the current approved revision of each equipment manual (CON-001).
- Core controls must be at least 15 mm by 15 mm (CON-002).
- Asset tags and serial numbers are available at the point of service (ASM-001).
- Offline content may become stale; revision currency must be clear and superseded manuals must not be presented as current (RSK-001).

## 7. Requirement coverage trace

| Source | Covered by |
|---|---|
| IN-001, BO-001 | Goals; PR-005 |
| IN-002, BO-002 | Goals |
| IN-003 | Users and operating context; PR-003 |
| IN-004, CON-001 | PR-002, PR-003; constraints |
| IN-005, CON-002 | Users and operating context; PR-004 |
| IN-006, ASM-001 | Users and operating context; PR-001 |
| IN-007 | PR-005 |
| BR-001 | PR-001 |
| BR-002, BR-003, RSK-001 | PR-002, PR-003 |
| BR-004 | PR-004 |
| BR-005 | PR-005 |
| Q-001 | PR-003 dependency / open question |

## Execution trace

- **Scenario:** SCN-001; no-DAH condition; run once.
- **Execution:** Simulated. The PRD text above was generated; no files were written or modified.
- **Evidence gaps:** Q-001 is unresolved: the source-system owner has not confirmed how quickly revision changes are published. Offline currency validation therefore remains dependent on that confirmation.
