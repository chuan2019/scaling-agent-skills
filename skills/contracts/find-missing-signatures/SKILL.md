---
name: find-missing-signatures
description: Finds contracts that lack a signature or a signing date from either party. Use when checking whether contracts are fully signed.
---
# Find missing signatures

1. Read the signature block of each contract.
2. A missing signature or date is `change`; propose sending the contract back to the party that has not signed.

Use `change` with a proposal when a rule is broken, `ok` when it is met, and `unsure` when the files do not say.
