---
{
  "id": "fix-rechecks-the-features-own-acceptance-measure",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "After a fix that holds part of the output still or caps an effect, re-run the feature's own acceptance check with the criterion's own measure and threshold, not a looser new one",
  "when": {
    "paths": [
      "**/src/test/**/*.kt"
    ],
    "tasks": [
      "fix a side effect of a feature",
      "protect a region from an effect",
      "cap an effect's strength"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-12-01-2, organisation candidate"
    }
  ],
  "evidence": {
    "repos": 1,
    "first": "2026-12-01",
    "last": "2026-12-01"
  }
}
---
**Never** close a fix that holds part of the output still (protects a region, caps a move) with only a new check of the fix, because a new check with a looser threshold or another measure passes while the fix has removed the feature's visible effect. Instead re-run the feature's own acceptance check on the fixed path, with the acceptance criterion's own measure and threshold.
