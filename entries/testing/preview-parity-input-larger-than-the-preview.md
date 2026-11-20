---
{
  "id": "preview-parity-input-larger-than-the-preview",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "A 'downscaled preview matches the full-size result' test needs an input larger than the preview edge, and asserts the preview really is smaller",
  "when": {
    "paths": [
      "**/src/test/**/*.kt"
    ],
    "tasks": [
      "prove preview matches the final result",
      "add a step with a size-dependent radius"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-11-20-2, organisation candidate; repository lesson preview-done-fixture-must-exceed-the-preview-edge (Reviewer, MAJOR)"
    }
  ],
  "evidence": {
    "repos": 1,
    "review_findings": 1,
    "first": "2026-11-20",
    "last": "2026-11-20"
  }
}
---
**Never** prove that a downscaled preview matches the full-size result on an input no larger than the preview size, because the preview is then not downscaled, both paths run at the same size, and a size-dependent radius, widening or mask upscale can never show a difference. Instead use an input whose long edge exceeds the preview edge, and assert that the preview really is smaller than the input before comparing.
