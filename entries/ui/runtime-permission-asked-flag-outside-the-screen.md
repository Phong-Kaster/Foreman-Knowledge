---
{
  "id": "runtime-permission-asked-flag-outside-the-screen",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "Keep a runtime permission prompt's 'already asked' flag outside screen-scoped state, and gate only the action that needs the permission",
  "when": {
    "paths": [
      "**/*.kt"
    ],
    "tasks": [
      "ask for a runtime permission the first time a feature is used",
      "ask for notification permission",
      "add a permission prompt"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "Foreman-Proving-Ground report 2026-11-16-3, organisation candidate; repository episode music-permission-gate-first-attempt-blocked: the Reviewer blocked the first attempt on three points"
    }
  ],
  "evidence": {
    "repos": 1,
    "reviewers_blocked": 1,
    "first": "2026-11-16",
    "last": "2026-11-16"
  }
}
---
**Never** keep the 'already asked' flag of a first-time runtime-permission prompt in screen-scoped state (`rememberSaveable`, a ViewModel field), and never wrap both directions of a toggle (play and pause, on and off) in the permission gate, because the flag resets on every visit so the dialog comes back, and the opposite action, which needs no permission, opens it. Instead keep the flag outside the screen — a process-wide object, or a persisted store when it must outlive the process (follow the app's own session rule for prompts) — gate only the action that needs the permission, and test that a denied state actually issues the request, not only that nothing crashed.
