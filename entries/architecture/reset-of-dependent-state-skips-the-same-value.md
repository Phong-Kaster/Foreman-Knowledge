---
{
  "id": "reset-of-dependent-state-skips-the-same-value",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "A setter or callback that resets dependent state (a strength, an undo entry) does nothing when the new value equals the current one; test the same-value tap as well as a different one",
  "when": {
    "paths": [
      "**/*ViewModel.kt",
      "**/*.kt"
    ],
    "tasks": [
      "add a setter that resets other state",
      "select an option or style",
      "record an undo entry on change",
      "reset a strength when the choice changes"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-12-02, organisation candidate (repository lesson setter-that-resets-dependent-state-checks-the-value-changed, folded there into review-fix-gets-a-regression-test-that-fails-without-it)"
    }
  ],
  "evidence": {
    "repos": 1,
    "first": "2026-12-02",
    "last": "2026-12-02"
  }
}
---
**Never** let a setter or callback that resets dependent state (a strength back to its default, a new undo entry, a cleared selection) run when the new value equals the current one, because tapping the option that is already chosen then wipes the user's setting or fills the undo history with no-op steps. Instead return early when the value is unchanged, and test both cases: the same-value tap leaves the dependent state as it was, a different value resets it.
