---
{
  "id": "async-request-failure-has-its-own-listener",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "An async request a library rejects often reports only on the call's own failure channel, never on the state listener; handle that channel, or the UI waits for ever",
  "when": {
    "errors": [],
    "tasks": [
      "wire a third-party SDK",
      "start a download or fetch through a library",
      "map a library's request state to a UI state",
      "add a Retry action"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-11-26, organisation candidate; repository episode play-asset-pack-fetch-failure-and-guessed-error-codes: a store-delivered download's rejected requests (API not available, app unavailable, store not found) came only through the request Task's failure listener, so a sideloaded build stayed on 'Downloading' for ever; the Reviewer blocked"
    }
  ],
  "evidence": {
    "repos": 1,
    "tasks": 1,
    "reviewer_blocks": 1,
    "first": "2026-11-26",
    "last": "2026-11-26"
  }
}
---
**Never** rely on a library's state or update listener alone to learn the outcome of an async request (a `Task`, a `Future`, a callback-based fetch), because many libraries report a rejected request (service not available, app not installed from the store, wrong environment) only on that call's own failure channel: the state listener never fires, and the UI stays on 'loading' for ever. A worker ignored the request's result and a build installed outside the store waited on 'Downloading' with no end.

Instead:

1. Attach a handler to the call's own failure channel (`addOnFailureListener`, `exceptionally`, the error callback) on every call, Retry included.
2. Map the failure's error code to a state the user can act on, using the codes the library defines (read them from the dependency, see `read-an-unfamiliar-api-before-the-first-call`).
3. Write one test whose fake rejects the request the way the real library does (see `test-fake-fails-like-the-real-class`) and assert the state the user sees.
