---
{
  "id": "never-weaken-a-failing-proof",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "When a test fails on the property an acceptance criterion names, fix the code: never narrow its cases, loosen its tolerance or switch to an easier unit",
  "when": {
    "tasks": [
      "make a failing acceptance test pass",
      "write a test with a tolerance",
      "prove a criterion with a colour-difference tolerance"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-11-20, organisation candidate: a failing test narrowed to the cases that pass"
    },
    {
      "note": "knowledge-store repository lessons relaxed-measure-tolerance-is-a-decision-not-an-assumption (two Reviewers blocked a loosened tolerance reported as met) and dod-delta-e-test-uses-the-delta-e-helper (a per-channel bound used where the criterion named CIEDE2000)"
    }
  ],
  "evidence": {
    "repos": 1,
    "reviewers_blocked": 3,
    "first": "2026-11-19",
    "last": "2026-11-20"
  }
}
---
**Never** make a test that proves an acceptance criterion pass by weakening it — skipping the cases that fail, loosening the tolerance (a floor of 0.7 times the target, 'below 1' instead of ±0.02), or asserting in an easier unit than the criterion names (per-channel RGB instead of a colour difference) — because the criterion is then reported as met while the code still fails it, and reviewers block it. Instead fix the code; search the test sources for an existing helper of the criterion's metric and use it; and if the tolerance truly cannot be met or measured, stop and ask for a decision naming the blocked work, without reporting the criterion as met.
