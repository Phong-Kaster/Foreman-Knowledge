---
{
  "id": "process-scoped-work-starts-unconditionally",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "Android: never start a process-scoped singleton's work behind savedInstanceState == null; after process death the restored Activity runs in a new process where nothing started",
  "when": {
    "errors": [],
    "tasks": [
      "start work from an Activity at launch",
      "wire a process-scoped singleton",
      "add a dialog with a pending action",
      "start a download at launch"
    ],
    "paths": [
      "**/*Activity.kt"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-11-26, organisation candidate; repository episode model-pack-start-skipped-after-process-restore: the start of a process-wide download sat behind savedInstanceState == null, so after the process was killed and restored nothing started, Retry did nothing and the screen waited for ever (Reviewer blocked); a dialog's pending action kept with remember was lost on rotation"
    }
  ],
  "evidence": {
    "repos": 1,
    "tasks": 2,
    "reviewer_blocks": 1,
    "first": "2026-11-26",
    "last": "2026-11-26"
  }
}
---
**Never** start a process-scoped singleton's work (a download, a client, an SDK session) only `if (savedInstanceState == null)`, because when Android kills the process in the background and restores the Activity, `savedInstanceState` is not null but the new process has every singleton unset: nothing starts, Retry has nothing to retry, and the screen waits for ever.

Instead start it unconditionally in `onCreate` (or in `Application.onCreate`), made idempotent by an 'already started in this process' guard inside the singleton. Keep UI state that must survive rotation and process death, such as a dialog's pending action, in `rememberSaveable` or a `SavedStateHandle`, never in `remember`. Check it on a debug build by killing the backgrounded process (`adb shell am kill <package>`, or `run-as <package> kill -9 <pid>`) and reopening the app.
