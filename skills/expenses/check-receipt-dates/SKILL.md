---
name: check-receipt-dates
description: Checks that the receipt date of each claim falls inside the trip and the claim period. Use when reviewing expense claims for late or out-of-period receipts.
---
# Check receipt dates

1. Take the trip dates from the report header and the claim period from the file name.
2. A receipt dated outside the trip is `unsure`; one older than 90 days is `change`, with the proposal to reject it.

Use `change` with a proposal when a rule is broken, `ok` when it is met, and `unsure` when the files do not say.
