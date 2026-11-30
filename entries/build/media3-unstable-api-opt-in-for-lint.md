---
{
  "id": "media3-unstable-api-opt-in-for-lint",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "media3 @UnstableApi needs androidx.annotation.OptIn (not kotlin.OptIn), and SessionResult errors need SessionError codes, or lint fails",
  "when": {
    "errors": [
      "UnsafeOptInUsageError",
      "WrongConstant"
    ],
    "paths": [
      "**/*.kt"
    ],
    "tasks": [
      "use media3",
      "add a media session or player"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "Foreman-Proving-Ground, repository lesson media3-unstableapi-needs-androidx-optin (music run)"
    }
  ],
  "evidence": {
    "repos": 1,
    "first": "2026-11-16",
    "last": "2026-11-16"
  },
  "scope": [
    "media3"
  ]
}
---
**Never** use a media3 `@UnstableApi` declaration without `@androidx.annotation.OptIn(markerClass = [UnstableApi::class])` on the class, and never build a `SessionResult` from the deprecated `RESULT_ERROR_*` constants, because Android lint fails with `UnsafeOptInUsageError` (it does not accept `kotlin.OptIn`) and `WrongConstant` even though the code compiles; instead use the androidx `OptIn` and the `SessionError.*` codes.
