---
{
  "id": "missing-detection-never-drops-manual-input",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "A step that takes manual input (strokes, taps) and a detector-backed input must not return early when the detector finds nothing; each input adds its own area",
  "when": {
    "tasks": [
      "add a second input to a tool that has a model-backed input",
      "combine strokes and detected areas",
      "add a brush next to taps"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-11-20-2, organisation candidate; repository lesson early-return-gate-on-one-input-drops-the-others (Reviewer, blocking)"
    }
  ],
  "evidence": {
    "repos": 1,
    "reviewers_blocked": 1,
    "first": "2026-11-20",
    "last": "2026-11-20"
  }
}
---
**Never** gate a whole processing step on one detector-backed input being present when the step also takes manual inputs (strokes, taps, ranges), because a detector failure or miss then silently throws away what the person drew, and a preview-versus-final parity test still passes since both paths share the gate. Instead let every input add its own area, treat a missing or failed detection as an empty contribution, and test manual input together with a detector that returns nothing.
