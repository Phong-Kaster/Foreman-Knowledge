---
{
  "id": "output-size-change-updates-every-reader",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "A step that changes the output image's size or aspect (stretch, pad, auto-crop) first lists every reader of the old size and fixes each in the same change, one test per reader",
  "when": {
    "tasks": [
      "add a stretch, pad or auto-crop step",
      "change the output size of an edit",
      "add a step that changes the aspect ratio"
    ]
  },
  "author": "dreaming",
  "scope": [
    "imaging"
  ],
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-12-01, organisation candidate (a height stretch left crop ratios and an effect's frame on the old size)"
    }
  ],
  "evidence": {
    "repos": 1,
    "first": "2026-12-01",
    "last": "2026-12-01"
  }
}
---
**Never** add a step that changes the output image's size or aspect (a stretch, a pad, an auto-crop) without first listing every reader of the old size, because single-tool tests stay green while crop ratios, the frame an effect is centred or measured in, and touch-to-image mapping still use the old one. Instead change each reader (and the docs) in the same task, expose the new size from one public place, and add one test per reader with the step switched on.
