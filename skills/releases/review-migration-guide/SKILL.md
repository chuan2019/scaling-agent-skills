---
name: review-migration-guide
description: Checks a migration guide against the breaking changes of a release. Use when reviewing upgrade instructions.
---
# Check the migration guide

1. Match every change marked `breaking` to a step in the guide.
2. A breaking change without a step is `change`; propose the step to add.

Use `change` with a proposal when a rule is broken, `ok` when it is met, and `unsure` when the files do not say.
