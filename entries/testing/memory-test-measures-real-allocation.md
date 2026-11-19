---
{
  "id": "memory-test-measures-real-allocation",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "A memory regression test measures what the code really allocates, with the heaviest variant on, against everything the operation holds on the target device",
  "when": {
    "errors": [
      "OutOfMemoryError"
    ],
    "paths": [
      "**/src/test/**/*Memory*Test.kt"
    ],
    "tasks": [
      "add a memory budget test",
      "fix out of memory",
      "pool buffers",
      "reduce memory of a render"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-11-19-4, organisation candidate; repository episode skin-memory-fix-must-cover-matte-and-render-masks: the reviewer blocked the memory fix twice because its test watched only the new pool's counter and left the heaviest variant out"
    }
  ],
  "evidence": {
    "repos": 1,
    "reviewers_blocked": 2,
    "first": "2026-11-19",
    "last": "2026-11-19"
  }
}
---
**Never** prove a memory fix by asserting on a counter the fix itself introduced (a pool's own peak, a buffer tally), or with the heaviest variant of the feature switched off, because such a test cannot fail on the old code and misses the allocations outside the counter, so the device still runs out of memory with a green test; instead:

1. measure what the code really allocates on the calling thread during the operation (the runtime's allocated-bytes counter, or a heap reading around the call), not a number the code reports about itself;
2. switch on every variant at its heaviest setting, so the most expensive path is inside the measurement;
3. size the bound against everything the operation holds at once on the target device (input, output, masks, caches and the scratch buffers), not against the scratch buffers alone;
4. see the test fail once on the old code before calling it done.
