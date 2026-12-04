---
{
  "id": "pixel-proof-samples-where-the-candidates-differ",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "A pixel test proving two shapes match samples a point where plausible wrong shapes differ (on the corner's arc), or tests one shared value; a point outside every candidate cannot fail",
  "when": {
    "paths": [
      "**/src/test/**/*Test.kt",
      "**/src/androidTest/**/*Test.kt"
    ],
    "tasks": [
      "prove a card shares another card's look",
      "write a shape test",
      "add a dialog that matches an existing one",
      "write a pixel test"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-12-04, organisation candidate; repository episode shared-look-test-sampled-corners-outside-any-radius: a 'same rounded corner' test read two corner pixels that lie outside the corner for any radius above about 4 dp, so 8, 12 and 28 dp all passed"
    }
  ],
  "evidence": {
    "repos": 1,
    "tasks": 1,
    "first": "2026-12-03",
    "last": "2026-12-03"
  }
}
---
**Never** prove that a drawn shape matches another (a corner radius, a border, an outline) by reading pixels that lie outside (or inside) every plausible shape, such as the very corner pixel of a rounded card, because any radius above a few dp leaves that pixel transparent and the test passes for the wrong shape too. Instead pick a sample point that is inside for the expected shape and outside for the nearest wrong ones (a point on the arc itself), and check the test fails with a neighbouring value; better still, have both elements read one shared shape value and test that value. Compare every part a 'same look' claim names (for text: size, weight, line height, letter spacing), not just two of them.
