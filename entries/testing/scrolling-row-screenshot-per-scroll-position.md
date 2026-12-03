---
{
  "id": "scrolling-row-screenshot-per-scroll-position",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "A screenshot of a horizontally scrolling row proves only its first screen; capture each scrolled position to prove every item",
  "when": {
    "paths": [
      "**/src/test/**/*ScreenshotTest.kt",
      "**/src/androidTest/**/*Screenshot*.kt"
    ],
    "tasks": [
      "write a screenshot test for a chip row",
      "write a screenshot test for a tool row",
      "prove every item of a row is shown"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-12-03-3, organisation candidate; repository episode p6-proofs-that-could-not-fail"
    }
  ],
  "evidence": {
    "repos": 1,
    "occurrences": 1,
    "first": "2026-12-03",
    "last": "2026-12-03"
  }
}
---
**Never** cite one screenshot of a horizontally scrolling row (chips, tools, tabs) as proof that every item looks right, because only the items on its first screen are drawn; the rest can be missing or broken. Instead scroll the row to each position (or to each item) and capture one image per position, or assert the off-screen items after scrolling to them.
