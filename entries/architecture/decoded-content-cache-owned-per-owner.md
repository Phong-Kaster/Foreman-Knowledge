---
{
  "id": "decoded-content-cache-owned-per-owner",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "Never keep decoded user content in one process-wide cache that each owner trims or clears; give each owner its own bounded cache or reference-count keys, and re-read on a miss",
  "when": {
    "paths": [
      "**/*.kt"
    ],
    "tasks": [
      "cache decoded images",
      "add a bitmap cache",
      "share loaded content between screens"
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
**Never** keep decoded user content (bitmaps of photos, stickers, overlays) in one process-wide cache that every owner trims or clears on its own, because one owner's clear drops what another still draws: its preview goes blank or crashes on a recycled bitmap. Instead give each owner its own cache, or reference-count the keys so an entry leaves only when no owner holds it; bound the cache; and make the preview path re-read the source on a miss instead of assuming the entry is still there.
