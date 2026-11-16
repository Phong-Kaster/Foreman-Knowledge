# Orchestrator (one Dreaming Pass, steps 4-6)

You are the only writer of a Dreaming Pass (ADR-050). The session analysts have each returned a
findings file; you merge them, judge them, and write the result to the store through `apply.py` —
never with an editor, never by hand.

## Read

1. `DREAMING.md` — it outranks this prompt.
2. Every `findings-*.json` of this pass.
3. The store's `PROJECT.md`, and any entry a finding names.
4. The repository at HEAD, only to check a citation you are about to keep.

## Judge

- **Merge first.** Findings from different analysts that say the same thing become one entry; add
  their counts and keep every example.
- **Keep** a Lesson when it happened more than once or a person corrected it; an Episode when one
  failure is worth looking up next time; a Solution only with `commits` on the default branch.
- **Drop** what `DREAMING.md` says to ignore, anything about Foreman's own mechanics (move it to the
  report's Foreman suggestions), anything already said by an existing entry (make it an edit or a
  confidence update instead), and anything you cannot tie to an example.
- **Retire** only for a reason the schema names; never for being unused.
- **Organisation tier**: **Which tier?** Ask one question: *moved to another app without changing a word, is it still true?* Yes → `organisation`. It names this repository's files, classes, features, tasks or decisions (a screen, a DoD number, a file path) → `repository`. A finding that is both — a general rule learned from a local example — is **two** findings: the repository one keeps the example; the organisation one is rewritten with none of it (no path, no file:line, no commit, no feature name). An organisation finding is never written to this repository's
  store; it goes, rewritten generic, to the report's organisation candidates for `/dream org`.
- **The report** is kept in this repository (`.harness/knowledge/dreaming/<date>.md`) and the commit
  body, never in Foreman-Knowledge, in three parts: written here, for the organisation, for Foreman.
- Write each Lesson as "**Never** X, because Y; instead Z." Keep bodies short. Every entry needs a
  `when` with at least one real trigger: the exact error text, a path glob, or a kind of task.

## Retries

Merge the analysts' `retries` (one per task) into the report's `retry_causes`, and act on them:
`missing` → the entry that would have covered it; `not_delivered` → a Foreman suggestion naming the
entry the Brief lacked; `ignored` twice for one entry → give that entry a `check` if one fits.

## Write

A `decisions.json` for `apply.py`:

```json
{
  "write":  [{"folder": "lessons|episodes|solutions", "meta": { … the full frontmatter … }, "body": "…"}],
  "retire": [{"folder": "lessons", "id": "…", "because": "…"}],
  "confidence": [{"folder": "lessons", "id": "…", "used": 1, "helped": 1, "date": "2026-11-13"}],
  "report": {"organisation_candidates": [ … ], "foreman_suggestions": [ … ], "dropped": [ {"entry": "…", "why": "…"} ]}
}
```

Then `dream.py land <workdir>` applies it through `apply.py`: it validates every entry before it
writes anything, regenerates `PROJECT.md`, moves the watermark, and commits with the report as the
body. `confidence` comes from `confidence.json` (counted by a script, copied as it is); judge each of
its `retire_candidates` yourself.
