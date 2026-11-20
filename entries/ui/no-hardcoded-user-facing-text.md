---
{
  "id": "no-hardcoded-user-facing-text",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "Android Compose: never write text a person reads in Kotlin, not even as a placeholder for a later task; every label, title and contentDescription comes from string resources",
  "when": {
    "paths": [
      "**/*.kt"
    ],
    "tasks": [
      "add a screen or a component",
      "add user-visible text",
      "add a button or an icon",
      "add a placeholder control for a later task"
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
    },
    {
      "note": "Foreman-Proving-Ground report 2026-11-16-3, organisation candidate: the hardcoded labels were left as placeholders 'for a later task' with a TODO"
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
**Never** write words a person reads as a string literal in Kotlin — `Text("Play")`, `contentDescription = "Close"`, `val playLabel = if (playing) "Pause" else "Play"` — not even as a placeholder with a TODO for a later task, because no translation can reach them, TalkBack and every translated locale stay in the source language, and lint or review fails the change that carries them; instead add each one to `res/values/strings.xml` and every `values-<locale>/strings.xml` the app has, in the same change, and read it with `stringResource(R.string.…)` (pass an `@StringRes Int` into a component, not a `String`, when the caller chooses the text). A `@Preview`'s sample text and a test's expected text are fine.
