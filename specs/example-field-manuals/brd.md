---
spec: example-field-manuals
doc: brd
status: review
owner: Field operations lead
---
# BRD: Field manuals

## Summary

Technicians lose about 20 minutes per job finding manuals and sometimes work from the wrong revision (IN-001, IN-002). The business needs the current manual for any asset within seconds, even without signal.

## Problem

Manuals sit on a shared drive in many revisions (IN-002). Wrong or missing manuals cause 14% of repeat visits (IN-003). Plant rooms often have no mobile signal (IN-004).

## Stakeholders

| Role | Interest | Decides |
|---|---|---|
| Field technicians | Find the right manual on site | Workflow feedback |
| Field operations lead | Fewer repeat visits | Priorities and targets |
| Safety officer | Correct revision before isolation | Safety rules |

## Objectives

- BO-001 (IN-001, DEC-001): Cut the time technicians spend finding a manual from 20 minutes to 2 minutes per job by 2027-03-31.
- BO-002 (IN-003, DEC-001): Cut repeat visits caused by wrong or missing manuals from 14% to 4% by 2027-03-31.

## Scope

In scope: finding, opening, and caching current manuals for assets on technician phones.
Out of scope: vendor manual APIs (IN-008) until a vendor confirms one.

## Requirements

- BR-001 (IN-001, IN-006, BO-001): Technicians must be able to open the manual for an asset from its asset tag.
- BR-002 (IN-002, IN-005, BO-002): Technicians must only see the current manual revision.
- BR-003 (IN-004, BO-001): Technicians must be able to open manuals for their assigned jobs without mobile signal.
- BR-004 (IN-007, BO-001): Technicians must be able to find a manual while wearing gloves.

## Constraints and Assumptions

- CON-001 (IN-005): The current manual revision must be shown before any isolation procedure.
- ASM-001 (IN-006): Every asset carries a QR asset tag.

## Risks

- RSK-001 (ASM-001): Missing or damaged asset tags; mitigation: search by asset ID as a fallback.

## Open Questions

- Q-001 (IN-008): Will any vendor supply manuals through an API? Owner: field operations lead.

## Decisions

- DEC-001 (IN-001, IN-003): Targets of 2 minutes per job and 4% repeat visits agreed by field operations lead Amir Haddad on 2026-08-25.
