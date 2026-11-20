---
{
  "id": "expression-body-test-ends-in-unit",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "A JUnit test written `fun t() = runBlocking { … }` whose block ends in a value-returning call makes JUnit reject the whole class: none of its tests run",
  "when": {
    "errors": [
      "InvalidTestClassError",
      "initializationError",
      "Method should be void"
    ],
    "paths": [
      "**/src/test/**/*Test.kt"
    ],
    "tasks": [
      "write a test with runBlocking",
      "add a new test class"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-11-20, organisation candidate; repository lesson runblocking-test-block-must-end-in-unit: only the Reviewer noticed, from the evidence file"
    }
  ],
  "evidence": {
    "repos": 1,
    "first": "2026-11-20",
    "last": "2026-11-20"
  }
}
---
**Never** end the block of an expression-body test (`fun name() = runBlocking(block = { … })`) with a call that returns a value, because the test method then returns that value, JUnit fails the whole class with `InvalidTestClassError`, and every test in it silently does not run. Instead end the block with `Unit` (or declare `: Unit`), and after adding a test class check the run's test count for it, not only the exit code.
