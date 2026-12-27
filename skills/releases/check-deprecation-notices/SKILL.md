---
name: check-deprecation-notices
description: Checks that features removed in a release were announced as deprecated beforehand. Use when a release removes something.
---
# Check deprecation notices

1. List what the release removes, and look for each item in the notes of the two versions before it.
2. A removal that was never announced is `change`; propose keeping the feature for one more version.

Use `change` with a proposal when a rule is broken, `ok` when it is met, and `unsure` when the files do not say.
