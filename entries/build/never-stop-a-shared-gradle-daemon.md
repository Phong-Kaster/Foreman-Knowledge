---
{
  "id": "never-stop-a-shared-gradle-daemon",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "When a build fails on a lock held by a Gradle daemon other sessions use, never run `gradlew --stop`; skip the locked task instead",
  "when": {
    "errors": [
      "Timeout waiting to lock",
      "It is currently in use by another Gradle instance"
    ],
    "tasks": [
      "release build",
      "assembleRelease",
      "run a Gradle build"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "Photo-Edit-Toolbox-knowledge, report 2026-11-17, repository episode release-build-failed-on-locked-lint-cache"
    }
  ],
  "evidence": {
    "repos": 1,
    "first": "2026-11-17",
    "last": "2026-11-17"
  }
}
---
**Never** run `gradlew --stop` (or kill Java processes) to free a lock on a machine where other sessions build too, because the daemons are shared and stopping them breaks every other session's build in the middle; instead leave the daemons alone and skip the task whose cache is locked (e.g. `-x` on the `lintVital*` tasks of a release build), or wait and retry. A release build that ends without its APK after a few seconds is this case.
