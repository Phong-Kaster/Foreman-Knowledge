---
{
  "id": "extend-the-existing-scenario-test",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "Before writing a test for an acceptance scenario, search the tests for one that covers it and extend it; a new copy with fewer assertions is a weaker duplicate",
  "when": {
    "paths": [
      "**/src/test/**/*.kt",
      "**/src/androidTest/**/*.kt"
    ],
    "tasks": [
      "prove a DoD with a test",
      "write a regression test",
      "add a test file"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-11-30, organisation candidate; repository lesson extend-the-existing-scenario-test (a wait test duplicated an existing editor test's scenario with fewer checks, Reviewer MAJOR)"
    }
  ],
  "evidence": {
    "repos": 1,
    "review_findings": 1,
    "first": "2026-11-30",
    "last": "2026-11-30"
  }
}
---
**Never** add a new test class that repeats an existing test's scenario, set-up and fixtures with fewer assertions, because two copies must then be maintained and the weaker one passes where the stronger one would catch the bug (a retry storm, a detector run twice). Instead search the test sources for the scenario's key calls first; if a test exists, add the missing assertions to it, and write a new file only for behaviour nothing covers yet.
