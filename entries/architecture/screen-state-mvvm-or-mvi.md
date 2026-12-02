---
{
  "id": "screen-state-mvvm-or-mvi",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "Android screens: one UiState per screen always; move a screen to MVI (sealed Intent + onIntent) when its state is coupled; never mix both in one screen",
  "when": {
    "paths": [
      "**/*ViewModel.kt",
      "**/*UiState.kt",
      "**/*Intent.kt"
    ],
    "tasks": [
      "add a screen",
      "add a ViewModel",
      "add state or a user action to a ViewModel",
      "refactor a screen's state",
      "fix a screen that shows a spinner and an error at once"
    ]
  },
  "author": "human",
  "sources": [
    {
      "note": "owner's ruling 2026-12-02: MVVM and MVI may be mixed in one repository, chosen per screen, after reading an article on MVVM vs MVI in Compose"
    }
  ]
}
---
**Never** expose one screen's UI state as several separate `StateFlow`s (`isLoading`, `name`, `error`…), because nothing keeps them consistent: two updates land in two frames and the screen shows a spinner and an error at once. That is the floor for every screen: one `XxxUiState` data class in one `MutableStateFlow`, changed only with `update { it.copy(…) }`, collected with `collectAsStateWithLifecycle()`.

Above that floor, choose **per screen**, not per repository:

1. **MVVM with one UiState** (the default): the ViewModel has plain functions (`onRetry()`, `onNameChange(…)`), each updating the one state. Settings, static lists, detail screens.
2. **MVI**: add `XxxIntent.kt`, a `sealed interface` of everything the user can do, and one `fun onIntent(intent: XxxIntent)`; the Layout takes `onIntent: (XxxIntent) -> Unit = {}` instead of one callback per action. Move a screen to MVI when any of these holds:
   - two or more async results can change the same fields (load, refresh and retry; a search typed while the previous one is in flight);
   - a field's valid values depend on another field (a form with validation, checkout, a multi-step flow the user moves back and forth in);
   - a bug on the screen needs a sequence of actions to reproduce: log each intent and the state it produced, and replay the list.

Either way:

- **Never** mix the two inside one screen (some actions through `onIntent`, others through direct functions), because the guarantee that state changes in one place only is gone. One repository may hold both kinds of screen.
- Model states that exclude each other (loading / error / content) as a sealed type inside the UiState, not as independent booleans: MVI with `isLoading` and `error` side by side still allows both.
- Every async branch clears its in-progress flag on failure too (`try`/`catch` or `finally`), or the screen stays loading.
- One-shot events (navigation, snackbar, toast) are not state: `ui/one-shot-message-is-a-consumed-event`.
- Moving a screen from MVVM to MVI is a refactor of that screen only, in its own commit; never convert working screens just to make them uniform.
- A repository whose own conventions fix one pattern for every screen keeps it until the owner says to migrate.
