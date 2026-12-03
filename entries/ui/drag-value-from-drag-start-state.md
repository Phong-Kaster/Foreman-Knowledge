---
{
  "id": "drag-value-from-drag-start-state",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "A value updated on every drag step is recomputed from the state remembered at drag start plus the total drag, never round-tripped from the previous step",
  "when": {
    "paths": [
      "**/*.kt"
    ],
    "tasks": [
      "add a drag, pinch or rotate gesture",
      "move or scale an item by dragging"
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
**Never** update a dragged value (position, scale, angle) by applying each step's delta to the value the previous step produced after it went through a conversion, clamp or rounding, because the error of each round trip adds up: the item drifts, sticks at a clamp or jumps. Instead remember the state at drag start and recompute the value each step from that state plus the total drag so far. (Expensive derived output during the drag follows no-heavy-work-in-composition.)
