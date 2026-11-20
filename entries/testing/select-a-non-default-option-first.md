---
{
  "id": "select-a-non-default-option-first",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "To test that a control sets a value, never tap the option that is already the default; select another option first, then the one under test",
  "when": {
    "paths": [
      "**/src/test/**/*.kt",
      "**/src/androidTest/**/*.kt"
    ],
    "tasks": [
      "test a selector or chip group",
      "test a control that sets a value"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-11-20, organisation candidate"
    }
  ],
  "evidence": {
    "repos": 1,
    "first": "2026-11-20",
    "last": "2026-11-20"
  }
}
---
**Never** test that a control sets a value by tapping the option that is already the default, because the state is right whether or not the handler works. Instead select another option first, assert it took, then select the default and assert again.
