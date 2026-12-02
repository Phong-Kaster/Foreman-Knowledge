---
{
  "id": "removing-a-limit-fixes-every-restatement",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "When a fix removes a documented limit or changes when a callback fires or what a parameter means, grep the old wording in every doc, changelog and KDoc and fix each hit in the same change",
  "when": {
    "paths": [
      "**/*.md",
      "**/*.kt"
    ],
    "tasks": [
      "fix a documented limitation",
      "remove a known limitation",
      "update docs after a behaviour change",
      "change when a callback fires",
      "change what a parameter means"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox) repository lesson removing-a-documented-limit-updates-every-restatement (Reviewer, CRITICAL): one doc section's limit bullet was removed while a field table and a design note still stated it"
    },
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-12-02, organisation candidate: a fix changed when a callback fires and left KDocs describing the old timing"
    }
  ],
  "evidence": {
    "repos": 1,
    "reviewers_blocked": 1,
    "first": "2026-11-19",
    "last": "2026-12-02"
  }
}
---
**Never** change a documented behaviour in one place and leave the old claim elsewhere, because readers find the stale copy and reviewers block the change. That covers removing a limitation, and also a fix that changes when a callback fires or what a parameter means. Instead search the old wording's key words across the docs, the changelog and the doc comments (KDoc), and fix every hit in the same change; a row or link that points to a deleted section is a hit too. A rewritten KDoc keeps its author tag. This is the removal side of new-public-member-updates-its-docs.
