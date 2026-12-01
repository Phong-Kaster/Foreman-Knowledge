---
{
  "id": "untouched-region-proof-needs-a-failing-control",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "Proving a region stays untouched needs a mask over the moving part, the masked and unmasked paths, a nearby second subject, a control that fails without the protection, and the feather band",
  "when": {
    "paths": [
      "**/src/test/**/*.kt"
    ],
    "tasks": [
      "prove a region stays untouched",
      "test a protect or lock mask",
      "test a feathered mask"
    ]
  },
  "author": "dreaming",
  "scope": [
    "imaging"
  ],
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-12-01, organisation candidate"
    }
  ],
  "evidence": {
    "repos": 1,
    "first": "2026-12-01",
    "last": "2026-12-01"
  }
}
---
**Never** prove 'this region stays untouched' with the simplest fixture only, because a default fixture whose unset landmarks collapse to one point makes the feature a no-op and the proof vacuous. Instead the mask must cover the part that moves; the test runs the real masked path and the unmasked one, with a second subject close by; it has a control that fails when the protection is removed, checks that the inside still changes, and asserts on the feather band itself rather than skipping it.
