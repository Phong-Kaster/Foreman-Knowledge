---
{
  "id": "locked-ratio-stored-when-the-lock-is-set",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "A locked ratio is stored when the lock is set, never re-derived from the rounded value being typed; a typed edit commits one undo step when it ends, not one per keystroke",
  "when": {
    "paths": [
      "**/*Size*.kt",
      "**/*Panel*.kt"
    ],
    "tasks": [
      "add a locked ratio field",
      "add a size or number field",
      "type a value into a field"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-12-03-3, organisation candidate; repository episode size-panel-ratio-lock-drifted-while-typing"
    }
  ],
  "evidence": {
    "repos": 1,
    "occurrences": 1,
    "first": "2026-12-03",
    "last": "2026-12-03"
  }
}
---
**Never** derive a locked width/height ratio from the stored size on every change, because while the user types ("1", "10", "100", "1000") the intermediate sizes round the ratio to 1 and the lock drifts to a square; and never commit every keystroke, which leaves one undo step per digit. Instead store the ratio in state when the lock is turned on (or the panel opens), compute the other side from it, preview while typing, and commit one undo step when the edit ends.
