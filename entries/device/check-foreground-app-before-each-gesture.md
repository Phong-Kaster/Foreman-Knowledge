---
{
  "id": "check-foreground-app-before-each-gesture",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "Before every tap or swipe on a phone, check the intended app is in front; end swipes away from the system gesture edges",
  "when": {
    "tasks": [
      "drive an app on a device",
      "verify on a device",
      "tap or swipe with adb"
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
**Never** send a tap or swipe to a phone without first checking which app is in front (`adb shell dumpsys window | grep mCurrentFocus`, or a fresh screenshot), because a system dialog, the launcher or another app may have taken focus and the gesture then acts in the wrong app; and **never** start or end a swipe at the screen's edge, because gesture navigation reads it as Back or Home and leaves the app. Instead check focus before each gesture and keep swipes well inside the screen (start and end at least ~10% away from every edge).
