---
{
  "id": "kotlin-no-trailing-lambda",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "Kotlin: pass every lambda argument by name inside the parentheses, never as a trailing lambda",
  "when": {
    "paths": [
      "**/*.kt",
      "**/*.kts"
    ],
    "tasks": [
      "write or edit Kotlin code",
      "add a dependency-injection module or definition"
    ],
    "errors": [
      "Named arguments are prohibited for non-Kotlin functions",
      "trailing lambda after"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "seeded from the owner's user-level CLAUDE.md rules (ADR-050, plan P2)"
    },
    {
      "note": "Foreman-Proving-Ground Calculator run 2026-11-13: 5 trailing lambdas in CalculatorKeypad.kt reached review; a Worker broke a test's compile twice by naming a Java method's arguments"
    },
    {
      "note": "Foreman-Proving-Ground Tip run 2026-11-16 (repository lesson trailing-lambda-in-koin-and-test-modules): two Workers copied the trailing module/viewModel form of older lines and were refused by the compile check"
    }
  ],
  "evidence": {
    "repos": 1,
    "workers": 3,
    "compile_errors": 2,
    "compile_check_refusals": 2,
    "first": "2026-11-13",
    "last": "2026-11-16"
  },
  "check": "trailing_lambda"
}
---
**Never** pass a lambda after the closing parenthesis (a trailing lambda), because the owner's style is that every lambda argument is named inside the parentheses; instead write it by name:

- `AnimatedVisibility(visible = finishing, content = { … })`
- `Row(verticalAlignment = …, content = { … })`
- `IconButton(onClick = onUndo, content = { … })`
- `LaunchedEffect(key, block = { … })`, `remember(calculation = { … })`
- `list.forEach(action = { … })`, `x.let(block = { … })`

This holds for composables and plain Kotlin alike. Only a Java method, which cannot take named arguments, gets its lambda positionally — still inside the parentheses.

**Never** pass a Java method's arguments by name either (Robolectric, `ActivityScenario`, AndroidX Test): the compile fails with "Named arguments are prohibited for non-Kotlin functions". Keep them positional, the lambda included.

**Never** copy the trailing form of the older lines around you: DSL builders are trailing lambdas too, and existing dependency-injection modules often still use them, so a new line copied from them is refused. Name the builder's lambda: `module(moduleDeclaration = { … })`, `viewModel(definition = { … })`, `single(definition = { … })`, `factory(definition = { … })`.

Checked by script: `knowledge.py check` flags a trailing lambda in any line a Worker adds.
