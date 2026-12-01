---
{
  "id": "stacked-warp-steps-share-one-fold-bound",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "A per-step bound that keeps a warp from folding holds per step only: two steps moving the same pixels the same way add their slopes; cap the sum and test every such pair",
  "when": {
    "paths": [
      "**/*Warp*.kt",
      "**/*Reshape*.kt"
    ],
    "tasks": [
      "add a warp step to a pipeline",
      "chain two reshapes",
      "bound a warp so it does not fold"
    ]
  },
  "author": "dreaming",
  "scope": [
    "imaging"
  ],
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-12-01-2, organisation candidate"
    }
  ],
  "evidence": {
    "repos": 1,
    "first": "2026-12-01",
    "last": "2026-12-01"
  }
}
---
**Never** treat a per-step bound that keeps a geometric warp from folding (a displacement slope below 1) as safe for the whole pipeline, because two steps that move the same pixels in the same direction add their slopes and fold together. Instead cap the sum, or cap the later step by the room the earlier one left, and test every pair of steps that act on the same region in the same direction; pairs that act in different regions or in opposite directions cannot fail that test, so they prove nothing.
