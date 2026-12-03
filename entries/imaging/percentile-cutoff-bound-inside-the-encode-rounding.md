---
{
  "id": "percentile-cutoff-bound-inside-the-encode-rounding",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "A percentile white (or black) point clips every pixel AT the cutoff; bound the gain just inside the encode's rounding point and test with a flat spike at the cutoff",
  "when": {
    "paths": [
      "**/*Exposure*.kt",
      "**/*Light*.kt",
      "**/*Levels*.kt",
      "**/*Auto*.kt"
    ],
    "tasks": [
      "set a white point from a percentile",
      "add an automatic exposure or levels",
      "change how a gain limits clipping"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-12-03-3, organisation candidate; repository lesson clip-bound-inside-rounding-points"
    }
  ],
  "evidence": {
    "repos": 1,
    "occurrences": 1,
    "first": "2026-12-03",
    "last": "2026-12-03"
  },
  "scope": [
    "imaging"
  ]
}
---
**Never** map the cutoff byte of a percentile to exactly 1.0 (or 0.0), because the encode rounds (`(s * 255 + 0.5).toInt()` reaches 255 from 254.5/255), so every pixel on the cutoff byte clips, and a photo with many pixels on one byte clips far more than the percentile promised. Instead bound the gain so the cutoff lands just inside the rounding point, bound it again after any gamma below 1, and test with a picture holding a flat spike of pixels exactly at the cutoff.
