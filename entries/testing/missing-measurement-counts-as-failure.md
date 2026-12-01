---
{
  "id": "missing-measurement-counts-as-failure",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "A pass/fail tolerance computed only over rows where a measurement exists passes a change that erases the measured feature; count a missing one as a failure and measure every axis",
  "when": {
    "paths": [
      "**/src/test/**/*.kt"
    ],
    "tasks": [
      "compute a tolerance over measurements",
      "measure a feature in a test image",
      "prove a 2-D change"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-12-01, organisation candidates (tolerance over found rows only; a proof that measured only the width)"
    }
  ],
  "evidence": {
    "repos": 1,
    "first": "2026-12-01",
    "last": "2026-12-01"
  }
}
---
**Never** compute a pass/fail tolerance over only the rows where a measurement exists, because a change that erases the measured feature or moves it out of the search window then passes on what is left. Instead count a missing measurement as a failure (infinite distance), fail when too many are missing, and add a case where the feature disappears.

Likewise a proof that measures one axis of a 2-D change (only the width) passes a change that is wrong on the other: measure both.
