---
{
  "id": "slider-direction-from-the-code",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "Document a slider's low and high end from the sign of the move in the code, with a test asserting that direction, never from the control's name",
  "when": {
    "tasks": [
      "document a slider or adjustment",
      "add an adjustment with a signed strength",
      "write API docs for a new control"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-11-18, organisation candidate; repository episode ratio-rows-blocked-by-review-on-three-points"
    }
  ],
  "evidence": {
    "repos": 1,
    "reviewer_blocks": 1,
    "first": "2026-11-18",
    "last": "2026-11-18"
  }
}
---
**Never** describe what a slider's low and high ends do from the control's name or from what it "should" do, because the sign in the code can be the other way round: the API documentation of a new adjustment had its direction reversed and a Reviewer blocked the change. Instead read the sign of the move in the code, write the doc from it ("-1: ..., +1: ..."), and add a test that asserts that direction (e.g. at +1 the measured point moves up), so the doc and the code cannot drift apart unnoticed.
