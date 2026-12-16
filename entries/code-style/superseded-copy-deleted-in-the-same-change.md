---
{
  "id": "superseded-copy-deleted-in-the-same-change",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "Never copy a class or function to add one parameter and leave the original with no callers; change it in place or delete the old one in the same change",
  "when": {
    "tasks": [
      "extend an existing step with a new parameter",
      "replace a class with a variant",
      "widen a shared helper to a second caller"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-11-20-2, organisation candidate; repository lesson superseded-copy-deleted-in-the-same-change (Reviewer, MAJOR)"
    }
  ],
  "evidence": {
    "repos": 1,
    "review_findings": 1,
    "first": "2026-11-20",
    "last": "2026-11-20"
  }
}
---
**Never** copy a class or function to add one parameter and leave the original behind with no callers, because a later fix lands in the wrong copy and the dead code reads as live API. Instead change the original in place, or delete it in the same change; search for the old name and fix every design note that names it or that the change makes false, and delete every old comment that does.
