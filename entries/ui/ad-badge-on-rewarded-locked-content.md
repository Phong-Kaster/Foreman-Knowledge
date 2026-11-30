---
{
  "id": "ad-badge-on-rewarded-locked-content",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "Every button or card whose tap plays a rewarded ad wears a shared \"Ad\" badge, driven by the same check that decides whether the ad plays",
  "when": {
    "paths": [
      "**/*Reward*.kt",
      "**/*AdBadge*.kt",
      "**/*AdTag*.kt",
      "**/*Locked*.kt",
      "**/*Paywall*.kt"
    ],
    "tasks": [
      "lock content behind a rewarded ad",
      "add a rewarded ad",
      "unlock a style, lesson, topic or feature with an ad",
      "gate a generation behind reward_gen",
      "add a locked card or button"
    ]
  },
  "author": "human",
  "sources": [
    {
      "note": "owner's rule, 2026-11-19: a control that unlocks content with a rewarded ad must carry an Ad badge"
    },
    {
      "note": "recurring bug in 7 apps (HCM144, HCM140, HCM155, HCM157, HCM136, Lura, Renix); team Harness Registry shared/ads ADS-37 and ADR-R015"
    },
    {
      "note": "reference implementation: LexiUp branch release/v0.2.7, ui/component/AdBadge.kt"
    }
  ],
  "evidence": {
    "repos": 7,
    "first": "2026-07-28",
    "last": "2026-11-12"
  },
  "scope": [
    "ads"
  ]
}
---
**Never** let a tap play a rewarded ad from a control that carries no badge, and never show the badge on a tap that will not play one, because the badge is the only warning the user gets (there is no confirmation dialog before the video) and a badge that lies either springs an unannounced ad or scares the user off free content; instead:

1. Draw one shared composable `AdBadge` in the app's shared `ui/component/`: the text "Ad" (or the app's "AD" glyph), **never translated** (`translatable="false"` or a drawable), about 9sp bold, 6dp corners, 1dp border. Two styles chosen by the surface behind it: `Outlined` (solid white text and hairline, no fill) on a coloured CTA; `Tonal` (the app's reward colour on its reward tint) on a white card or row. Colours come from the app's tokens.
2. Put it on **every** control whose tap goes through the rewarded gate: on a button, pinned to the face's top-end corner (moving with the press); on a card or list row, in a corner of the card, beside any status pill, never replacing it; on a compact pill too small to hold it, stacked above the pill.
3. Drive the badge and the gate from **one** function (not Pro, not a reviewer or ad-free user, remote flag on, item still locked, free quota left, no earned-but-unused reward ticket), observed as a `StateFlow` so the badge goes the moment the reward is earned. Never tie it to whether an ad is loaded; unknown state fails open (no badge). A control that no longer plays a rewarded ad (it now shows an interstitial, or opens the paywall) loses the badge.
4. Accessibility: on a button `contentDescription = null` (the label speaks); on a card or row the badge says "Watch an ad to unlock".

If the design draws its own ad badge, the design wins; if it shows a rewarded-gated control with no badge, ask the owner.
