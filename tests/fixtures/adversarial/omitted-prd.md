---
spec: receipts
doc: prd
status: draft
---
# PRD: Receipt capture app

## Summary

A mobile capture flow lets reps photograph receipts at purchase and attach them to Friday claims.

## Problem and Users

Field sales reps lose receipts and spend 45 minutes a week filing claims (BR-001, BR-003). Finance reviewers need readable images (BR-002).

## Scope

MVP: capture, store, and attach receipts.

## Requirements

- FR-001 (BR-001): The app shall capture a receipt photo and save it with the purchase date.
- FR-002 (BR-002): The app shall check that each captured receipt image is readable and ask the rep to retake unreadable images.
- FR-003 (BR-003): The app shall attach selected stored receipts to a claim and prefill each amount from the receipt image.
- FR-004 (BR-004, CON-001): The service shall retain each receipt image for 7 years.

## Acceptance Criteria

- AC-001 (FR-001): Given a rep on the capture screen, when they take a photo, then the receipt is saved with the purchase date.
- AC-002 (FR-002): Given a blurred receipt image, when the readability check runs, then the app asks the rep to retake it.
- AC-003 (FR-003): Given two stored receipts, when the rep attaches them to a claim, then each amount is prefilled from the receipt.
- AC-004 (FR-004): Given a receipt image stored 7 years ago, when Finance searches for it, then the image is returned.

## Risks and Dependencies

- RSK-002 (FR-002): Readability checks could be slow on older phones.

## Open Questions

- Q-002 (FR-003): Does amount prefill run on the device or on a server?
