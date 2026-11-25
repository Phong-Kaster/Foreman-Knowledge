---
{
  "id": "changelog-names-every-behaviour-change",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "A library's changelog names every behaviour change of the release, not only API changes: a faster algorithm, a new blend or a new log line changes what a consumer sees",
  "when": {
    "paths": [
      "**/CHANGELOG.md"
    ],
    "tasks": [
      "change library behaviour without changing its public API",
      "speed up a step",
      "close a release or phase"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-11-25, repository lesson core-changelog-covers-every-task-of-the-phase: the phase's changelog entry named only two of four tasks; a task review and the final review both flagged it, the final one blocking, although a changelog constraint was in every brief"
    }
  ],
  "evidence": {
    "repos": 1,
    "tasks": 4,
    "reviews_flagged": 2,
    "first": "2026-11-25",
    "last": "2026-11-25"
  }
}
---
**Never** leave a behaviour change of a library out of its changelog because no public API changed, because an app that picks up the new version then sees different output (other pixels, other timings, new log lines) with no note to explain it. A release whose entry named only the tasks that touched the API, and left out a new fill algorithm and a new blend, was blocked at final review although a changelog rule was in every brief.

Instead, before closing a release or phase:

1. List every task or commit in it.
2. For each one, ask: does a consumer see anything different (output, speed, memory, logs, errors)?
3. Give every yes its own line under the release's heading, in the same change.
