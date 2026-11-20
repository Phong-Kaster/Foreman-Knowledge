---
{
  "id": "parallel-slices-use-only-what-exists",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "A parallel slice must not compile against what a sibling slice is still writing; a constructor and its DI line, or a resource and its reference, go in one slice",
  "when": {
    "errors": [
      "Unresolved reference",
      "No value passed for parameter"
    ],
    "tasks": [
      "split a task into parallel slices",
      "write one slice of a split task",
      "change a constructor",
      "add raw or asset resources"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-11-18, organisation candidate; repository lesson slice-code-references-sibling-slice-class"
    },
    {
      "note": "Foreman-Proving-Ground report 2026-11-16-3, organisation candidate; repository episode koin-repository-with-context-and-raw-resources: a raw resource referenced before another slice created it, and a new constructor parameter while the DI module still called the old constructor"
    }
  ],
  "evidence": {
    "repos": 2,
    "tasks": 4,
    "failed_workers": 6,
    "compile_errors": 8,
    "first": "2026-11-16",
    "last": "2026-11-18"
  }
}
---
**Never** use, from one slice of a split task, a class, function, helper or resource that a sibling slice is writing at the same time, because the slices are written apart and its name and signature are a guess: slices referenced classes another slice had not made yet, or had moved or renamed, and a resource id before its file existed, and Workers failed to compile with `Unresolved reference`.

Instead:

- When splitting: keep together what fails to compile apart — a constructor change and the dependency-injection line that calls it (`No value passed for parameter`), a resource and the code that references it. Write a shared helper first, in its own file, as its own step; then quote its exact signature in every slice brief that uses it.
- When writing a slice: search the tree for the name before using it; if it is not there, write only against what exists and say in the report what the slice still needs.
