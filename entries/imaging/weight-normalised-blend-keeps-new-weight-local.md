---
{
  "id": "weight-normalised-blend-keeps-new-weight-local",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "In a warp or blend normalised by total weight, a new contributor with weight everywhere dilutes every other one; keep its weight local and test it combined",
  "when": {
    "tasks": [
      "add a warp or reshape",
      "add a contributor to a weighted blend",
      "combine several image effects"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-11-18, organisation candidate; repository episode ratio-rows-blocked-by-review-on-three-points"
    }
  ],
  "evidence": {
    "repos": 1,
    "reviewer_blocks": 1,
    "first": "2026-11-18",
    "last": "2026-11-18"
  },
  "scope": [
    "imaging"
  ]
}
---
**Never** give a new contributor to a warp or blend weight over the whole image (every landmark, a wide band or lattice) when the combination divides by the total weight, because that total then grows everywhere and every other contributor shows only a fraction of its move: existing effects were weakened to a fraction of their strength with the new one on, and two new ones roughly halved each other, until a Reviewer blocked it. Instead keep the new contributor's weight local to the region it moves, and add a test that turns it on together with an existing contributor and asserts the existing one still reaches its full move.
