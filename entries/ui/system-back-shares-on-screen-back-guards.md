---
{
  "id": "system-back-shares-on-screen-back-guards",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "A second Back path (system Back, a gesture) must go through the same guarded function as the on-screen Back",
  "when": {
    "paths": [
      "**/*.kt"
    ],
    "tasks": [
      "add system Back handling",
      "add a BackHandler",
      "add navigation levels to a screen"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "Photo-Edit-Toolbox-knowledge, report 2026-11-17, organisation candidate; repository lesson system-back-mirrors-row-back-guards (two MAJOR review findings)"
    }
  ],
  "evidence": {
    "repos": 1,
    "reviews_blocked": 2,
    "first": "2026-11-17",
    "last": "2026-11-17"
  }
}
---
**Never** add a second Back path (a `BackHandler` for system Back, a swipe gesture) with its own logic beside an on-screen Back button, because the two drift apart: the system Back skips the button's rules (climb one level first; disabled while a comparison, an animation or a save is running) and leaves the screen or changes state when the button would not; instead route both through one guarded function, give `BackHandler` the same `enabled` condition as the button, and test system Back in each disabled state.
