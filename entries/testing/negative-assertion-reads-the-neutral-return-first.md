---
{
  "id": "negative-assertion-reads-the-neutral-return-first",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "Before writing a negative assertion (not edited, not present, not equal), read what production returns in that exact case; a neutral case often returns a wrapper of the input, so it never passes",
  "when": {
    "errors": [
      "AssertionError"
    ],
    "tasks": [
      "write a cancel or undo test",
      "prove an action was taken back",
      "write a negative assertion"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-11-26, organisation candidate; repository lesson neutral-done-returns-edited-original-assert-identity: a headline cancel test asserted the result was not of the 'edited' type, but production returns the 'edited' wrapper around the untouched input for a neutral edit, so the test could never pass and needed a second attempt"
    }
  ],
  "evidence": {
    "repos": 1,
    "tasks": 1,
    "worker_attempts": 2,
    "first": "2026-11-26",
    "last": "2026-11-26"
  }
}
---
**Never** write a negative assertion (`assertFalse(result is Edited)`, 'not present', 'not equal') without first reading what production returns in that exact case, because a neutral or empty case often returns a wrapper of the original (an 'edited' result holding the untouched input, an empty-but-present object), so the assertion can never pass, or passes for the wrong reason.

Instead assert the positive identity production returns in the neutral case (the result holds the same instance as the input: `assertSame(input, result.value)`), plus a counter on a fake that shows the work did not run (`assertEquals(0, fake.runs)`).
