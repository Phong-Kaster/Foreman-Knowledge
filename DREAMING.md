# Steering File

Owned by the human; no agent ever writes it. Every role in a Dreaming Pass reads it first.
It tells Dreaming what matters and what to ignore (ADR-050).

> **Draft, 2026-11-13** — filled from the owner's own example of 2026-11-11 ("care about code-style
> violations and build failures; ignore search timeouts"). Edit freely; delete this note when it is
> yours.

## Care about

- Code-style violations of the organisation rules in `entries/code-style/` and how often each recurs.
- Build and test failures, and what fixed them.
- Anything a person had to correct by hand in an interactive session — the strongest signal there is.
- Work that took more than one Worker attempt, and why the first attempt failed.

## Ignore

- Search timeouts (`Ripgrep search timed out`): an environment fact, not a lesson.
- Foreman's own mechanics — guard refusals, permission denials, the shell chaining rule. Those are
  findings about Foreman, not about the code; they go to Foreman's Suggestion Box, not to Knowledge.

## How to write

- A Lesson as "**Never** X, because Y; instead Z."
- A Solution as numbered steps naming the files they touch.
- An Episode as: the task, what was tried, what failed, what fixed it.
- English, short; one entry per idea.
