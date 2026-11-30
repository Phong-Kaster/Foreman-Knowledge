---
{
  "id": "fixed-shape-text-uses-a-root-locale",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "Format fixed-shape text (a time like m:ss, an id, a code) with Locale.ROOT or padStart, never String.format without a locale: the phone's language decides the digits",
  "when": {
    "errors": [
      "DefaultLocale"
    ],
    "paths": [
      "**/*.kt"
    ],
    "tasks": [
      "format a number or time as text",
      "write a formatting helper",
      "show a timer or seek-bar time"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "Foreman-Proving-Ground, report 2026-11-27, organisation candidate; repository episode duration-format-device-locale-digits (Phase 1 Reviewer blocked, MAJOR; a fix Worker pinned Locale.ROOT)"
    }
  ],
  "evidence": {
    "repos": 1,
    "review_findings": 1,
    "first": "2026-11-27",
    "last": "2026-11-27"
  }
}
---
**Never** format fixed-shape text (a time like `m:ss`, an id, a code) with `String.format(...)` or `"%d:%02d".format(...)` without a locale, because the device language decides the digits (ar, fa, mr print their own) and JVM tests run in the build machine's language, so they pass while the phone shows something else; lint only warns (`DefaultLocale`). Instead pass `Locale.ROOT` first (`String.format(Locale.ROOT, "%d:%02d", m, s)`) or build the string with `padStart`. Text meant to follow the user's language (a price, a long date) keeps the user's locale.
