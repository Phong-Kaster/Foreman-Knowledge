---
{
  "id": "kdoc-author-on-every-declaration",
  "kind": "lesson",
  "tier": "organisation",
  "status": "retired",
  "retired_because": "the owner's ruling 2026-12-16: no comment in code, KDoc included (code-style/no-comment-in-code)",
  "summary": "Kotlin: every class, object, interface, function, composable and test function has a KDoc ending with @author Phong-Kaster",
  "when": {
    "paths": [
      "**/*.kt"
    ],
    "tasks": [
      "write or edit Kotlin code",
      "write a test"
    ],
    "errors": [
      "without a KDoc carrying @author"
    ]
  },
  "author": "human",
  "sources": [
    {
      "note": "the owner's ruling 2026-11-16: every function and test, in every app, always @author Phong-Kaster"
    },
    {
      "note": "Foreman-Proving-Ground: the Calculator run's reviewer blocked a phase for it (2026-11-13); the Tip run's compile check caught it at TipCalculator.kt:80"
    },
    {
      "note": "Photo-Edit-Toolbox-knowledge, report 2026-11-17: a Worker added functions without KDoc although the Brief carried the Constraint, caught by the compile check; organisation candidate: bring the whole KDoc of a touched declaration to the required form"
    }
  ]
}
---
**Never** write a Kotlin class, object, interface, function, composable, test function or test helper without a KDoc whose last tag is `@author Phong-Kaster`, in every app, private and single-use ones included, because the owner reviews for it and the compile check refuses the code; instead write the KDoc as you write the declaration, and keep the tag when you rewrite a KDoc.

```kotlin
/**
 * Splits the total between [people].
 *
 * @author Phong-Kaster
 */
fun perPerson(total: BigDecimal, people: Int): BigDecimal = ...
```

A companion object needs none. Annotations may sit between the KDoc and the declaration.

When a diff touches an older declaration whose KDoc is missing, one-line or lacks the tag, bring that whole KDoc to this form in the same diff, rather than leaving it for a review to send back.
