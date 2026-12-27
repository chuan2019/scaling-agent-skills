---
name: check-mileage-claims
description: Checks mileage claims against the distance between the stated places and the rate per kilometre. Use when an expense report includes trips by private car.
---
# Check mileage claims

1. Look only at rows whose category is `mileage`. The note names the start and the destination.
2. Compare the claimed kilometres with the route length in `references/routes.md`, allowing 10% for detours, and the amount with 0.30 per kilometre.

Use `change` with a proposal when a rule is broken, `ok` when it is met, and `unsure` when the files do not say.
