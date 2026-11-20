---
{
  "id": "failed-step-never-returns-its-input-as-success",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "A step that fails (out of memory or otherwise) must not swallow the error and return its unedited input: it is cached as a success, and a hiding step then exports what was meant to be hidden",
  "when": {
    "errors": [
      "OutOfMemoryError"
    ],
    "tasks": [
      "add a render step",
      "handle out of memory in a step",
      "add a cached pipeline stage",
      "add a step that hides content (blur, pixelate, redact)"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-11-19-4, organisation candidate; repository lesson degraded-render-result-cached-as-success (reviewer MAJOR, and a 'never throws' KDoc left stale in a later task)"
    },
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-11-20, organisation candidate: a pixelating step caught every exception and returned the clean image, so a failed render exported exactly what the person meant to hide"
    }
  ],
  "evidence": {
    "repos": 1,
    "tasks": 3,
    "first": "2026-11-19",
    "last": "2026-11-20"
  }
}
---
**Never** let a processing step catch `OutOfMemoryError` (or another failure) and return its unedited input as if it had succeeded, because the caller wraps whatever comes back as the edited result and a cache keyed on the requested edit stores it, so every later read, the final save included, reuses a result without the edit while the user believes it was applied. For a step that hides content (pixelate, blur, redact) it is worse: the export then saves exactly what the person meant to hide, and nothing tells them. Instead rethrow, or return an explicit failure value, so the caller maps it to a failed result, shows the failure and caches nothing. When a function documented as "never throws" starts rethrowing, rewrite that doc comment in the same change.
