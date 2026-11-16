---
{
  "id": "proof-test-uses-exact-cases",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "A test proving an acceptance criterion asserts the criterion's exact cases, through the entry point a user uses",
  "when": {
    "paths": [
      "**/src/test/**/*.kt",
      "**/src/androidTest/**/*.kt"
    ],
    "tasks": [
      "write a test that proves a DoD criterion",
      "write an acceptance test"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "Foreman-Proving-Ground, report 2026-11-13, repository lesson dod-proof-cases-exact-keys"
    }
  ],
  "evidence": {
    "repos": 1,
    "first": "2026-11-13",
    "last": "2026-11-13"
  }
}
---
**Never** prove an acceptance criterion (a DoD `Proof:`) with inputs of your own choosing, or by calling a helper on a precomputed value, because a passing test that checks different cases proves nothing to the Verifier and the task comes back; instead assert every case the criterion lists, with its exact inputs and expected outputs, driven through the same entry point a user would use (key presses or clicks, not the formatting function).
