---
{
  "id": "behaviour-for-every-entry-tested-per-entry",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "A behaviour that holds for every entry of an enum (every busy kind, every tab) is tested once per entry, each from its own real state",
  "when": {
    "paths": [
      "**/src/test/**/*.kt"
    ],
    "tasks": [
      "test a behaviour shared by every enum entry",
      "test every tab of a sheet",
      "test a busy or loading state"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-11-20-3, organisation candidate: a tap-block test ran one busy kind out of three; a tabbed sheet's tests skipped tabs (repository lesson sheet-tab-tests-cover-every-tab-and-order)"
    }
  ],
  "evidence": {
    "repos": 1,
    "occurrences": 2,
    "first": "2026-11-19",
    "last": "2026-11-20"
  }
}
---
**Never** prove a behaviour that applies to every entry of an enum (every busy or loading kind, every tab of a sheet) with a test that runs only one entry, because a later change that makes the behaviour per-entry passes unnoticed. Instead run the case once per entry (a loop or a parameterised test over `.entries`), each driven from its own real state, not from one shared fake state.
