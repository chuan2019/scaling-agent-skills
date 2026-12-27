---
name: review-rollback-plan
description: Checks a rollback plan for steps that cannot be undone. Use when reviewing a deployment or rollback plan.
---
# Check the rollback plan

1. Go through the deployment steps in order and find the rollback step for each.
2. A data migration without a way back is `change`; a step with no rollback step is `unsure`.

Use `change` with a proposal when a rule is broken, `ok` when it is met, and `unsure` when the files do not say.
