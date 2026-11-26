---
{
  "id": "gradle-kts-java-api-lambda-wrapped-in-sam",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "Under the by-name lambda rule, Gradle's Java APIs in a .gradle.kts refuse named arguments: pass the lambda positionally inside the parentheses, wrapped in its SAM type (Action, Transformer)",
  "when": {
    "errors": [
      "Named arguments are prohibited for non-Kotlin functions",
      "Named arguments are not allowed for non-Kotlin functions",
      "Cannot infer type for type parameter",
      "No parameter with name 'transform' found",
      "No value passed for parameter 'transformer'"
    ],
    "paths": [
      "**/*.gradle.kts"
    ],
    "tasks": [
      "register a Gradle task",
      "add a Sync or Copy task",
      "add a generated source or asset folder",
      "edit a Gradle Kotlin script"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-11-26, organisation candidate; repository lessons gradle-kts-java-api-lambdas-as-action and r8-keep-check-reads-seeds-txt: one task took three attempts, each breaking the build script's compile a new way (a named Provider.map, a Provider passed where a path was expected, the register<Sync> overload); a second task hit the same error"
    }
  ],
  "evidence": {
    "repos": 1,
    "tasks": 2,
    "worker_attempts": 3,
    "first": "2026-11-24",
    "last": "2026-11-26"
  }
}
---
**Never** pass a lambda to a Gradle API in a `.gradle.kts` by name (`map(transform = { ... })`, `register(name, configurationAction = { ... })`) or as a trailing block, because `tasks.register`, `doLast`, `Provider.map` and most task-type configuration methods are Java methods: the compiler refuses named arguments, and the bare lambda overloads often fail type inference. One task took three attempts, each breaking the script's compile a new way.

Instead pass the lambda positionally inside the parentheses, wrapped in its SAM type, which satisfies `kotlin-no-trailing-lambda`:

- `tasks.register<Task>("name", Action<Task>({ ... }))`
- `tasks.register<Sync>("name", Action<Sync>({ ... }))`
- `doLast(Action<Task>({ ... }))`
- `provider.map(Transformer({ ... }))`

Copy the shape of a task already in the script that compiles, and compile the script after each change.
