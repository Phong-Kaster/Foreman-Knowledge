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
      "write or edit Kotlin code"
    ]
  },
  "author": "human",
  "sources": [
    {
      "note": "seeded from the owner's user-level CLAUDE.md rules (ADR-050, plan P2)"
    }
  ]
}
---
**Never** pass a lambda after the closing parenthesis (a trailing lambda), because the owner's style is that every lambda argument is named inside the parentheses; instead write it by name:

- `AnimatedVisibility(visible = finishing, content = { … })`
- `Row(verticalAlignment = …, content = { … })`
- `IconButton(onClick = onUndo, content = { … })`
- `LaunchedEffect(key, block = { … })`, `remember(calculation = { … })`
- `list.forEach(action = { … })`, `x.let(block = { … })`

This holds for composables and plain Kotlin alike. Only a Java method, which cannot take named arguments, gets its lambda positionally — still inside the parentheses.
