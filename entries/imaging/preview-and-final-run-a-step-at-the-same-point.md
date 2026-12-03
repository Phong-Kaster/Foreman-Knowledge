---
{
  "id": "preview-and-final-run-a-step-at-the-same-point",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "A render step sits at the same pipeline point in the live preview and the final render; what it fits from the picture (a radius, a histogram) is fitted once on one agreed frame",
  "when": {
    "paths": [
      "**/*Renderer*.kt",
      "**/*Preview*.kt",
      "**/*Pipeline*.kt"
    ],
    "tasks": [
      "add a render step",
      "add an automatic adjustment",
      "prove preview matches the final render"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-12-03-3, organisation candidate; repository episodes p6-proofs-that-could-not-fail and rotate-angle-review-points-left-open"
    }
  ],
  "evidence": {
    "repos": 1,
    "occurrences": 2,
    "first": "2026-12-03",
    "last": "2026-12-03"
  },
  "scope": [
    "imaging"
  ]
}
---
**Never** run a step before a crop or turn in the live preview and after it in the final render (or the reverse), and never let each path fit its own figures from the picture it happens to hold (an automatic white point from a histogram, a radius from the edge length), because the two paths then disagree on cropped or turned photos while a test on an untouched photo shows them equal. Instead place the step at one named point of the pipeline in both paths, fit its figures once on one agreed frame (for example the cropped, unscaled picture) and pass them to both, and prove it with a crop and a turn on.
