---
{
  "id": "media3-controller-release-and-commands-after-end",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "media3 MediaController: release only the controller that disconnected, re-load the playlist in every command, and declare WAKE_LOCK only with setWakeMode",
  "when": {
    "paths": [
      "**/*.kt",
      "**/AndroidManifest.xml"
    ],
    "tasks": [
      "write a media playback repository",
      "connect to a media session service",
      "use a MediaController"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "Foreman-Proving-Ground report 2026-11-16-3, organisation candidate; repository episode music-controller-disconnect-race-and-commands-after-end: three MAJOR review findings"
    }
  ],
  "evidence": {
    "repos": 1,
    "review_findings": 3,
    "first": "2026-11-16",
    "last": "2026-11-16"
  },
  "scope": [
    "media3"
  ]
}
---
**Never** let `onDisconnected` release whatever `MediaController` is current, because a late callback from an older controller then kills the newer one a later tap just built and the tap is lost; instead compare the disconnected controller with the current one and release only on a match.

**Never** release the controller when the playlist ends and then let next / previous / seek return early on an empty playlist, because the screen still shows a track whose buttons do nothing; instead re-load the playlist in every command.

**Never** declare `WAKE_LOCK` without the player's `setWakeMode`, because the permission is then unused; declare them together or neither.
