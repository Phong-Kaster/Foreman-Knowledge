---
{
  "id": "compose-test-tag-inside-merged-node",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "Compose tests: a tagged node inside a parent that merges its descendants is found only with useUnmergedTree = true",
  "when": {
    "paths": [
      "**/src/test/**/*.kt",
      "**/src/androidTest/**/*.kt"
    ],
    "tasks": [
      "write a Compose UI test",
      "write a screen test"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "Foreman-Proving-Ground, report 2026-11-13, repository lesson calculator-display-needs-unmerged-tree"
    }
  ],
  "evidence": {
    "repos": 1,
    "first": "2026-11-13",
    "last": "2026-11-13"
  }
}
---
**Never** assume `onNodeWithTag(...)` finds a tagged `Text` (or any child) inside a parent that merges its descendants (a clickable, a `semantics(mergeDescendants = true)` container), because the default merged semantics tree keeps only the parent's node and the child's tag is not in it; instead pass `useUnmergedTree = true` to the finder, e.g. `onNodeWithTag("display", useUnmergedTree = true)`.
