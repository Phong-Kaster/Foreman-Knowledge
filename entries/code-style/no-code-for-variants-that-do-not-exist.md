---
{
  "id": "no-code-for-variants-that-do-not-exist",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "Never write branches or helpers for enum variants that do not exist yet; add a variant's code and tests together with its entry",
  "when": {
    "tasks": [
      "add an enum",
      "add a tool with one style now and more later",
      "prepare for a future variant"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-11-20, organisation candidate: a one-entry enum carried branches and helpers for variants not yet added"
    }
  ],
  "evidence": {
    "repos": 1,
    "first": "2026-11-20",
    "last": "2026-11-20"
  }
}
---
**Never** write code paths for enum variants that do not exist yet (a one-entry enum with branches and helpers for others), because they never run, no test reaches them, and they break unseen when the variant arrives. Instead write only the code the existing entries use, and add a new variant's code and tests in the same change as its entry.
