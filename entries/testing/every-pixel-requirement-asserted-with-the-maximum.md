---
{
  "id": "every-pixel-requirement-asserted-with-the-maximum",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "A requirement stated as 'no pixel' or 'every pixel' is asserted with the maximum (or minimum) over the pixels, never a mean, which a few bad pixels cannot move",
  "when": {
    "paths": [
      "**/src/test/**/*.kt"
    ],
    "tasks": [
      "prove a region stays untouched",
      "prove no pixel clips",
      "write an image regression test"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-12-03-3, organisation candidate; repository lessons dod-proof-follows-the-dod-order-and-measures-the-named-quantity and template-apply-test-loops-every-template-and-checks-colour"
    }
  ],
  "evidence": {
    "repos": 1,
    "occurrences": 3,
    "first": "2026-12-03",
    "last": "2026-12-03"
  }
}
---
**Never** prove a requirement worded 'no pixel …' or 'every pixel …' (none clips, none outside the box changes, every pixel inside moves) with a mean or a count over a large area, because a handful of wrong pixels barely moves the mean and the test passes. Instead assert the worst case: the maximum difference (or the minimum) over exactly the pixels the requirement names, against the requirement's own threshold.
