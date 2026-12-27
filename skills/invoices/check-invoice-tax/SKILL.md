---
name: check-invoice-tax
description: Checks the tax rate and the tax amount on vendor invoices. Use when reviewing invoices for wrong or missing tax.
---
# Check the tax on invoices

1. Recompute the tax from the net amount and the rate printed on the invoice.
2. A difference of more than 0.05 is `change`; a missing rate is `unsure`.

Use `change` with a proposal when a rule is broken, `ok` when it is met, and `unsure` when the files do not say.
