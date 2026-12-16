---
{
  "id": "new-public-member-updates-its-docs",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "A new public field, parameter or member updates, in the same change, the API reference, the changelog and every doc list naming its neighbours",
  "when": {
    "paths": [
      "**/src/main/**/*.kt",
      "**/docs/**/*.md",
      "**/CHANGELOG.md"
    ],
    "tasks": [
      "add a field to a public class",
      "add a parameter to a public function",
      "add a public API",
      "extend shared code to a second caller"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-11-19-3, organisation candidate; repository lesson new-public-member-reaches-every-doc-list: stale or missing lists flagged in six tasks"
    }
  ],
  "evidence": {
    "repos": 1,
    "tasks": 6,
    "first": "2026-11-18",
    "last": "2026-11-19"
  }
}
---
**Never** add a public property, field, constant or function parameter and update only one doc, because reviewers block stale lists: log text that still names only the first tool after a second joined, a public constant missing from the API reference and the changelog. Instead, in the same change:

1. Search for a neighbouring field's or tool's name across the API reference, the docs and the changelog.
2. Add the new member wherever its neighbours are listed. An old comment or KDoc the change makes untrue is deleted, never extended (`code-style/no-comment-in-code`).
3. If the member does not need to be public, make it private instead.
