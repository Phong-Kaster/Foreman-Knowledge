---
{
  "id": "name-every-failure-in-an-expected-red-run",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "When a test run is expected to have known failures, match every failing test name against the allowed list; a count that looks right can hide a real failure",
  "when": {
    "tasks": [
      "run tests with known stale screenshots",
      "review a test run",
      "write evidence for a criterion"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox) repository episode red-dod-test-hidden-among-stale-screenshot-failures: seven failures were taken as the known stale-screenshot set; the seventh was a real acceptance test (Reviewer, blocking)"
    }
  ],
  "evidence": {
    "repos": 1,
    "reviewers_blocked": 1,
    "first": "2026-11-19",
    "last": "2026-11-19"
  }
}
---
**Never** accept a red run as 'the known failures' by its count or its look, because a real failure hides among the allowed ones. Instead match every failing test name against the allowed list one by one, fix any name that is not on it, and check that the passing tests next to it actually assert what they claim.
