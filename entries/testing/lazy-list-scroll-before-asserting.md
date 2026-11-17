---
{
  "id": "lazy-list-scroll-before-asserting",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "Compose tests: scroll a LazyRow/LazyColumn to an item before asserting on or tapping it; prove position from its LazyListState",
  "when": {
    "errors": [
      "Failed: assertExists",
      "could not find any node that satisfies"
    ],
    "paths": [
      "**/src/test/**/*.kt",
      "**/src/androidTest/**/*.kt"
    ],
    "tasks": [
      "write a Compose UI test",
      "test a scrolling row or list"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "Photo-Edit-Toolbox-knowledge, report 2026-11-17, repository lessons sample-test-scroll-tool-row-entry and tool-row-keeps-place-proved-by-lazy-list-state (Reviewer blocked the un-scrolled form twice)"
    }
  ],
  "evidence": {
    "repos": 1,
    "reviews_blocked": 2,
    "first": "2026-11-17",
    "last": "2026-11-17"
  }
}
---
**Never** assert on or tap an item of a `LazyRow` / `LazyColumn` without scrolling to it first, because a lazy list composes only what is on screen: an item off screen has no node, and a test that passes today fails when an item is added or the screen is narrower. Instead call `performScrollToNode(hasTestTag(...))` on the list before every presence check or click.

**Never** prove that an item "is still in view" (keeps its place after navigation) with an un-scrolled `assertIsDisplayed()`; instead read the list's `LazyListState` (`firstVisibleItemIndex`, `layoutInfo.visibleItemsInfo`) and assert on it.
