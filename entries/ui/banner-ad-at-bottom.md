---
{
  "id": "banner-ad-at-bottom",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "A banner ad always sits at the very bottom of the screen, below content and any input bar or bottom CTA",
  "when": {
    "paths": [
      "**/*Banner*",
      "**/*Ad*.kt"
    ],
    "tasks": [
      "add a banner ad",
      "place an ad on a screen",
      "add an input or composer bar"
    ]
  },
  "author": "human",
  "sources": [
    {
      "note": "seeded from the owner's user-level CLAUDE.md rules (ADR-050, plan P2)"
    }
  ],
  "scope": [
    "ads"
  ]
}
---
**Never** place a banner ad above the content's bottom input/composer bar or bottom CTA, because the owner's rule is that a banner is always the last thing on the screen; instead put it at the very bottom, below the content and below any input bar or bottom button. When the keyboard opens it covers the banner.
