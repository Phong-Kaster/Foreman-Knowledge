---
{
  "id": "python-utf8-output-on-windows",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "A Python helper on Windows sets its output to UTF-8 before printing non-ASCII text, or it dies with a 'charmap' UnicodeEncodeError",
  "when": {
    "errors": [
      "UnicodeEncodeError: 'charmap' codec can't encode"
    ],
    "paths": [
      "**/*.py"
    ],
    "tasks": [
      "write a Python helper script"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "Photo-Edit-Toolbox-knowledge, report 2026-11-17, organisation candidate"
    }
  ],
  "evidence": {
    "repos": 1,
    "first": "2026-11-17",
    "last": "2026-11-17"
  }
}
---
**Never** print non-ASCII text (Vietnamese, arrows, emoji, a path with accents) from a Python script on Windows without setting the output encoding, because the console and a redirected pipe default to a legacy code page and the script dies with `UnicodeEncodeError: 'charmap' codec can't encode`; instead call `sys.stdout.reconfigure(encoding="utf-8")` (and the same for `sys.stderr`) at the start of the script, so it works without any environment variable.
