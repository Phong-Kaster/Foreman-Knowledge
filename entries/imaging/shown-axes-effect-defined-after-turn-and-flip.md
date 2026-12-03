---
{
  "id": "shown-axes-effect-defined-after-turn-and-flip",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "A tool whose effect is named in the axes the user sees (horizontal, vertical, angle) acts on the turned and mirrored picture, and is tested with a quarter turn and a flip on",
  "when": {
    "paths": [
      "**/*Warp*.kt",
      "**/*Perspective*.kt",
      "**/*Rotate*.kt",
      "**/src/test/**/*Geometry*Test.kt"
    ],
    "tasks": [
      "add a geometry tool",
      "add a tool that tilts or warps the whole picture",
      "add a perspective or skew control"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-12-03-3, organisation candidate; repository episode perspective-warp-worked-on-photo-axes-not-shown-axes"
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
**Never** apply a control whose effect is described in the axes the user sees (Horizontal, Vertical, an angle) to the picture before the quarter turns and flips are applied, because after one turn "Horizontal" acts vertically and after a flip it mirrors, while every test on an unturned picture still passes. Instead define the effect on the picture as shown (after turn and flip), write the composition order once in the code and the design notes, and test each axis with a quarter turn on, a flip on, and both together.
