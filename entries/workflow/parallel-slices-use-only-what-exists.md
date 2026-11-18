---
{
  "id": "parallel-slices-use-only-what-exists",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "A parallel slice must not compile against a class or helper a sibling slice is still writing; write the shared helper first and quote its exact signature",
  "when": {
    "errors": [
      "Unresolved reference"
    ],
    "tasks": [
      "split a task into parallel slices",
      "write one slice of a split task"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-11-18, organisation candidate; repository lesson slice-code-references-sibling-slice-class"
    }
  ],
  "evidence": {
    "repos": 1,
    "tasks": 2,
    "failed_workers": 4,
    "compile_errors": 6,
    "first": "2026-11-17",
    "last": "2026-11-18"
  }
}
---
**Never** use, from one slice of a split task, a class, function or helper that a sibling slice is writing at the same time, because the slices are written apart and its name and signature are a guess: in two tasks, slices referenced classes another slice had not made yet, or had moved or renamed, and four Workers failed to compile with `Unresolved reference`.

Instead:

- When splitting: write the shared helper first, in its own file, as its own step; then quote its exact signature in every slice brief that uses it.
- When writing a slice: search the tree for the name before using it; if it is not there, write only against what exists and say in the report what the slice still needs.
