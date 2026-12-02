---
{
  "id": "regression-test-must-fail-on-the-old-code",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "A regression test is done only once it was seen red on the wrong code: name the wrong behaviour it guards, restore the old line once, watch it fail; a guard closing a review finding too",
  "when": {
    "paths": [
      "**/src/test/**/*.kt",
      "**/src/androidTest/**/*.kt",
      "**/test_*.py"
    ],
    "tasks": [
      "write a regression test",
      "add a test seam",
      "fix a bug with a test",
      "write a placement or direction test",
      "close a review finding",
      "add a guard or early return"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), reports 2026-11-19 and 2026-11-19-2, organisation candidates"
    },
    {
      "note": "knowledge-store repository entries off-main-test-passed-by-construction (a thread check observed only through a hook added in the same diff), region-paint-tests-assert-where-and-which-way (mirrored or misplaced paint passed 'pixels changed' tests), preview-done-test-used-invented-preview-edge (an invented scale and a silently skipped empty case)"
    },
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-12-02, organisation candidate; repository lesson review-fix-gets-a-regression-test-that-fails-without-it: review findings closed with a guard and no test"
    }
  ],
  "evidence": {
    "repos": 1,
    "tasks": 7,
    "first": "2026-11-18",
    "last": "2026-12-02"
  }
}
---
**Never** call a regression test done because it passes on the fix, because a test can pass by construction: one that observes the work only through a seam added in the same diff never sees the old code path; one that checks "some pixels changed", a mean shift or a loose box passes on a mirrored or misplaced result; one that skips an empty case silently or uses an invented constant never reaches the case the app hits. Instead:

1. Name the wrong behaviour the test guards, in one sentence.
2. Put the observation where every caller of the risky operation must pass, and assert what the wrong behaviour would change: where, which way, how much, on a fixture the wrong code would fail on.
3. Use the real constants the app uses; make an empty or degenerate case fail, never skip it.
4. Restore the old line once, confirm the test goes red, then remove it again.

**Never** close a review finding with a guard alone (an early return, a value-changed check, a shown-only-while condition), because the next change removes or reorders it and nothing notices. A guard is a fix like any other: write the case that triggers it, assert the outcome, and run it once with the guard removed to see it fail.
