---
{
  "id": "kept-copy-of-a-script-drops-its-extension",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "A copy of a build script kept in the repository for reference or evidence never keeps its script extension: linters and compile checks scan it like real code",
  "when": {
    "errors": [
      "kotlin-no-trailing-lambda"
    ],
    "paths": [
      "**/*.kts",
      "**/*.gradle.kts"
    ],
    "tasks": [
      "keep a copy of an old build script",
      "save a file as evidence",
      "split a module",
      "add a module"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-12-04, organisation candidate; repository episode evidence-copy-of-a-build-script-failed-the-compile-check: a saved copy of an old .gradle.kts failed the compile check of every module"
    }
  ],
  "evidence": {
    "repos": 1,
    "tasks": 1,
    "first": "2026-12-03",
    "last": "2026-12-03"
  }
}
---
**Never** save a copy of a build script (or any source file) inside the repository under its real extension (`.kts`, `.gradle.kts`, `.kt`) to keep it for reference or as evidence, because style checks, linters and compile checks scan every file with that extension in the tree, and the copy fails them for every module while the real files are fine. Instead save it with a plain-text extension (`old-build.gradle.kts.txt`), keep it outside the repository, or quote the relevant lines in the evidence note.
