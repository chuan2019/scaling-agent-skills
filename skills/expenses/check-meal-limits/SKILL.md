---
name: check-meal-limits
description: Checks meal claims in an expense report against the daily meal limit for the city. Use when reviewing expense claims that include meals, food or client dinners.
---
# Check meal claims against the limit

1. Read `references/limits.md` for the limit per person in each city.
2. Look only at rows whose category is `meals`.
3. Work out the number of people. It is 1 unless the note names guests; then it is the guests plus the
   employee. A note such as "with the team", without names or a number, leaves it unknown.
4. Compare amount / people with the city's limit.

## Verdicts

- `ok`: the amount per person is within the limit.
- `change`: it is over. Propose paying the limit times the number of people.
- `unsure`: the city is missing, or the note says there were guests but not how many. Say what to ask.

Report every meal row, including the ones that are fine.
