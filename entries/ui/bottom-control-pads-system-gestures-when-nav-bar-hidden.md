---
{
  "id": "bottom-control-pads-system-gestures-when-nav-bar-hidden",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "Android, immersive mode: navigation-bar padding is 0, so a control at the bottom edge also needs the bottom system-gestures inset, and the keyboard its own inset",
  "when": {
    "paths": [
      "**/*Screen.kt",
      "**/*Fragment.kt",
      "**/component/*.kt"
    ],
    "tasks": [
      "add a bottom bar or input bar",
      "add a text field at the bottom of a screen",
      "pin a control to the bottom edge"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "Foreman-Proving-Ground, report 2026-11-27, organisation candidate; repository lesson bottom-controls-pad-system-gestures-when-nav-bar-hidden (input bar flush in the gesture zone, a Critical UI defect; keyboard inset fixed in a separate task)"
    }
  ],
  "evidence": {
    "repos": 1,
    "tasks": 2,
    "first": "2026-11-27",
    "last": "2026-11-27"
  }
}
---
**Never** rely on `navigationBarsPadding()` alone for a control at the bottom edge in an app that hides the navigation bar (immersive mode), because that inset is then 0 and the button or field sits in the system gesture zone, where a swipe goes to the system. Instead add the bottom `WindowInsets.systemGestures` padding after it (each inset modifier adds only what earlier ones did not use, so a visible 3-button bar is not padded twice), handle the keyboard with `imePadding()` in the same change, and check it on a device: screenshot and Robolectric tests cannot show it.
