---
name: review-release-notes
description: Checks draft release notes against the list of merged changes. Use when reviewing release notes, a changelog or an announcement of a new version.
---
# Check release notes against the merged changes

1. Read the draft notes and the list of merged changes.
2. Match every sentence of the notes to a change, and every change marked `breaking` to a sentence.

## Verdicts

- `ok`: the sentence says what the change did.
- `change`: the sentence claims more than the change did, or a breaking change is not mentioned.
  Propose the exact replacement or the sentence to add.
- `unsure`: no change matches the sentence. It may come from work that is not in the list.

Leave wording and tone alone. For a missing breaking change, quote the change itself.
