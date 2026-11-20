---
{
  "id": "tap-mapping-test-uses-off-centre-points",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "Prove a tap-to-image coordinate mapping with off-centre taps in a container whose aspect differs from the image; the centre maps right under every mapping",
  "when": {
    "paths": [
      "**/src/test/**/*.kt"
    ],
    "tasks": [
      "map a tap to image coordinates",
      "add a tap-to-select feature",
      "test a tap surface"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-11-20-2, organisation candidate"
    }
  ],
  "evidence": {
    "repos": 1,
    "first": "2026-11-20",
    "last": "2026-11-20"
  }
}
---
**Never** prove a tap-to-image-coordinate mapping with a tap at the image centre, because the centre maps to (0.5, 0.5) under every mapping that keeps the centre fixed, including one that ignores letterboxing. Instead tap off-centre points of the drawn image rectangle (near its corners) in a container whose aspect ratio differs from the image's, assert the mapped coordinates, and test that the tap surface goes away when its mode closes.
