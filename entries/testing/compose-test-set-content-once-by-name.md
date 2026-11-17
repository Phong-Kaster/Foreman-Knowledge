---
{
  "id": "compose-test-set-content-once-by-name",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "Compose tests: the test rule's setContent parameter is `composable`, so write setContent(composable = { ... }), and call it once per test",
  "when": {
    "errors": [
      "No parameter with name 'content' found",
      "No value passed for parameter 'composable'",
      "has already set content"
    ],
    "paths": [
      "**/src/test/**/*.kt",
      "**/src/androidTest/**/*.kt"
    ],
    "tasks": [
      "write a Compose UI test",
      "write a screenshot test"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "Photo-Edit-Toolbox-knowledge, report 2026-11-17, organisation candidate; repository lessons sample-set-content-parameter-is-composable and call-compose-setcontent-twice-one-sample"
    }
  ],
  "evidence": {
    "repos": 1,
    "workers": 2,
    "compile_errors": 3,
    "first": "2026-11-17",
    "last": "2026-11-17"
  }
}
---
**Never** write `composeTestRule.setContent(content = { ... })`, because the parameter of `ComposeContentTestRule.setContent` is named `composable` and the compile fails with "No parameter with name 'content' found"; the trailing form `setContent { ... }` breaks the by-name lambda rule. Instead write `setContent(composable = { ... })`. When a hint suggests a parameter name, look up the real one rather than guessing.

**Never** call `setContent` twice in one test, because the rule fails with "has already set content"; a test that needs a fresh screen several times is split into one test per case.
