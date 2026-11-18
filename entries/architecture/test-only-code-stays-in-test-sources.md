---
{
  "id": "test-only-code-stays-in-test-sources",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "Never leave a function, constant or table in main sources that only tests read; keep the test oracle in the test source set or give it a real caller",
  "when": {
    "paths": [
      "**/src/main/**/*.kt",
      "**/src/test/**/*.kt"
    ],
    "tasks": [
      "write a test oracle",
      "add a feature with tests",
      "add a helper for a test"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-11-19-2, organisation candidate; repository lesson test-only-helpers-stay-in-test-sources: reviewers flagged test-only production code as MAJOR in four tasks"
    }
  ],
  "evidence": {
    "repos": 1,
    "tasks": 4,
    "first": "2026-11-17",
    "last": "2026-11-19"
  }
}
---
**Never** put a function, constant or table in the main sources only so a test can read it, because a reviewer flags it as dead production code, and a copy of the real formula can drift from what the code actually does while the test keeps passing against the copy; instead keep the oracle as a private helper in the test source set, or derive the production code from the table so it has a real caller. Before finishing, search the main sources for every new public name and check that something other than a test uses it.
