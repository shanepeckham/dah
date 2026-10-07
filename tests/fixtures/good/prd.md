---
spec: receipts
doc: prd
status: review
owner: Sam Ito
---
# PRD: Receipt capture app

## Summary

A mobile capture flow lets reps photograph receipts at purchase and attach them to Friday claims.

## Problem and Users

Field sales reps lose receipts and spend 45 minutes a week filing claims (BR-001, BR-003). Finance reviewers need readable images (BR-002).

## Goals and Success Metrics

- SM-001 (BO-001): Claims rejected for missing or unreadable receipts fall from 18% to 5% by 2027-03-31, measured from the expense system rejection report.
- SM-002 (BO-002): Weekly expense filing time per rep falls from 45 to 15 minutes by 2027-03-31, measured by a monthly rep survey.

## Scope

MVP: capture, store, and attach receipts. Card matching waits for an answer to Q-001.

## Requirements

- FR-001 (BR-001): The app shall capture a receipt photo and save it with the purchase date.
- FR-002 (BR-002): The app shall check that each captured receipt image is readable and ask the rep to retake unreadable images.
- FR-003 (BR-003): The app shall attach selected stored receipts to a claim and prefill each amount from the receipt image.
- FR-004 (BR-004, CON-001): The service shall retain each receipt image for 7 years.
- US-001 (BR-001): As a field sales rep, I want to capture a receipt photo right after paying, so that I stop losing receipts.

## Non-Functional Requirements

- NFR-001 (BR-001, DEC-002): Capture to saved receipt takes at most 3 seconds at p95 on a 4G connection, measured by synthetic tests.
- NFR-002 (BR-004, CON-001): Stored receipt images are encrypted at rest and retained for 7 years, verified by quarterly audit.

## Acceptance Criteria

- AC-001 (FR-001): Given a rep on the capture screen, when they take a photo, then the receipt is saved with the purchase date.
- AC-002 (FR-002): Given a blurred receipt image, when the readability check runs, then the app asks the rep to retake it.
- AC-003 (FR-003): Given two stored receipts, when the rep attaches them to a claim, then each amount is prefilled from the receipt.
- AC-004 (FR-004): Given a receipt image stored 7 years ago, when Finance searches for it, then the image is returned.
- AC-005 (US-001): Given the app is open, when the rep captures a receipt, then it appears in the Friday claim list.

## Risks and Dependencies

- RSK-002 (NFR-001): Readability checks on older phones could exceed the latency target; test on the oldest supported models.

## Decisions

- DEC-002 (BR-001): Capture latency target of 3 seconds at p95 agreed by product owner Sam Ito on 2026-09-20.

## Open Questions

- Q-002 (FR-003): Does amount prefill run on the device or on a server?
