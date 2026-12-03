---
{
  "id": "api-doc-guarantee-checked-against-each-guard",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "Never write a guarantee in API docs ('does nothing before X') from intent; check each named function's guard, document only what the code does, and make a test assert the sentence",
  "when": {
    "paths": [
      "**/*.md",
      "**/*.kt"
    ],
    "tasks": [
      "document a public API",
      "write API docs",
      "document robustness or call order"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-12-03, organisation candidate"
    }
  ],
  "evidence": {
    "repos": 1,
    "first": "2026-12-03",
    "last": "2026-12-03"
  }
}
---
**Never** write a guarantee in API docs or a KDoc ("every call does nothing before the editor is ready", "safe to call twice") from what the code is meant to do, because a consumer relies on the sentence and one function without the guard breaks it. Instead open each function the sentence names, check its guard, document only what the code really does (name the exceptions), and make the robustness test assert the sentence itself, one case per named function.
