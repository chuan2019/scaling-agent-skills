---
name: check-hotel-rates
description: Checks hotel claims against the nightly rate limit for the city. Use when reviewing expense claims that include hotel nights.
---
# Check hotel claims against the nightly limit

1. Look only at rows whose category is `hotel`, and work out the amount per night from the note.
2. Compare it with the limit for the city: 160 in Zurich, 130 in Vienna, 110 anywhere else.

Use `change` with a proposal when a rule is broken, `ok` when it is met, and `unsure` when the files do not say.
