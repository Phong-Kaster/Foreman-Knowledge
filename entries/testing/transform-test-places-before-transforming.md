---
{
  "id": "transform-test-places-before-transforming",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "A test of 'item placed, then transformed' places first and transforms after, reads apart from the draw point, bounds its metric by the item's box; never reorder a failing test",
  "when": {
    "paths": [
      "**/src/test/**/*.kt"
    ],
    "tasks": [
      "test a moved, scaled or rotated item",
      "test a transform of a placed layer"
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
**Never** test a placed-then-transformed item (moved, scaled, rotated) by transforming before placing, or by reading the pixel at the point where it was drawn, because both pass whatever the transform does. Instead follow the user's order (place first, transform after), read at a point away from the original draw point, and bound the measured change by the item's own box rather than the whole image. If the test fails in the right order, report a defect: reordering the test until it passes is weakening the proof.
