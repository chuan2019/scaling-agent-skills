---
name: find-duplicate-claims
description: Finds the same purchase claimed twice in an expense report. Use when reviewing expense claims, or when asked about duplicate or repeated receipts.
---
# Find purchases that were claimed twice

1. Run `scripts/candidates.py` on the claims file. It lists pairs with the same employee, merchant and
   amount, at most 3 days apart. Do not search for pairs by eye.
2. Judge each pair by its notes.

A pair is only a candidate. The same amount twice is often right: a return trip, or two nights at the
same rate. The dates may differ for one purchase, because a card posts a day or two later.

## Verdicts

- `ok`: the notes show two purchases, such as "to the airport" and "from the airport".
- `change`: the notes describe one purchase. Propose rejecting the later row.
- `unsure`: the notes do not say. Propose nothing; ask for both receipts.

Use both ids as the item, such as `C-01 + C-02`, and quote the later row.
