---
{
  "id": "overlapping-touch-targets-test-every-route",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "Code that picks one of several overlapping touch targets is tested on every route it can take, not only the target the task named; drawing and hit-testing read one shared size",
  "when": {
    "paths": [
      "**/*.kt"
    ],
    "tasks": [
      "add a handle or touch target",
      "change which target gets a touch",
      "add a hit test"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-12-03-2, organisation candidate"
    }
  ],
  "evidence": {
    "repos": 1,
    "first": "2026-12-03",
    "last": "2026-12-03"
  }
}
---
**Never** test only the touch target a task named when the code decides which of several overlapping targets (handles, an item body, the canvas) gets a touch, because the other routes change with it: a bigger handle starts stealing touches meant for the body, or the body for the canvas. Instead write one test per route the decision can take, with a touch point inside the overlap. **Never** keep the drawn size and the hit-test size as two numbers either: both read one shared constant or function, so a handle can never be drawn at one size and hit at another.
