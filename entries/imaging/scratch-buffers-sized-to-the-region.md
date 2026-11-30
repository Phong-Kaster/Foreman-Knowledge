---
{
  "id": "scratch-buffers-sized-to-the-region",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "A filter applied to a small region sizes its scratch buffers to the region's box plus the filter radius, never to the whole photo, and reuses them across faces or regions",
  "when": {
    "errors": [
      "OutOfMemoryError"
    ],
    "paths": [
      "**/*.kt"
    ],
    "tasks": [
      "add a smoothing or texture filter",
      "add a region paint",
      "process several faces in one photo"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), repository episode wrinkles-allocated-full-photo-buffers-per-face: a reviewer flagged 12-16 MB per buffer per face at 2000 px as an out-of-memory risk on a low-end phone"
    }
  ],
  "evidence": {
    "repos": 1,
    "tasks": 1,
    "first": "2026-11-18",
    "last": "2026-11-18"
  },
  "scope": [
    "imaging"
  ]
}
---
**Never** allocate full-photo copies (`pixels.copyOf()`, `FloatArray(width * height)`) for a filter that reads and writes only a small region, and never once per face, because at 2000 px each buffer is 12-16 MB and a photo with several faces runs out of memory on a low-end phone; instead size every buffer to the region's bounding box plus the filter radius, the only area read or written, and reuse one buffer across faces or regions.
