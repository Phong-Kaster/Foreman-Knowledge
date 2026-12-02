---
{
  "id": "pair-with-a-lambda-built-without-infix-to",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "Under the no-trailing-lambda rule, `\"name\" to { ... }` puts a lambda after an infix call; build the pair with Pair(\"name\", { ... }) or a small named type",
  "when": {
    "paths": [
      "**/*.kt",
      "**/*.kts"
    ],
    "tasks": [
      "write a table of named lambdas",
      "write a parameterised test",
      "build a map of actions"
    ],
    "errors": [
      "trailing lambda after `to`"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-12-02, organisation candidate"
    }
  ],
  "evidence": {
    "repos": 1,
    "first": "2026-12-02",
    "last": "2026-12-02"
  }
}
---
**Never** build a pair or a table row as `"name" to { … }`, because the lambda follows an infix call and the no-trailing-lambda rule flags it like any trailing lambda. Instead write `Pair("name", { … })`, or better a small named type (`data class Case(val name: String, val run: () -> Unit)`) constructed by name: `Case(name = "…", run = { … })`. In a table of rows, name each row's lambda rather than passing it by position. This is a corner of kotlin-no-trailing-lambda.
