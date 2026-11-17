---
{
  "id": "new-public-enum-entry-breaks-consumers",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "Adding an entry to a library's public enum breaks every consumer's exhaustive `when` and `.entries` loop; say how to adapt in the changelog",
  "when": {
    "errors": [
      "'when' expression must be exhaustive"
    ],
    "tasks": [
      "add an enum entry to the public API",
      "integrate the library into a consumer app"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "Photo-Edit-Toolbox-knowledge, repository episode new-face-reshape-entries-broke-consumer-when (5 compile errors and 1 test failure in a consumer app)"
    }
  ],
  "evidence": {
    "repos": 1,
    "compile_errors": 5,
    "first": "2026-11-17",
    "last": "2026-11-17"
  }
}
---
**Never** add an entry to a library's public enum as if it were a compatible change, because a consumer app that lists the entries in `when` blocks stops compiling ("'when' expression must be exhaustive"), and its tests that loop over the library's `.entries` meet values the app never handles; instead mark it as a breaking change in the changelog and the integration guide: the consumer adds a branch per new entry, chooses for each one to show it (label, icon, every language) or hide it (an explicit list of its own), and loops its tests over its own list, not the library's `.entries`.
