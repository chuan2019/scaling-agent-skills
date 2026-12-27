---
name: check-admin-grants
description: Checks that every admin right has an owner and an end date. Use when reviewing privileged access.
---
# Check admin rights

1. List the accounts with admin rights, their owner and the end date of the grant.
2. A grant with no owner or no end date is `change`; propose an end date 30 days from now.

Use `change` with a proposal when a rule is broken, `ok` when it is met, and `unsure` when the files do not say.
