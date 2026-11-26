---
{
  "id": "read-an-unfamiliar-api-before-the-first-call",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "Before writing the first call, constant or status name of an unfamiliar library or version, read its real classes from the dependency; names written from memory cost compile rounds",
  "when": {
    "errors": [
      "Unresolved reference",
      "No value passed for parameter",
      "No parameter with name"
    ],
    "tasks": [
      "wire a library task or client for the first time",
      "upgrade a dependency and change its calls",
      "call an API you have not used in this repository",
      "map a library's error codes or statuses to a UI state",
      "wire a third-party SDK"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), repository episode mediapipe-interactive-segmenter-api-guessed: calls into a vision library version written from memory, 8 compile errors over 3 rounds and 57 tool calls"
    },
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-11-26, organisation candidate; repository episode play-asset-pack-fetch-failure-and-guessed-error-codes: error-code constants written from memory cost two compile rounds, and one defined code fell into the catch-all state"
    }
  ],
  "evidence": {
    "repos": 1,
    "tasks": 2,
    "compile_errors": 10,
    "compile_rounds": 5,
    "first": "2026-11-19",
    "last": "2026-11-26"
  }
}
---
**Never** write calls, constants or status names of a library you have not used in this repository (or a new version of one) from memory, because option builders, method names, required parameters and error-code constants differ between versions: a worker wrote a segmenter's options and input from memory (8 compile errors over 3 rounds), and another guessed an SDK's error-code constants (two more compile rounds, and a code the library defines on purpose fell into the catch-all state).

Instead, before the first line:

1. Find a working call in the repository, or read the class's public signatures and constants from the dependency itself (its sources jar, `javap` on the class, or the version's official docs).
2. Write against exactly those names and parameters; when you map the library's error codes or statuses to your own states, list every code it defines and give each a deliberate place, never leave named ones to an `else`.
3. Note the version you read in the commit or report, so the next reader knows which API it matches.

For async calls, see also `async-request-failure-has-its-own-listener`.
