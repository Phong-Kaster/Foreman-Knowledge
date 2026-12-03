---
{
  "id": "soft-effect-built-at-the-output-pixel-scale",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "Build a soft effect (blur, shadow, glow) at the output's real pixel scale read from the canvas matrix, never at a small reference size enlarged by the transform",
  "when": {
    "paths": [
      "**/*.kt"
    ],
    "tasks": [
      "add a shadow, glow or blur to a drawn item",
      "draw a scaled item with an effect"
    ]
  },
  "author": "dreaming",
  "scope": [
    "imaging"
  ],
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
**Never** render a soft effect (blur, shadow, glow, feather) at a small reference size and let the item's transform enlarge it, because the enlarged result is blocky and its softness changes with the item's scale, so preview and full-size output disagree. Instead read the real pixel scale from the canvas matrix at draw time, build the effect at that scale, and assert that a zero-blur effect keeps a hard edge.
