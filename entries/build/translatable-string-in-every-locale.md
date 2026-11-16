---
{
  "id": "translatable-string-in-every-locale",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "Android: never add a translatable string without its entry in every values-<locale>/strings.xml the app ships",
  "when": {
    "paths": [
      "**/res/values/strings.xml",
      "**/res/values-*/strings.xml"
    ],
    "tasks": [
      "add a string resource",
      "add user-visible text"
    ],
    "errors": [
      "MissingTranslation"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "Foreman-Proving-Ground, report 2026-11-13, repository lesson add-translatable-string-values-strings-xml (lintDebug failed with 4 MissingTranslation errors)"
    },
    {
      "note": "Foreman-Proving-Ground music run 2026-11-16: T-001 added Play / Pause / Next / Previous labels with no German translation; the Reviewer, not the compile step, caught it. The check runs at the Worker's compile step."
    }
  ],
  "evidence": {
    "repos": 1,
    "lint_errors": 4,
    "first": "2026-11-11",
    "last": "2026-11-13"
  },
  "check": "string_in_every_locale"
}
---
**Never** add a translatable string to `values/strings.xml` without adding the same key to every `values-<locale>/strings.xml` the app already has, because lint fails the build with `MissingTranslation`; instead list the app's `values-*` folders first and write each translation in the same change. Do not silence the check (`translatable="false"` on user-visible text, a lint baseline, a suppression).
