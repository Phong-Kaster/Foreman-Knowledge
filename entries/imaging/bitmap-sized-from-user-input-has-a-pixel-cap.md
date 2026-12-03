---
{
  "id": "bitmap-sized-from-user-input-has-a-pixel-cap",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "A bitmap whose size comes from user input (a text length, a stroke, a scale) is capped in pixel count before it is allocated",
  "when": {
    "errors": [
      "OutOfMemoryError"
    ],
    "paths": [
      "**/*.kt"
    ],
    "tasks": [
      "render text or a sticker to a bitmap",
      "allocate a bitmap from a user-chosen size"
    ]
  },
  "author": "dreaming",
  "scope": [
    "imaging"
  ],
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-12-03, organisation candidate"
    }
  ],
  "evidence": {
    "repos": 1,
    "first": "2026-12-03",
    "last": "2026-12-03"
  }
}
---
**Never** allocate a bitmap whose width and height come from user input (a long text, a huge scale, a long stroke) without a cap on its pixel count, because a value the UI never offers is still reachable through the public API or a pasted text, and the allocation ends in OutOfMemoryError. Instead clamp width × height to a maximum before creating it (scale down to fit), and test an oversized input finishes with a bounded bitmap.
