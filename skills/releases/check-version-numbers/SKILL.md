---
name: check-version-numbers
description: Checks that a version number follows the versioning rules, given the merged changes. Use when a release is being numbered or tagged.
---
# Check the version number

1. Read the list of merged changes and the proposed version.
2. A change marked `breaking` needs a new major version, a new feature a new minor version; anything else is a patch.

Use `change` with a proposal when a rule is broken, `ok` when it is met, and `unsure` when the files do not say.
