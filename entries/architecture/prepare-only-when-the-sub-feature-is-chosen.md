---
{
  "id": "prepare-only-when-the-sub-feature-is-chosen",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "Start a model download wait, a detection or other costly preparation only when the sub-feature that needs it is chosen, never when the screen or sheet that contains it opens",
  "when": {
    "paths": [
      "**/*.kt"
    ],
    "tasks": [
      "add a tool that needs a model",
      "add a sheet with several sub-features",
      "start a detection",
      "wait for a model download"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-12-02, organisation candidate"
    }
  ],
  "evidence": {
    "repos": 1,
    "first": "2026-12-02",
    "last": "2026-12-02"
  }
}
---
**Never** start a model download wait, a detection or another costly preparation when a screen or sheet opens, because most visits never use the sub-feature that needs it: the user waits, the battery and memory pay, and a download dialog appears for a tool nobody chose. Instead start it when the sub-feature that needs it is selected, and test that opening the container alone starts nothing.
