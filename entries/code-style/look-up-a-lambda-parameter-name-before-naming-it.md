---
{
  "id": "look-up-a-lambda-parameter-name-before-naming-it",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "When passing an argument by name, read the real parameter name (remember: calculation, LaunchedEffect: block, CharSequence.repeat: n); import compose-test helpers explicitly",
  "when": {
    "errors": [
      "No value passed for parameter 'onDisposeEffect'",
      "No parameter with name",
      "Unresolved reference 'assertExists'",
      "Unresolved reference 'assertDoesNotExist'",
      "Unresolved reference 'click'"
    ],
    "paths": [
      "**/*.kt"
    ],
    "tasks": [
      "write a composable without trailing lambdas",
      "write a Compose UI test",
      "call a library API",
      "call a standard-library function with named arguments"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-11-20-2, organisation candidate; repository lessons compose-lambda-names-and-test-imports and episode mediapipe-interactive-segmenter-api-guessed (8 compile errors over 3 rounds from calls written from memory)"
    },
    {
      "note": "Foreman-Proving-Ground, report 2026-11-27, organisation candidate: `\"x\".repeat(times = 200)` failed to compile ('No parameter with name times found'); the parameter is `n`"
    }
  ],
  "evidence": {
    "repos": 2,
    "tasks": 5,
    "first": "2026-11-17",
    "last": "2026-11-27"
  }
}
---
**Never** guess a parameter's name when you pass it by name (a lambda or a plain value, the Kotlin standard library included), and never write a library call from memory, because each guess costs a compile round and a generic hint (`content = { }`) is right only for some calls. Instead read the signature first: `remember(key, calculation = { … })`, `LaunchedEffect(key, block = { … })`, `DisposableEffect(key, effect = { … onDispose(onDisposeEffect = { … }) })`, `composeTestRule.setContent(composable = { … })`, `"x".repeat(n = 200)` (not `times`). Import compose-test helpers (`assertExists`, `assertDoesNotExist`, `click`) explicitly from `androidx.compose.ui.test`.
