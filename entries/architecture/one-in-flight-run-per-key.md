---
{
  "id": "one-in-flight-run-per-key",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "Never start a new run of an expensive computation on every UI event while an identical one is still running; keep one in-flight run per input key",
  "when": {
    "paths": [
      "**/*.kt"
    ],
    "tasks": [
      "move a computation off the main thread",
      "cache an expensive result",
      "preview stalls while dragging"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-11-19, organisation candidate; repository lesson reshape-fit-never-in-composition: a drag froze the device and took four fix commits, the last two making one fit per drag"
    },
    {
      "note": "knowledge-store repository episode makeup-asset-reproduction-and-mirrored-lashes: a loader that remembered failures disabled a style for the editor's lifetime after one transient error"
    }
  ],
  "evidence": {
    "repos": 1,
    "tasks": 3,
    "commits_to_fix": 4,
    "first": "2026-11-18",
    "last": "2026-11-19"
  }
}
---
**Never** start a new run of an expensive computation on every UI event (a slider tick, a frame) while an identical one is still running, because nothing is cached until the first run finishes, and cancelling an event's coroutine does not stop work that ignores cancellation: runs pile up and the device freezes. Instead:

1. Keep one in-flight run per input key (a map of key to deferred result).
2. Start it under one synchronized check, so two events cannot both start it.
3. Let later events await that run.
4. Treat a failed run as gone, so the next event starts a new one; never remember the failure for good.
