---
{
  "id": "one-test-per-branch-of-a-bound-or-fallback",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "Code that takes the larger of two bounds or falls back to a second rule needs one test per branch in which only that branch decides the result, just inside and outside the floor",
  "when": {
    "paths": [
      "**/src/test/**/*.kt"
    ],
    "tasks": [
      "test a max or min of two bounds",
      "test a fallback rule",
      "test a floor or a cap"
    ]
  },
  "author": "dreaming",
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
**Never** test code that takes the larger of two bounds (or falls back to a second rule) only with cases one branch decides, because deleting the other branch or reverting the changed line leaves every test green. Instead write one test per branch in which only that branch decides the result, with cases just inside and just outside the floor, and check that the fixture does not zero the input the branch reads.
