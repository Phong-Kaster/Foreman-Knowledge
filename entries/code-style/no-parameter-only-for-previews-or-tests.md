---
{
  "id": "no-parameter-only-for-previews-or-tests",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "Never add a parameter, default or pass-through to a composable only so a preview or test can run",
  "when": {
    "paths": [
      "**/*.kt"
    ],
    "tasks": [
      "write a composable",
      "add a preview",
      "add a screenshot test"
    ]
  },
  "author": "human",
  "sources": [
    {
      "note": "seeded from the owner's user-level CLAUDE.md rules (ADR-050, plan P2)"
    }
  ]
}
---
**Never** add a parameter to a private or single-screen composable only so previews or screenshot tests run without the ads SDK or another dependency (e.g. `bannerSlot: @Composable () -> Unit = {}`), because it is indirection that serves nothing in production; instead write the dependency directly, e.g. `bottomBar = { CustomBannerAdContent(adGroup = AdsProvider.bannerHome) }`.

- A slot parameter is justified only for a shared composable reused by several screens that each need a different value.
- If a preview breaks, guard inside the composable with `LocalInspectionMode.current`; do not add a parameter.
- The same holds for defaults and pass-throughs that exist only for tests or previews.
