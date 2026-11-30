---
{
  "id": "media3-notification-dismiss-is-not-player-stop",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "media3 does not call player.stop() when the user swipes away the media notification; handle the dismiss intent or custom command instead",
  "when": {
    "paths": [
      "**/*Service.kt",
      "**/*.kt"
    ],
    "tasks": [
      "stop the service when the notification is dismissed",
      "change media notification behaviour",
      "write a MediaSessionService"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "Foreman-Proving-Ground report 2026-11-16-3, organisation candidate; repository episode media3-notification-dismiss-is-not-player-stop: three attempts, the Reviewer blocked the first as CRITICAL"
    }
  ],
  "evidence": {
    "repos": 1,
    "attempts": 3,
    "first": "2026-11-16",
    "last": "2026-11-16"
  },
  "scope": [
    "media3"
  ]
}
---
**Never** rely on a `Player.Listener` reacting to `STATE_IDLE` to stop a media service when the user swipes away the notification, because media3 does not call `player.stop()` on dismiss, and `STATE_IDLE` also fires on playback errors; the dismiss arrives as the notification's delete intent carrying `MediaNotification.NOTIFICATION_DISMISSED_EVENT_KEY` (and as a custom session command). Instead handle that intent in `onStartCommand`, or the custom command in `MediaSession.Callback`, and stop the service there.
