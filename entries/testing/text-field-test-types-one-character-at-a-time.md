---
{
  "id": "text-field-test-types-one-character-at-a-time",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "Compose tests: performTextReplacement delivers the whole text in one event; a test of what happens while typing enters one character at a time",
  "when": {
    "paths": [
      "**/src/test/**/*Test.kt",
      "**/src/androidTest/**/*Test.kt"
    ],
    "tasks": [
      "write a text field test",
      "test a number field",
      "test typing into a field"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-12-03-3, organisation candidate; repository episodes size-panel-ratio-lock-drifted-while-typing and p6-proofs-that-could-not-fail"
    }
  ],
  "evidence": {
    "repos": 1,
    "occurrences": 1,
    "first": "2026-12-03",
    "last": "2026-12-03"
  }
}
---
**Never** test a field whose state changes per keystroke (a locked ratio, a validator, a commit per change) with a single `performTextReplacement("1000")`, because it delivers the whole text in one event and skips every intermediate value a person types, so a drift or an undo step per digit passes. Instead clear the field and enter the text one character at a time (`performTextInput` per character), then assert the stored value and the number of undo steps.
