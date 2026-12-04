---
{
  "id": "removed-name-grepped-across-every-source-set",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "When a module, pack or package name is removed or split, grep the old name across main, test, every build-variant source set and the docs, and build the release variant once",
  "when": {
    "paths": [
      "**/settings.gradle.kts",
      "**/build.gradle.kts",
      "**/src/release/**",
      "**/src/test/**"
    ],
    "tasks": [
      "rename or split a module",
      "split an asset pack",
      "rename a package",
      "remove a module",
      "move files to another module"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-12-04, organisation candidate; repository episode pack-split-left-the-old-pack-name-in-the-release-fetcher: a split asset pack left the old name in a release-only fetcher, its test and the docs; the reviewer blocked it as CRITICAL"
    }
  ],
  "evidence": {
    "repos": 1,
    "tasks": 1,
    "first": "2026-12-03",
    "last": "2026-12-03"
  }
}
---
**Never** finish removing, renaming or splitting a module, asset pack or package after fixing only the code the default build compiles, because a constant naming the old name in a release-only (or other variant-only) source set is never compiled by the debug build, a test that uses the same old name keeps passing against it, and the docs keep telling integrators to use a name that no longer exists: everything stays green and the release build fails at runtime. Instead, in the same change:

1. Grep the old name (as a string, a module path and a package) across main, test, every build-variant source set (`src/release`, `src/debug`, flavours) and the docs, and fix each hit.
2. Make the tests use the new name, so a leftover old name fails them.
3. Build (or at least compile) the release variant once before calling it done.
