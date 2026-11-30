---
{
  "id": "edited-indicator-reads-the-tools-own-record",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "A control and its edited-state indicator read the model's own record for that tool; never another feature's detection, a local copy, a hand-made predicate or the value being dragged",
  "when": {
    "paths": [
      "**/*Panel.kt",
      "**/*Sheet.kt",
      "**/*Controls.kt",
      "**/*Screen.kt"
    ],
    "tasks": [
      "add a row with an edited dot",
      "show a not-found message",
      "add a preset row",
      "add a strength slider that can reach 0"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-11-30, organisation candidate; repository lesson sample-ui-reads-cores-state-for-its-own-tool (four blocked tasks in one phase: a not-found message read another tool's detection, a row dot used its own predicate, chips read a sheet-local copy, a preset was recorded at strength 0, a slider was disabled by its own dragged value)"
    }
  ],
  "evidence": {
    "repos": 1,
    "tasks": 4,
    "review_findings": 4,
    "first": "2026-11-30",
    "last": "2026-11-30"
  }
}
---
**Never** drive a control, a message or an "edited" indicator (a dot, a selected chip) from anything but the model's own record for that tool, because the UI then lies about the content: a not-found message read from another feature's detection, a dot computed by a hand-made predicate that disagrees with what the model counts, chips that read a widget-local copy while the dot reads the model (reopen or Undo: dot lit, nothing selected). Two more forms of the same mistake: **never** record a preset as applied at strength 0, and **never** derive a slider's enabled state or its release action from the value being dragged (dragging to 0 then disables the slider under the finger). Instead expose one record per tool from the model and let every control of that tool read it.
