---
spec: receipts
doc: brd
status: review
owner: Dana Lee
---
# BRD: Receipt capture

## Summary

Reps want to snap receipts and forget them until Friday (IN-008). Capturing receipts at purchase cuts rejected claims and weekly admin time.

## Problem

Reps keep paper receipts until Friday (IN-002) and often lose them (IN-001). Finance rejects 18% of claims for missing or unreadable receipts (IN-003). Claims arrive a median 9 days after purchase (IN-006).

## Stakeholders

| Role | Interest | Decides |
|---|---|---|
| Field sales reps | Less admin time | Capture workflow feedback |
| Finance operations | Fewer rejected claims | Retention and audit rules |

## Objectives

- BO-001 (IN-003, DEC-001): Cut claims rejected for missing or unreadable receipts from 18% to 5% by 2027-03-31.
- BO-002 (IN-002, DEC-001): Cut weekly expense filing time per rep from 45 minutes to 15 minutes by 2027-03-31.

## Scope

In scope: receipt photo capture, storage, and attachment to claims.
Out of scope: automatic card transaction matching to receipts (IN-007) until Finance confirms the need.

## Requirements

- BR-001 (IN-001, BO-001): Reps must be able to capture a receipt photo at the time of purchase.
- BR-002 (IN-003, BO-001): Captured receipt images must be readable enough for Finance to approve the claim.
- BR-003 (IN-002, BO-002): Reps must be able to file expenses by attaching stored receipts without re-entering amounts.
- BR-004 (IN-004, BO-001): Finance must be able to retrieve any receipt image for 7 years.

## Constraints and Assumptions

- CON-001 (IN-004): Receipt images must be retained for 7 years for tax audits.
- ASM-001 (IN-005): Reps carry camera phones with mobile data while travelling.

## Decisions

- DEC-001 (IN-003): Targets of 5% rejections and 15 minutes weekly filing time agreed by Finance lead Priya Shah on 2026-09-15.

## Risks

- RSK-001 (ASM-001): Poor mobile coverage could block uploads; mitigate with offline capture.

## Open Questions

- Q-001 (IN-007): Does Finance need automatic matching of card transactions to receipts?
