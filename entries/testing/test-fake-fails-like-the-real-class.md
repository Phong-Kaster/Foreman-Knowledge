---
{
  "id": "test-fake-fails-like-the-real-class",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "A test fake for a dependency that can fail must fail exactly as the real class does (throw, null or swallow), and the test asserts the caller's observable state",
  "when": {
    "paths": [
      "**/src/test/**/*Fake*.kt",
      "**/src/test/**/*.kt"
    ],
    "tasks": [
      "write a fake for a test",
      "write a fake detector for a test",
      "test a failure path",
      "report detection state"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-11-19-4, organisation candidate; repository episode segmenter-failure-must-not-look-like-none-found: the reviewer blocked a task whose fake threw while the real class returned null"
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
**Never** write a fake that fails in a way the real class never does (the fake throws while the real one catches everything and returns null, or the reverse), because the test then exercises a path production never takes: it passes while the real failure is reported as something else, such as "nothing found" instead of "unavailable"; instead:

1. read how the real class fails (does it throw, return null or an empty result, log and swallow?) and make the fake fail the same way;
2. assert the caller's observable state after the failure (the state a user or the UI sees), not only that no exception escaped;
3. if the real class hides a failure that the caller must tell apart from an empty result, fix the real class (rethrow or return a distinct failure value) and keep the fake matching it.
