---
{
  "id": "no-hardcoded-user-facing-text",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "Android Compose: never write text a person reads in Kotlin; every label, title and contentDescription comes from string resources",
  "when": {
    "paths": [
      "**/*.kt"
    ],
    "tasks": [
      "add a screen or a component",
      "add user-visible text",
      "add a button or an icon"
    ],
    "errors": [
      "is written in Kotlin: put it in res/values/strings.xml"
    ]
  },
  "author": "dreaming",
  "check": "hardcoded_ui_string",
  "sources": [
    {
      "note": "Foreman-Proving-Ground music run 2026-11-16, T-001: `val playLabel = if (playing) \"Pause\" else \"Play\"` and `description = \"Previous\"` in MusicFragment; the rule was in the Worker's Brief (ignored), the Phase 1 Reviewer sent the task back"
    },
    {
      "note": "Foreman-Proving-Ground PR #4 (Dreaming, merged 2026-11-16): repository lesson add-translatable-string-values-strings-xml widened to button labels and contentDescription"
    }
  ],
  "evidence": {
    "repos": 1,
    "review_findings": 1,
    "first": "2026-11-16",
    "last": "2026-11-16"
  }
}
---
**Never** write words a person reads as a string literal in Kotlin — `Text("Play")`, `contentDescription = "Close"`, `val playLabel = if (playing) "Pause" else "Play"` — because no translation can reach them and the screen shows English in every language; instead add each one to `res/values/strings.xml` and every `values-<locale>/strings.xml` the app has, and read it with `stringResource(R.string.…)` (pass an `@StringRes Int` into a component, not a `String`, when the caller chooses the text). A `@Preview`'s sample text and a test's expected text are fine.
