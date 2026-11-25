---
{
  "id": "parallel-compiles-of-one-module-collide",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "Two agents compiling the same Gradle module at once collide in the shared Kotlin incremental cache; an error naming a class the other agent is writing is not your bug",
  "when": {
    "errors": [
      "Storage already registered",
      "Unresolved reference"
    ],
    "tasks": [
      "compile a module while another agent compiles it",
      "write one slice of a split task",
      "run parallel workers on one repository"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-11-25, organisation candidate: parallel workers' compiles of one module hit 'Storage already registered' and missing class files; a task's two compile failures were these collisions, not its own code"
    }
  ],
  "evidence": {
    "repos": 1,
    "tasks": 1,
    "compile_failures": 2,
    "first": "2026-11-25",
    "last": "2026-11-25"
  }
}
---
**Never** treat a compile failure as a defect in your own change when another agent is compiling the same Gradle module at the same moment, because both compiles write the module's shared Kotlin incremental cache and build outputs: the cache reports `Storage already registered`, class files go missing, and the error can name a class the other agent is still writing. Editing code to "fix" it wastes an attempt and can break the other agent's work.

Instead:

1. Read the error: if it names nothing you touched (a class from another slice, a missing class file, a cache-storage error), it is a collision.
2. Wait until the other compile has finished, then run the same compile once more, unchanged.
3. Never delete build or cache folders, and never stop a shared Gradle daemon to clear it (see `never-stop-a-shared-gradle-daemon`).
4. If the error survives a quiet rerun, it is real: fix it as usual.
