---
{
  "id": "record-the-tool-verdict-line-in-evidence",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "A saved test or build run keeps the command, the tool's verdict line, test counts and exit code, proves the new tests ran, and holds every figure a claim quotes",
  "when": {
    "tasks": [
      "record test evidence",
      "record build evidence",
      "run tests for review",
      "record measured figures"
    ],
    "errors": [
      "evidence file is empty",
      "zero tests ran",
      "UP-TO-DATE"
    ],
    "paths": [
      "**/evidence/**"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "Foreman-Proving-Ground, report 2026-11-16-2, organisation candidate record-the-tool-verdict-line-in-evidence"
    },
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-11-19-4, organisation candidate; repository lesson test-evidence-keeps-verdict-line-and-test-count: five reviewers could not verify 'green' from the file, two blocked"
    }
  ],
  "evidence": {
    "repos": 2,
    "reviewers_blocked": 4,
    "sessions": 2,
    "first": "2026-11-16",
    "last": "2026-11-19"
  }
}
---
**Never** save a test or build run to an evidence file in a way that can leave it empty, holding only warnings, or showing tasks that did not run (a quiet flag, a pipe that drops the tail, capturing the wrong stream, an up-to-date compile task), because a reviewer cannot tell a passing run from a run that executed zero tests, and blocks the review; instead keep:

1. the exact command;
2. the tool's own verdict line (e.g. `BUILD SUCCESSFUL` / `BUILD FAILED`, the test runner's summary);
3. the number of tests run (and failed / skipped);
4. the exit code;
5. for a red run, the failing assertion message;
6. proof that the new tests really executed: when the build reports the test task up to date, rerun it with a test filter or a forced rerun;
7. every figure a claim or document quotes from the run.

Check the file is non-empty and contains the verdict line before handing it on.
