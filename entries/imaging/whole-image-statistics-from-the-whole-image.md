---
{
  "id": "whole-image-statistics-from-the-whole-image",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "A figure that grades a whole-image effect (mean, gain, percentile) comes from the whole image's automatic input, never from a cropped copy or a mask merged with user strokes",
  "when": {
    "paths": [
      "**/*Step.kt",
      "**/*Paint.kt",
      "**/*Stroke*.kt"
    ],
    "tasks": [
      "add a manual stroke to a tool that colours a detected area",
      "add a brush next to a model-backed mask",
      "paint over a bounding box or crop",
      "move strokes into crop coordinates"
    ]
  },
  "author": "dreaming",
  "scope": [
    "imaging"
  ],
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-11-30, organisation candidate; repository lessons photo-wide-statistics-ignore-strokes-and-crops (two tasks: statistics over a stroke-merged mask recoloured untouched areas; a gain over a cropped strip held only when the crop was the whole photo) and brush-stroke-thinning-keeps-the-last-point (a stroke rebuilt in crop coordinates was thinned again and lost its ends)"
    }
  ],
  "evidence": {
    "repos": 1,
    "tasks": 3,
    "first": "2026-11-26",
    "last": "2026-11-30"
  }
}
---
**Never** compute a number that grades the whole effect (a mean lightness, a colour gain, distance percentiles) from a cropped working copy or from a mask merged with the user's strokes, because the effect then changes where the user never touched: one stroke on a wall shifts the colour of untouched areas, Undo flips it back, and a crop gives a result that holds only when the crop is the whole image. Instead compute it once from the whole image's automatic input (the detector's mask), and let strokes and crops change only where the effect applies.

**Never** copy a stroke into crop coordinates by constructing a new stroke object when its constructor thins points by a normalised spacing, because the spacing changes with the box and the stroke is thinned a second time, cutting its ends; instead transform the kept points directly.
