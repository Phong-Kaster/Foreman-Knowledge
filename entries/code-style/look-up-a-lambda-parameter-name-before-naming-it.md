---
{
  "id": "look-up-a-lambda-parameter-name-before-naming-it",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "When passing a lambda by name, read the real parameter name (remember: calculation, LaunchedEffect: block, DisposableEffect: effect); import compose-test helpers explicitly",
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
      "call a library API"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-11-20-2, organisation candidate; repository lessons compose-lambda-names-and-test-imports and episode mediapipe-interactive-segmenter-api-guessed (8 compile errors over 3 rounds from calls written from memory)"
    }
  ],
  "evidence": {
    "repos": 1,
    "tasks": 4,
    "first": "2026-11-17",
    "last": "2026-11-20"
  }
}
---
**Never** guess a lambda parameter's name when you pass it by name, and never write a library call from memory, because each guess costs a compile round and a generic hint (`content = { }`) is right only for some calls. Instead read the signature first: `remember(key, calculation = { … })`, `LaunchedEffect(key, block = { … })`, `DisposableEffect(key, effect = { … onDispose(onDisposeEffect = { … }) })`, `composeTestRule.setContent(composable = { … })`. Import compose-test helpers (`assertExists`, `assertDoesNotExist`, `click`) explicitly from `androidx.compose.ui.test`.
