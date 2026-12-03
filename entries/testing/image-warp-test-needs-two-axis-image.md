---
{
  "id": "image-warp-test-needs-two-axis-image",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "An image warp test needs a picture that varies along both axes: on a flat or one-axis picture neither 'pixels changed' nor 'no empty corners' can fail",
  "when": {
    "errors": [
      "changed no pixel"
    ],
    "paths": [
      "**/src/test/**/*.kt"
    ],
    "tasks": [
      "test an image warp or reshape",
      "test an image filter",
      "prove a rotate or perspective fills its corners"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "Photo-Edit-Toolbox-knowledge, report 2026-11-17, organisation candidate; repository lesson warp-test-photo-varies-along-both-axes"
    },
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-12-03-3, organisation candidate: a 'no empty corners' test on a solid-colour picture passed with an edge-clamped sampler (repository episode p6-proofs-that-could-not-fail)"
    }
  ],
  "evidence": {
    "repos": 1,
    "occurrences": 2,
    "first": "2026-11-17",
    "last": "2026-12-03"
  },
  "scope": [
    "imaging"
  ]
}
---
**Never** check that a warp moved pixels on a test image that is constant along the direction the warp moves (a horizontal ramp, a flat colour), because a displacement along that axis leaves every pixel the same and the test fails although the warp works; instead generate a test image that varies along both axes, e.g. grey = `(x + y) * 8 % 256` (steep diagonal ramps), so any displacement changes pixels.

**Never** prove that a rotate, tilt or perspective leaves no empty corners on a solid-colour picture, because an edge-clamped sampler fills the corners with that same colour, so the test passes whether or not the fill zoom works. Instead use a picture that varies along both axes (or mark the border with a colour found nowhere else) and assert that colour is absent from the output's corners.
