---
{
  "id": "proof-test-uses-exact-cases",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "A test proving an acceptance criterion asserts the criterion's exact cases, fixture and definition, through the real path a user uses; a stand-in passes by construction",
  "when": {
    "paths": [
      "**/src/test/**/*.kt",
      "**/src/androidTest/**/*.kt"
    ],
    "tasks": [
      "write a test that proves a DoD criterion",
      "write an acceptance test",
      "prove a DoD with a fixture",
      "write a test with a fake dependency"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "Foreman-Proving-Ground, report 2026-11-13, repository lesson dod-proof-cases-exact-keys"
    },
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-11-30, organisation candidate; repository lesson dod-proof-uses-the-dod-fixture-and-definition (five stand-in proofs blocked in one phase: a made-up input instead of the named fixture, the code's own definition instead of the criterion's, a protected area under a mask already zero, a fake that never reaches the branch)"
    }
  ],
  "evidence": {
    "repos": 2,
    "review_findings": 5,
    "first": "2026-11-13",
    "last": "2026-11-30"
  }
}
---
**Never** prove an acceptance criterion (a DoD `Proof:`) with inputs of your own choosing, or by calling a helper on a precomputed value, because a passing test that checks different cases proves nothing to the Verifier and the task comes back; instead assert every case the criterion lists, with its exact inputs and expected outputs, driven through the same entry point a user would use (key presses or clicks, not the formatting function).

**Never** prove it on a stand-in either: use the fixture the criterion names (not a synthetic one), the criterion's own definition of what is measured (not the one the code computes, or the test agrees with the code by construction), the real production path, and give every fake the input that actually reaches the branch under proof. A check that "protected pixels do not change" under a mask that is already zero there, or with a fake that finds nothing, passes whatever the code does.
