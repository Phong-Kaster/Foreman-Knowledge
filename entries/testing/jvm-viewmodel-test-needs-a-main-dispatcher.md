---
{
  "id": "jvm-viewmodel-test-needs-a-main-dispatcher",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "A ViewModel tested on the plain JVM must not launch on an unreplaced Dispatchers.Main, or the test dies with 'Module with the Main dispatcher had failed to initialize'",
  "when": {
    "errors": [
      "Module with the Main dispatcher had failed to initialize"
    ],
    "paths": [
      "**/*ViewModel.kt",
      "**/src/test/**/*.kt"
    ],
    "tasks": [
      "add a ViewModel with a JVM test"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "Foreman-Proving-Ground, repository lesson viewmodel-launch-needs-explicit-dispatcher-on-jvm"
    }
  ],
  "evidence": {
    "repos": 1,
    "first": "2026-11-16",
    "last": "2026-11-16"
  }
}
---
**Never** let a ViewModel that a plain JVM test constructs call `viewModelScope.launch(...)` on the default Main dispatcher without the test replacing Main, because there is no Android main looper on the JVM and the test fails with "Module with the Main dispatcher had failed to initialize"; instead, when the build has `kotlinx-coroutines-test`, call `Dispatchers.setMain(...)` in the test's setup (and `resetMain()` after), and when it does not, follow the project's ViewModels and launch on an explicit or injected non-Main dispatcher.
