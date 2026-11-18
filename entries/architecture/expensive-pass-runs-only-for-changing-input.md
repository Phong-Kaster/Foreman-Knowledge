---
{
  "id": "expensive-pass-runs-only-for-changing-input",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "A flag that decides whether an expensive pass runs must be true only for inputs that change the output: never for a placeholder, never at strength 0",
  "when": {
    "paths": [
      "**/*.kt"
    ],
    "tasks": [
      "add a tool with a style and a strength",
      "add a placeholder row",
      "add an optional processing pass"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-11-19-2, organisation candidate; repository lesson region-row-that-draws-nothing-stays-out-of-the-render: placeholder rows and strength-0 rows switched on the region pass in three tasks"
    }
  ],
  "evidence": {
    "repos": 1,
    "tasks": 3,
    "first": "2026-11-18",
    "last": "2026-11-19"
  }
}
---
**Never** let an option that changes nothing switch on an expensive pass, because every frame and every save then pays for it (a model search, a full-image copy, a log line) for no visible change, and the same flag usually raises a "discard your changes?" prompt too. Two forms recur: a placeholder option that does not draw yet, and an option that is neutral at strength 0 but counted as on because only its style is checked. Instead derive the flag from the inputs that actually change pixels (style not neutral AND strength not 0, and only for options that draw), and test that a neutral or placeholder option leaves the pass off.
