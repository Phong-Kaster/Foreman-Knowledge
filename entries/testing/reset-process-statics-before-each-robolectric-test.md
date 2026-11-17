---
{
  "id": "reset-process-statics-before-each-robolectric-test",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "Robolectric reuses statics between tests: reset every process-lifetime object or flag in @Before",
  "when": {
    "paths": [
      "**/src/test/**/*.kt"
    ],
    "tasks": [
      "write a Robolectric test",
      "test a once-per-process flag"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "Foreman-Proving-Ground, repository lesson robolectric-static-state-reset-before (music run)"
    }
  ],
  "evidence": {
    "repos": 1,
    "first": "2026-11-16",
    "last": "2026-11-16"
  }
}
---
**Never** assume a Kotlin `object` or companion flag that lives for the process starts fresh in each Robolectric test, because Robolectric reuses its sandbox between tests with the same configuration and statics keep the previous test's values, so the result depends on test order; instead reset every such holder in `@Before`.
