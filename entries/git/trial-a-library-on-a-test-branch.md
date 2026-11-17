---
{
  "id": "trial-a-library-on-a-test-branch",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "Trial a library inside another app's repository only on a fresh test branch, never on main or the owner's working branch",
  "when": {
    "tasks": [
      "trial a library in another app",
      "integrate the library into a consumer app",
      "bump a dependency to test it"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "Photo-Edit-Toolbox-knowledge, report 2026-11-17, organisation candidate"
    },
    {
      "note": "the owner's rule of 2026-11-17: testing a library inside another app repository starts on a test branch"
    }
  ],
  "evidence": {
    "repos": 1,
    "first": "2026-11-17",
    "last": "2026-11-17"
  }
}
---
**Never** try a library (a new version, a local build) inside another app's repository on `main` or on the owner's own working branch, because the trial edits (dependency bump, adapted `when` branches, test fixes) then mix with the owner's work; instead check the tree is clean, `git pull --ff-only`, and `git checkout -b test/<library>-<version>` from the owner's working branch. Every trial change goes there; nothing is merged or pushed unless the owner asks.
