---
{
  "id": "no-heavy-work-in-composition",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "Compose: never run an iterative fit or other heavy calculation inside remember during composition; cache it per input and run it off the main thread",
  "when": {
    "paths": [
      "**/*.kt"
    ],
    "tasks": [
      "add a live preview",
      "compute something expensive for a composable",
      "fix a frozen drag or slider"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-11-18, organisation candidate; repository lesson reshape-fit-never-in-composition"
    }
  ],
  "evidence": {
    "repos": 1,
    "reviewer_blocks": 1,
    "fix_commits": 4,
    "first": "2026-11-17",
    "last": "2026-11-18"
  }
}
---
**Never** call an iterative fit, a solver or any other heavy calculation from a composable's `remember` (or anywhere else that runs during composition), because it then runs on the UI thread on every recomposition its keys change for: a drag or slider freezes, and with several inputs on screen (several faces, several items) it reruns for each one every frame. A Reviewer blocked exactly this, and the freeze still reached the device and took four fix commits.

Instead:

1. Compute the result once per input (cache it keyed by that input, not by the slider value).
2. Run it off the main thread (`withContext(Dispatchers.Default)` from a coroutine, or in the ViewModel) and show the previous result until it is ready.
3. Run it once per gesture, not once per frame.
4. Measure the drag on the slowest target device before calling it done; a fast emulator hides the cost.
