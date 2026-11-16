---
{
  "id": "record-the-tool-verdict-line-in-evidence",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "A saved test or build run keeps the tool's verdict line, test count and exit code; never an empty or warnings-only evidence file",
  "when": {
    "tasks": [
      "record test evidence",
      "record build evidence",
      "run tests for review"
    ],
    "errors": [
      "evidence file is empty",
      "zero tests ran"
    ],
    "paths": [
      "**/evidence/**"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "Foreman-Proving-Ground, report 2026-11-16-2, organisation candidate record-the-tool-verdict-line-in-evidence"
    }
  ],
  "evidence": {
    "repos": 1,
    "reviewers_blocked": 2,
    "sessions": 2,
    "first": "2026-11-16",
    "last": "2026-11-16"
  }
}
---
**Never** save a test or build run to an evidence file in a way that can leave it empty or holding only warnings (a quiet flag, a pipe that drops the tail, capturing the wrong stream), because a reviewer cannot tell a passing run from a run that executed zero tests, and blocks the review; instead keep, next to the exact command:

1. the tool's own verdict line (e.g. `BUILD SUCCESSFUL` / `BUILD FAILED`, the test runner's summary);
2. the number of tests run (and failed / skipped);
3. the exit code;
4. for a red run, the failing assertion message.

Check the file is non-empty and contains the verdict line before handing it on.
