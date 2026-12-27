---
name: find-duplicate-invoices
description: Finds the same vendor invoice submitted twice. Use when reviewing vendor invoices, or when asked about double payments to a supplier.
---
# Find vendor invoices that were submitted twice

1. Run `scripts/candidates.py` on the invoices file. It lists pairs with the same vendor and amount, at
   most 30 days apart. Do not search for pairs by eye.
2. Judge each pair by its invoice numbers, notes and order.

A pair is only a candidate. Part deliveries and monthly fees repeat an amount for good reason. A second
copy often carries a changed number, such as a suffix, or a note such as "reminder".

## Verdicts

- `ok`: the notes or the order show two deliveries or two periods.
- `change`: the rows describe one delivery. Propose rejecting the later row.
- `unsure`: the rows do not say. Propose nothing; ask the vendor for both documents.

Use both ids as the item, such as `I-01 + I-02`, and quote the later row.
