---
{
  "id": "overlay-maps-lengths-through-the-picture-mapping",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "An on-image overlay maps lengths (a radius, a width) as well as points through the picture's mapping, in the space the edit stores them; test with a crop and a stretch on",
  "when": {
    "paths": [
      "**/*Overlay*.kt",
      "**/*Surface*.kt",
      "**/*Brush*.kt"
    ],
    "tasks": [
      "add a draggable overlay on the photo",
      "add a circle or ring that resizes",
      "map a touch to a photo point"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-12-03-3, organisation candidate; repository lesson sample-overlay-maps-through-crop-turn-and-stretch"
    }
  ],
  "evidence": {
    "repos": 1,
    "occurrences": 2,
    "first": "2026-12-03",
    "last": "2026-12-03"
  },
  "scope": [
    "imaging"
  ]
}
---
**Never** map only an overlay's centre through the picture's mapping and scale its radius or width by one factor, because a crop or a one-axis stretch changes x and y differently and the drawn ring no longer covers the area the edit acts on. Instead map a length as a second point (the centre plus one radius) through the same public mapping, convert it in the space the edit stores it (original photo or shown picture), and test with a crop and a stretch on, reading the stored value back.
