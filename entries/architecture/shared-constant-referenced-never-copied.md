---
{
  "id": "shared-constant-referenced-never-copied",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "Never redeclare a shared constant (an index, a neutral value) as a private or test-local copy; reference its one definition and add a missing one there",
  "when": {
    "paths": [
      "**/*.kt"
    ],
    "tasks": [
      "use a landmark or index constant",
      "write a test that needs a library constant",
      "add a neutral or default value"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-12-01, organisation candidate; repository lesson core-constants-referenced-never-copied"
    }
  ],
  "evidence": {
    "repos": 1,
    "first": "2026-12-01",
    "last": "2026-12-01"
  }
}
---
**Never** redeclare a shared constant (a landmark index, the neutral value of a setting) as a private or test-local copy, because copies drift and a test built on one stays green while it checks something else. Instead reference the single definition, and when it does not exist yet, add it there rather than beside the code that needs it.
