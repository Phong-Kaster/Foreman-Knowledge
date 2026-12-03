---
{
  "id": "behaviour-for-every-entry-tested-per-entry",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "A behaviour that holds for every entry of an enum (every busy kind, every tab) is tested once per entry by iterating the enum itself, never one random entry or a hand-typed list of names",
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
    },
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-12-01, organisation candidate: a per-entry proof looped over hand-typed enum names and skipped one silently"
    },
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-12-03-3, organisation candidate: a per-entry proof picked one random entry (repository lesson template-apply-test-loops-every-template-and-checks-colour)"
    }
  ],
  "evidence": {
    "repos": 1,
    "occurrences": 4,
    "first": "2026-11-19",
    "last": "2026-12-03"
  }
}
---
**Never** prove a behaviour that applies to every entry of an enum (every busy or loading kind, every tab of a sheet, every template) with a test that runs only one entry, picked by hand or at random, because a later change that makes the behaviour per-entry passes unnoticed, and a random pick makes a failure appear and vanish between runs. Instead run the case once per entry (a loop or a parameterised test over `.entries`), each driven from its own real state, not from one shared fake state.

**Never** loop over a hand-typed list of entry names either, because a name the enum lacks is skipped silently. Iterate the enum's entries, fail when an entry the requirement names is missing, and assert the number of cases produced.
