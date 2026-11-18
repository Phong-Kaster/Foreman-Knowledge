---
{
  "id": "find-a-symbol-by-search-not-a-guessed-file-name",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "Find a helper by searching its name, never by a file name guessed from a sibling; read a file of several hundred lines in parts",
  "when": {
    "errors": [
      "File does not exist",
      "Path does not exist"
    ],
    "tasks": [
      "find a helper or class",
      "read a large source file"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), repository lesson reshape-grep-before-read (passes the tier test once its paths are removed)"
    }
  ],
  "evidence": {
    "repos": 1,
    "tasks": 2,
    "first": "2026-11-17",
    "last": "2026-11-18"
  }
}
---
**Never** open a helper by a file name guessed from a sibling (`FooMirrors.kt` because `BarMirrors.kt` exists), because file names do not always follow the feature they serve, and every failed read is a lost call: Workers of two tasks lost calls on files that did not exist. Instead search the source tree for the function or object name and open the file the search returns. A file of several hundred lines or more is read in parts (offset and limit) around the line the search found, not whole.
