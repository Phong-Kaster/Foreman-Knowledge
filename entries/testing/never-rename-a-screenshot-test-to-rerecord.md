---
{
  "id": "never-rename-a-screenshot-test-to-rerecord",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "Renaming a screenshot test or deleting its reference image because the screen changed is a re-record by another name; keep the old test and add a new one",
  "when": {
    "paths": [
      "**/src/test/**/*ScreenshotTest.kt",
      "**/src/test/screenshots/**"
    ],
    "tasks": [
      "change a screen that has a screenshot test",
      "rename a screenshot test"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox) repository lesson never-delete-or-rename-a-roborazzi-reference: a first attempt renamed a screenshot test with the 'never re-record' rule in its brief, and the Reviewer blocked it"
    }
  ],
  "evidence": {
    "repos": 1,
    "reviewers_blocked": 1,
    "first": "2026-11-19",
    "last": "2026-11-19"
  }
}
---
**Never** rename or delete a screenshot test, or delete its reference image, because the screen it shows changed, since that is re-recording the baseline under another name and it slips past tooling that only guards existing baselines. Instead keep the old test and reference untouched, add a new test with a new name for the new look and record only its image; if the old one can no longer match, ask the owner for a decision instead of removing it.
