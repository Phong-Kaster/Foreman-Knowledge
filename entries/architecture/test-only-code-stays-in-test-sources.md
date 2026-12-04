---
{
  "id": "test-only-code-stays-in-test-sources",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "Never leave a function, constant, default argument or counter in main sources that only tests rely on, also after a refactor or when a helper is added early for a later task",
  "when": {
    "paths": [
      "**/src/main/**/*.kt",
      "**/src/test/**/*.kt"
    ],
    "tasks": [
      "write a test oracle",
      "add a feature with tests",
      "add a helper for a test",
      "refactor to a new overload",
      "pool buffers",
      "add a parameter with a default value",
      "add a helper for a later task"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-11-19-2, organisation candidate; repository lesson test-only-helpers-stay-in-test-sources: reviewers flagged test-only production code as MAJOR in four tasks"
    },
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-11-19-4, organisation candidate: a refactor left the old overload and a counter read only by tests; the reviewer blocked it although the entry was in the brief"
    },
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-12-01-2, organisation candidate: a default argument only tests relied on"
    },
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-12-04, updated repository lesson test-only-helpers-stay-in-test-sources: helpers added in advance for a later task ended with only tests calling them; the reviewer blocked it and a fix Worker was needed"
    }
  ],
  "evidence": {
    "repos": 1,
    "tasks": 7,
    "first": "2026-11-17",
    "last": "2026-12-03"
  }
}
---
**Never** put a function, constant, table or counter in the main sources only so a test can read it, because a reviewer flags it as dead production code, and a copy of the real formula can drift from what the code actually does while the test keeps passing against the copy; instead keep the oracle as a private helper in the test source set, or derive the production code from the table so it has a real caller.

It also happens in a refactor: when production moves to a new overload or a new path, the old function (or a counter only the old path fed) stays behind with tests as its only callers. Before finishing, search the callers of every function you stopped calling and of every new public name, and delete or move what only tests use.

A default argument that only tests rely on is the same thing: a later production caller that omits it silently gets the old behaviour. Make the parameter required and pass it at every test call site.

Do not add a production helper ahead of time for a later task: if the plan changes, only its tests call it. Add a helper in the task whose production code calls it.
