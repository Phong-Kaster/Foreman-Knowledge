---
{
  "id": "working-set-cache-sized-to-the-keys-in-use",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "A loader that re-requests missing keys must not sit on a bounded cache smaller than the keys in use: each load evicts another and the loop never ends",
  "when": {
    "errors": [
      "OutOfMemoryError"
    ],
    "tasks": [
      "cache a model or segmenter result",
      "add an LRU cache",
      "share a cache between two tools"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-11-20, organisation candidate; repository lessons segmenter-mask-cache-sized-to-the-edit and region-masks-cache-size-and-test-isolation"
    }
  ],
  "evidence": {
    "repos": 1,
    "tasks": 3,
    "first": "2026-11-19",
    "last": "2026-11-20"
  }
}
---
**Never** feed a loader that re-requests missing keys from a bounded cache (an LRU) smaller than the set of keys in use, or shared with another feature's keys, because each load evicts another key, every lookup misses, and the reload loop never ends. Instead give the working set its own store sized to it (not unbounded either), remember failures as answers so a failed key is not searched again, release native resources the loader opens, and test with more keys than slots while counting the loader's calls.
