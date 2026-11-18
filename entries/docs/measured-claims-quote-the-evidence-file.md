---
{
  "id": "measured-claims-quote-the-evidence-file",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "Docs that claim measured results quote the evidence file, never the formula's target, the reference's value or a 'not yet measured' placeholder",
  "when": {
    "paths": [
      "**/docs/**/*.md",
      "**/*.md"
    ],
    "tasks": [
      "record measured numbers",
      "document a comparison with a reference",
      "write design notes"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-11-19-2, organisation candidate; repository lesson design-notes-record-measured-numbers-from-match-file: reviewers blocked five tasks on targets, the reference's numbers presented as ours, missing rows or a placeholder"
    }
  ],
  "evidence": {
    "repos": 1,
    "tasks": 5,
    "first": "2026-11-18",
    "last": "2026-11-19"
  }
}
---
**Never** write "our measured numbers" from the formula's target, from the reference's own values, or leave "estimates, not yet measured" in a committed doc, because a reviewer checks the doc against the run's evidence and blocks it (five tasks were sent back this way). Instead run the measurement first, open the evidence file it wrote, copy every row from it, and name that file next to the table. A row you could not measure is marked missing, never filled in.
