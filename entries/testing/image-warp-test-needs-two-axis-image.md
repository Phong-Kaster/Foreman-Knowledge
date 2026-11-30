---
{
  "id": "image-warp-test-needs-two-axis-image",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "A test asserting an image warp \"changed pixels\" needs a test image that varies along both axes",
  "when": {
    "errors": [
      "changed no pixel"
    ],
    "paths": [
      "**/src/test/**/*.kt"
    ],
    "tasks": [
      "test an image warp or reshape",
      "test an image filter"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "Photo-Edit-Toolbox-knowledge, report 2026-11-17, organisation candidate; repository lesson warp-test-photo-varies-along-both-axes"
    }
  ],
  "evidence": {
    "repos": 1,
    "first": "2026-11-17",
    "last": "2026-11-17"
  },
  "scope": [
    "imaging"
  ]
}
---
**Never** check that a warp moved pixels on a test image that is constant along the direction the warp moves (a horizontal ramp, a flat colour), because a displacement along that axis leaves every pixel the same and the test fails although the warp works; instead generate a test image that varies along both axes, e.g. grey = `(x + y) * 8 % 256` (steep diagonal ramps), so any displacement changes pixels.
