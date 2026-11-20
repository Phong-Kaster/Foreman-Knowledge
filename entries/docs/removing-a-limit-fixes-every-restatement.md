---
{
  "id": "removing-a-limit-fixes-every-restatement",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "When a fix removes a documented limitation, search every doc, changelog and doc comment for the limit's wording and fix each hit in the same change",
  "when": {
    "paths": [
      "**/*.md"
    ],
    "tasks": [
      "fix a documented limitation",
      "remove a known limitation",
      "update docs after a behaviour change"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox) repository lesson removing-a-documented-limit-updates-every-restatement (Reviewer, CRITICAL): one doc section's limit bullet was removed while a field table and a design note still stated it"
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
**Never** remove a limitation from one doc section and leave the same claim elsewhere, because readers find the stale copy and reviewers block the change. Instead search the limit's key words across the docs, the changelog and the doc comments, and fix every hit in the same change; a row or link that points to a deleted section is a hit too. This is the removal side of new-public-member-updates-its-docs.
