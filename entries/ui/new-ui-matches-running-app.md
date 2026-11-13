---
{
  "id": "new-ui-matches-running-app",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "New UI for an existing app: screenshot the running app, reuse its source assets and tokens, inherit its design",
  "when": {
    "tasks": [
      "design or mock up new UI for an existing app",
      "add a new screen to an existing app",
      "build an HTML mockup of the app"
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
When designing new UI for an existing app (screens, HTML mockups, boards):

1. Screenshot the app running on a device or emulator first, and make the result match it.
2. Do not redraw what the app already has: find it in the source (layouts/Compose, drawables and vector icons, colors and tokens, fonts, strings, dimens) and reuse it verbatim — the same SVG `pathData`, the same token values.
3. Draw from scratch only what the app genuinely lacks, and say which parts were reused and which are new.
4. Inherit the app's design language from its theme in source: colors, typography (families, sizes, weights), shapes and corner radii, spacing, elevation, component style, icon style, copy tone — never invented values or framework defaults.

Compare the result against the screenshot before calling it done.
