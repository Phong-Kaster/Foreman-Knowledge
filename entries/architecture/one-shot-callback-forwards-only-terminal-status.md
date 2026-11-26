---
{
  "id": "one-shot-callback-forwards-only-terminal-status",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "When a request's one-shot callback and an update listener both report the same state, forward only terminal statuses from the callback; a late in-progress snapshot overwrites a finished one",
  "when": {
    "errors": [],
    "tasks": [
      "forward a request result into shared state",
      "add a Retry action",
      "report download or job progress to the UI",
      "combine a callback and a listener for one state"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-11-26, organisation candidate; repository episode retry-needs-fetch-result-but-only-terminal-states: first the request's result was ignored and a Retry on an already-installed item stayed on 'Downloading'; then every status of the result was forwarded and a stale pending snapshot arriving after the listener's 'completed' moved Ready back to Downloading (Reviewer)"
    }
  ],
  "evidence": {
    "repos": 1,
    "tasks": 2,
    "first": "2026-11-26",
    "last": "2026-11-26"
  }
}
---
**Never** copy every status a request's one-shot result carries into shared state when a separate update listener also reports that state, because the two channels have no guaranteed order: a snapshot taken while the request was pending can arrive after the listener already said 'completed' and move the state backwards. Ignoring the result is wrong too: when nothing changes (the item is already complete), the listener may never fire and the state stays on 'in progress'.

Instead forward from the one-shot result only the terminal statuses (completed, failed, cancelled), leave in-progress statuses to the listener, and test both delivery orders with a fake: result before listener, and listener before result.
