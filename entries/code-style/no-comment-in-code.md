---
{
  "id": "no-comment-in-code",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "Write code only, never a comment: no KDoc, no Javadoc, no // or /* */ or <!-- -->, tests included, unless the owner allowed it for that file",
  "when": {
    "paths": [
      "**/*.kt",
      "**/*.kts",
      "**/*.java",
      "**/*.gradle",
      "**/*.xml"
    ],
    "tasks": [
      "write or edit code",
      "write a test",
      "edit a Gradle script",
      "edit an Android resource or manifest"
    ],
    "errors": [
      "the owner allows no comment in code"
    ]
  },
  "author": "human",
  "sources": [
    {
      "note": "the owner's ruling 2026-12-16: no comment in code from now on, only where the owner permits it; replaces the KDoc ruling of 2026-11-16 (kdoc-author-on-every-declaration)"
    }
  ],
  "check": "no_comment"
}
---
**Never** write a comment in code: no `//`, no `/* */`, no KDoc or Javadoc, no `@author` tag, no `<!-- -->`, in production code, tests, previews and build scripts alike, because the owner wants code only and the compile check refuses the line; instead let the name of the class, function, parameter or test say it, split a step that needs explaining into a function whose name explains it, and put a reason worth keeping in your report.

- **Comments already there stay.** Do not sweep a file clean. When your change makes an old comment untrue, delete that comment; do not rewrite it.
- **This wins over an older rule that asks for a comment**: a KDoc or `@author` line in a repository's CLAUDE.md, a Constraint, another entry, or the style of the files around you.
- **The owner's permission is a list**: `comments_allowed` in `~/.foreman/config.json`, copied to `.harness/org/COMMENTS_ALLOWED` at launch. Nothing else is permission, and a run never adds to it. Only in those files does the old form apply: a Kotlin declaration gets a KDoc ending in `@author Phong-Kaster`.
- To silence a lint warning use an annotation or attribute (`@Suppress`, `tools:ignore`), not a comment.
