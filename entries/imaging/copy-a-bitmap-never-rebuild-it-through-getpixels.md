---
{
  "id": "copy-a-bitmap-never-rebuild-it-through-getpixels",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "Android: an edit that rebuilds the whole photo with getPixels + createBitmap re-encodes it to sRGB and shifts photos that carry a colour profile",
  "when": {
    "paths": [
      "**/*.kt"
    ],
    "tasks": [
      "edit part of a photo",
      "add a region or paint step",
      "write back edited pixels"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), repository lesson region-step-never-rebuild-bitmap-through-srgb: a colour gate read a dE00 of 3-4 on regions the edit never touched"
    }
  ],
  "evidence": {
    "repos": 1,
    "tasks": 1,
    "first": "2026-11-17",
    "last": "2026-11-18"
  },
  "scope": [
    "imaging"
  ]
}
---
**Never** rebuild a photo from `Bitmap.getPixels` into a fresh `Bitmap.createBitmap`, because `getPixels` converts to sRGB and the new bitmap is tagged sRGB, so a photo with an embedded colour profile shifts colour across the whole frame, including areas the edit never touched; instead copy the bitmap (`copy(Bitmap.Config.ARGB_8888, true)`) and write back only the pixels the step changed, and prove it by comparing the stored bytes and the `colorSpace`, not `getPixels` output.
