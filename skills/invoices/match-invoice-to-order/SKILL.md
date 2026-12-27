---
name: match-invoice-to-order
description: Checks vendor invoices against their purchase orders. Use when reviewing vendor invoices for amounts above the order, or for invoices without an order.
---
# Check invoices against their purchase orders

1. Read the invoices file and the orders file.
2. For each order, add up its invoices and compare the sum with the order amount. Leave out a row that
   `find-duplicate-invoices` proposes to reject.
3. Look for invoices that name no order.

## Verdicts

- `change`: the invoices of an order add up to more than the order. Propose paying up to the order
  amount and asking the vendor about the rest.
- `unsure`: an invoice names no order. Ask who ordered it.

Report only invoices with a problem, and quote the invoice row.
