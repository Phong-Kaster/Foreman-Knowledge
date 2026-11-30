---
{
  "id": "unit-formatter-rounds-before-choosing-the-unit",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "A size or unit formatter (bytes, distance, duration) rounds first and then picks the unit; picking the unit from the raw value prints \"1024.0 KB\" instead of \"1.0 MB\"",
  "when": {
    "paths": [
      "**/*Format*.kt",
      "**/*Formatter*.kt"
    ],
    "tasks": [
      "format a file size as text",
      "write a size or unit formatting helper",
      "format a distance or duration with units"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "Foreman-Proving-Ground, report 2026-11-27-2, organisation candidate; repository episode file-size-formatter-boundary-1024-kb (Reviewer MINOR, shipped unfixed because the DoD did not list the case)"
    }
  ],
  "evidence": {
    "repos": 1,
    "review_findings": 1,
    "first": "2026-11-27",
    "last": "2026-11-27"
  }
}
---
**Never** choose the unit of a size or unit formatter (bytes, distance, duration) from the raw value and round afterwards, because a value just below a boundary rounds up to the step of the smaller unit: 1 048 575 bytes prints `"1024.0 KB"` instead of `"1.0 MB"`, and the same happens below every later boundary. Instead round first, move up one unit when the rounded value reaches the step, and test the value just below every boundary (not only the exact boundary).
