---
{
  "id": "screen-package-layout",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "Android screens: one package per screen with Screen/Fragment, UiState, ViewModel, component/ and model/",
  "when": {
    "paths": [
      "**/ui/**/*.kt",
      "**/feature/**/*.kt"
    ],
    "tasks": [
      "add a screen",
      "move or restructure a screen",
      "add a composable to a screen"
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
Each screen is one package, e.g. `photoedit/`, holding exactly:

1. `PhotoEditFragment.kt` (Navigation Component) or `PhotoEditScreen.kt` (Navigation 2/3): the entry, plus its private stateless `PhotoEditLayout(uiState, …, callbacks with = {} defaults)` and that layout's previews.
2. `PhotoEditUiState.kt`: only what the layout decides; KDoc `@param` per field.
3. `PhotoEditViewModel.kt`; when the screen uses MVI, also `PhotoEditIntent.kt` (the sealed interface of the user's actions) next to `PhotoEditUiState.kt` (`architecture/screen-state-mvvm-or-mvi`).
4. `component/` (never `components/`): every composable the screen draws, one public composable per file named with the screen prefix (`PhotoEditToolRow`); its private helpers and private `@Preview`s in the same file; related components grouped in a subfolder (`component/panel/AdjustPanel.kt`).
5. `model/`: the screen's own enums, data classes and business types.

- KDoc with `@author Phong-Kaster` on every type, function, composable and test (`code-style/kdoc-author-on-every-declaration`).
- Never `internal`. `private` only for a composable that belongs to one screen; a composable reused by several screens is public and lives in the app's shared `ui/component/`.
- Previews: plain `@Preview`; with a light and a dark theme, two `@Preview`s (not `@PreviewLightDark`).
- A repository's own CLAUDE.md that says otherwise wins until the owner says to migrate it.
