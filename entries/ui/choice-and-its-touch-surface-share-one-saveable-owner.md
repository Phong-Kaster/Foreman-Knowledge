---
{
  "id": "choice-and-its-touch-surface-share-one-saveable-owner",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "A UI choice (a row, a tab) and the flag that turns on its touch surface live in one saveable owner; split across remember and rememberSaveable, rotation restores one without the other",
  "when": {
    "paths": [
      "**/*Screen.kt",
      "**/*Panel.kt",
      "**/*Fragment.kt"
    ],
    "tasks": [
      "add a row that turns on a brush surface",
      "add a tab that changes the touch surface",
      "add a sheet tab"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-11-30, organisation candidate; repository lesson screen-and-panel-state-share-one-saveable-owner (the same split in three features: a chosen row restored without its paint surface, a select tab, a pending download action lost after process restore)"
    }
  ],
  "evidence": {
    "repos": 1,
    "tasks": 3,
    "first": "2026-11-20",
    "last": "2026-11-30"
  }
}
---
**Never** keep a chosen row or tab in one composable's `rememberSaveable` and the flag that turns on its touch surface (a brush, a selection mode) in another's `remember`, because a rotation or process restore brings back the choice without its surface: the row looks active, painting does nothing, and its sub-mode resets. Instead keep the choice and the flag in one saveable owner (one `rememberSaveable` state holder or the ViewModel's `SavedStateHandle`) that both the screen and the panel read, and test it with a state-restoration test.
