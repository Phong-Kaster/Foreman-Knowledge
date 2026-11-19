---
{
  "id": "failed-step-never-returns-its-input-as-success",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "A step that runs out of memory must not swallow the error and return its unedited input: a cache keyed on the requested edit then stores the wrong result as a success",
  "when": {
    "errors": [
      "OutOfMemoryError"
    ],
    "tasks": [
      "add a render step",
      "handle out of memory in a step",
      "add a cached pipeline stage"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-11-19-4, organisation candidate; repository lesson degraded-render-result-cached-as-success (reviewer MAJOR, and a 'never throws' KDoc left stale in a later task)"
    }
  ],
  "evidence": {
    "repos": 1,
    "tasks": 2,
    "first": "2026-11-19",
    "last": "2026-11-19"
  }
}
---
**Never** let a processing step catch `OutOfMemoryError` (or another failure) and return its unedited input as if it had succeeded, because the caller wraps whatever comes back as the edited result and a cache keyed on the requested edit stores it, so every later read, the final save included, reuses a result without the edit while the user believes it was applied; instead rethrow, or return an explicit failure value, so the caller reports the failure and caches nothing. When a function documented as "never throws" starts rethrowing, rewrite that doc comment in the same change.
