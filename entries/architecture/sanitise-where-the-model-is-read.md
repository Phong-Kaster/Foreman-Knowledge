---
{
  "id": "sanitise-where-the-model-is-read",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "Never validate a value only in the convenience setter that adds it: public data classes and bulk replace functions reach the same code unchecked",
  "when": {
    "errors": [
      "Cannot round NaN value",
      "IllegalArgumentException"
    ],
    "tasks": [
      "add a public data class",
      "add a setter",
      "add a tool with taps or points",
      "add a bulk replace function"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-11-20, organisation candidate; repository lesson public-data-class-nan-reaches-render-through-change (Reviewer, CRITICAL)"
    }
  ],
  "evidence": {
    "repos": 1,
    "reviewers_blocked": 1,
    "first": "2026-11-20",
    "last": "2026-11-20"
  }
}
---
**Never** validate a value (NaN, infinity, out of range) only in the convenience `add…` setter, because a public data class and a bulk replace function hand the same value straight to the code that uses it: `NaN.coerceIn(0f, 1f)` stays NaN and `roundToInt()` then throws. Instead sanitise once where the model is read for work (the list every consumer uses), and add a test that goes through the bulk entry point with non-finite values.
