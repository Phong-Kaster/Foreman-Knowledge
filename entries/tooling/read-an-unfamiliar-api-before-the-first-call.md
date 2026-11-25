---
{
  "id": "read-an-unfamiliar-api-before-the-first-call",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "Before writing the first call into an unfamiliar library or library version, read its real signatures from the dependency; calls written from memory cost compile rounds",
  "when": {
    "errors": [
      "Unresolved reference",
      "No value passed for parameter",
      "No parameter with name"
    ],
    "tasks": [
      "wire a library task or client for the first time",
      "upgrade a dependency and change its calls",
      "call an API you have not used in this repository"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), repository episode mediapipe-interactive-segmenter-api-guessed: calls into a vision library version written from memory, 8 compile errors over 3 rounds and 57 tool calls"
    }
  ],
  "evidence": {
    "repos": 1,
    "tasks": 1,
    "compile_errors": 8,
    "compile_rounds": 3,
    "first": "2026-11-19",
    "last": "2026-11-19"
  }
}
---
**Never** write calls into a library you have not used in this repository (or a new version of one) from memory, because option builders, method names and required parameters differ between versions: a worker wrote a segmenter's options and input from memory, and methods that do not exist plus a missing required parameter cost 8 compile errors over 3 rounds.

Instead, before the first line:

1. Find a working call in the repository, or read the class's public signatures from the dependency itself (its sources jar, `javap` on the class, or the version's official docs).
2. Write against exactly those names and parameters.
3. Note the version you read in the commit or report, so the next reader knows which API it matches.
