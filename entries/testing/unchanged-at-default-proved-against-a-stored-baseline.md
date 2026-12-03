---
{
  "id": "unchanged-at-default-proved-against-a-stored-baseline",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "Prove 'a new feature at its default leaves the old output unchanged' against a stored pre-change hash or fixture, never by rendering twice with the new code",
  "when": {
    "paths": [
      "**/src/test/**/*.kt"
    ],
    "tasks": [
      "add a pass to a rendering pipeline",
      "prove a new option is a no-op at its default"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-12-03, organisation candidate"
    }
  ],
  "evidence": {
    "repos": 1,
    "first": "2026-12-03",
    "last": "2026-12-03"
  }
}
---
**Never** prove that a new feature at its default value leaves the existing output unchanged by rendering twice with the new code (feature off vs feature at default), because both renders run the same new code: a change the new code makes to every output passes the comparison. Instead pin the output of the code before the change (a stored hash or fixture image recorded on the old code) and compare against it, and add one test per new pass asserting it draws nothing at its default.
