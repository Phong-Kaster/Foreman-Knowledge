---
{
  "id": "one-shot-message-is-a-consumed-event",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "A snackbar or toast from a ViewModel is a one-time event cleared on every result, and its Undo/dismiss callbacks carry the id of the event they belong to",
  "when": {
    "paths": [
      "**/*ViewModel.kt",
      "**/*Fragment.kt",
      "**/*Screen.kt"
    ],
    "tasks": [
      "show a snackbar with Undo after a delete",
      "show a one-time message from a ViewModel",
      "add an Undo to a screen"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "Foreman-Proving-Ground, report 2026-11-27, organisation candidate; repository lesson snackbar-event-consumed-and-keyed-by-event-id and episode notes-screen-three-review-rounds-snackbar-and-gesture-inset (stale snackbar after rotation, then an Undo id race needing its own task)"
    }
  ],
  "evidence": {
    "repos": 1,
    "tasks": 2,
    "review_findings": 2,
    "first": "2026-11-27",
    "last": "2026-11-27"
  }
}
---
**Never** trigger a one-shot message (snackbar, toast) from ViewModel state that stays set (a counter above zero, a flag nobody clears), because the ViewModel survives rotation, dark-mode and locale changes: the effect runs again, the message returns long after the action, and its Undo can restore something the user already let go. Instead hold a pending flag plus the undo payload, show the message once, and clear both on every result (action, dismissed, timed out).

**Never** give the Undo/dismiss callbacks no identity either, because a late callback of an older message then acts on the newer one; pass an event id captured when the effect starts and ignore a callback whose id is not the current one. Prove it with a regression test that fails on the old code.
