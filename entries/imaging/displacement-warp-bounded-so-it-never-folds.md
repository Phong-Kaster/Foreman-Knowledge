---
{
  "id": "displacement-warp-bounded-so-it-never-folds",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "A backward-sampled displacement warp folds once move times the falloff's steepest slope reaches 1; bound the move by the radius and test the sampling coordinate is monotone",
  "when": {
    "paths": [
      "**/*Warp*.kt",
      "**/*Reshape*.kt",
      "**/*Liquify*.kt"
    ],
    "tasks": [
      "add a push or liquify warp",
      "feather a warp weight to zero",
      "pin points in a warp",
      "raise a warp's maximum strength"
    ]
  },
  "author": "dreaming",
  "scope": [
    "imaging"
  ],
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-12-01, organisation candidate (backward-sampled warp folds and mirrors part of the image)"
    }
  ],
  "evidence": {
    "repos": 1,
    "first": "2026-12-01",
    "last": "2026-12-01"
  }
}
---
**Never** trust a backward-sampled displacement warp (a push, a liquify, a weight feathered to zero over a short band) because its probe point moved the right amount, because once the move times the falloff's steepest slope reaches 1 the sampling map folds and part of the image repeats, mirrored. Instead bound the move by the radius or the length of the fall, cap pinned points' moves rather than weighting them, and test that the sampling coordinate is monotone along a line through the push and through the feather band, at small, medium and large settings, off-centre too.
