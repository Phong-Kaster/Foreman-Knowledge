---
{
  "id": "removing-a-limit-fixes-every-restatement",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "When a change removes a documented limit, fills an empty stub, or changes what a callback, parameter or public function does, grep the old wording in every doc, changelog and KDoc and fix each hit",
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
      "change what a parameter means",
      "fill an empty stub",
      "change what a public function returns"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox) repository lesson removing-a-documented-limit-updates-every-restatement (Reviewer, CRITICAL): one doc section's limit bullet was removed while a field table and a design note still stated it"
    },
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-12-02, organisation candidate: a fix changed when a callback fires and left KDocs describing the old timing"
    },
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-12-03, organisation candidate: a filled stub and a changed return left 'empty for now' wording in docs, KDocs and earlier changelog entries"
    }
  ],
  "evidence": {
    "repos": 1,
    "reviewers_blocked": 1,
    "first": "2026-11-19",
    "last": "2026-12-03"
  }
}
---
**Never** change a documented behaviour in one place and leave the old claim elsewhere, because readers find the stale copy and reviewers block the change. That covers removing a limitation, a fix that changes when a callback fires or what a parameter means, and a change that fills an empty stub or changes what an existing public function returns. Instead search the old wording's key words across the docs, the changelog and the comments already in the code, and fix every hit in the same change (a comment is deleted, never rewritten: `code-style/no-comment-in-code`); for a filled stub also search for "empty", "yet", "for now" and "still" beside the names touched. A row or link that points to a deleted section is a hit too. Every task writes its own changelog line. This is the removal side of new-public-member-updates-its-docs.
