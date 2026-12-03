---
{
  "id": "caller-sized-loop-step-has-a-floor",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "A loop whose step comes from a caller-supplied size needs a floor on the step or a cap on iterations; a UI slider's minimum does not protect the public API",
  "when": {
    "paths": [
      "**/*.kt"
    ],
    "tasks": [
      "stamp or sample along a path",
      "add a brush or stroke",
      "iterate by a size the caller passes"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-12-03, organisation candidate"
    }
  ],
  "evidence": {
    "repos": 1,
    "first": "2026-12-03",
    "last": "2026-12-03"
  }
}
---
**Never** derive a loop's step from a size the caller passes (a brush size, a spacing, a sample distance) without a floor on the step or a cap on the iteration count, because a tiny or zero size makes the loop run millions of times or never end, and the UI slider's minimum does not stop a call through the public API. Instead clamp the step to a minimum (or cap the iterations) inside the function, and test that a tiny size on a long path finishes.
