---
{
  "id": "text-field-has-a-label-or-placeholder",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "Never ship a text field with no placeholder and no label: TalkBack announces only 'edit box' and a sighted user sees an empty box",
  "when": {
    "paths": [
      "**/*.kt"
    ],
    "tasks": [
      "add a text field",
      "add an input bar",
      "add a search box"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "Foreman-Proving-Ground, report 2026-11-27, organisation candidate (Notes screen input bar, raised in review)"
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
**Never** ship a text field (`TextField`, `OutlinedTextField`, `BasicTextField`) with neither a placeholder nor a label, because TalkBack announces only "edit box" and a sighted user sees an empty box with no hint of what to type. Instead give it a placeholder or label string, added in every locale the app ships and read from resources, in the same change.
