---
{
  "id": "preview-parity-input-larger-than-the-preview",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "A 'preview matches the full-size result' test calls the production drawing function, uses an input larger than the preview edge, and runs every scale-dependent branch",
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
    },
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-12-03, organisation candidate: a preview-equals-output test drew through a test-side copy and missed a scale-dependent branch the device takes"
    }
  ],
  "evidence": {
    "repos": 1,
    "review_findings": 1,
    "first": "2026-11-20",
    "last": "2026-12-03"
  }
}
---
**Never** prove that a downscaled preview matches the full-size result on an input no larger than the preview size, because the preview is then not downscaled, both paths run at the same size, and a size-dependent radius, widening or mask upscale can never show a difference. Instead use an input whose long edge exceeds the preview edge, and assert that the preview really is smaller than the input before comparing.

**Never** draw either side through a test-side copy of the drawing code, because the copy matches itself and the production path is never checked. Call the production drawing function for both, and run every scale-dependent branch the device takes (each threshold where a radius, a floor or a code path switches).
