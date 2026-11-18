---
{
  "id": "new-input-joins-every-cache-key",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "A new input that changes the output must join every cache key, change-detection set and 'is anything edited' check of the pipeline, proved end to end",
  "when": {
    "paths": [
      "**/*.kt"
    ],
    "tasks": [
      "add a field to an edit pipeline",
      "add a setting that changes the render",
      "feed a new field into a cached computation"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-11-19-2, organisation candidate; repository episode fix-gaze-did-nothing-at-done-or-in-preview: the field reached the computation but not the render key or the preview key; three reviewer blocks, two extra Workers"
    }
  ],
  "evidence": {
    "repos": 1,
    "tasks": 1,
    "workers": 3,
    "first": "2026-11-18",
    "last": "2026-11-19"
  }
}
---
**Never** add an input to a computation and test only the computation, because the pipeline around it decides whether it runs at all: a render key, a preview cache key or a "did this change" set that lacks the new field keeps serving the old result, so the input does nothing at save time or while the user drags; and widening a shared "anything edited" check can mark an unrelated group as edited. Instead, in the same change:

1. Search for every key, copy, filter and change set the neighbouring inputs appear in, and add the new one to each.
2. Keep each "is this group edited" check scoped to its own group.
3. Prove it end to end: the final output and the live preview both change when only the new input changes.
