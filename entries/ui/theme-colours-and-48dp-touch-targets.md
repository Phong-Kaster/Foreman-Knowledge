---
{
  "id": "theme-colours-and-48dp-touch-targets",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "Compose controls take colours from MaterialTheme roles, never hard-coded values, and keep touch targets of at least 48 dp; tabs carry Role.Tab",
  "when": {
    "paths": [
      "**/*.kt"
    ],
    "tasks": [
      "add a sheet tab",
      "add tiles or chips",
      "write a control"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox) repository lesson sample-controls-use-theme-roles-and-48dp-targets: a Reviewer blocked hard-coded colours (Critical) and flagged 36 dp tiles and tabs without Role.Tab (MAJOR)"
    }
  ],
  "evidence": {
    "repos": 1,
    "reviewers_blocked": 1,
    "first": "2026-11-19",
    "last": "2026-11-19"
  }
}
---
**Never** hard-code a UI colour (`Color(0xFF2B2B33)`, `Color.White` labels, a fixed gradient) or make a touch target smaller than 48 dp, because the control breaks under another theme (an unselected ring disappears, a dark tile stays dark) and small targets fail accessibility review. Instead take colours from `MaterialTheme.colorScheme` roles (`outlineVariant`, `surfaceVariant`, `onSurface` …), size touch targets to at least 48 dp, and give tabs `Role.Tab` semantics. When the app's own design tokens exist, use them.
