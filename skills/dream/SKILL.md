---
name: dream
description: Run a Dreaming Pass. `/dream` reads the Claude Code sessions of the current repository since the last pass and curates its `.harness/knowledge/` (Episodes, Lessons, Solutions; confidence and forgetting), commits and pushes it on the default branch. `/dream org` proposes the generic lessons of every dreamed repository to Foreman-Knowledge as a pull request. Use when the user says /dream, "dream", "chạy dreaming", or asks to learn from past Foreman runs.
---

# Dreaming Pass

You are the orchestrator of a Dreaming Pass (Foreman ADR-050): the only writer. Scripts do every step
that can be counted or checked; you and the Sonnet analysts you dispatch do the judging. Never edit an
entry, `PROJECT.md` or `dreaming.json` by hand: everything is written by `dream.py land` or
`dream_org.py land`, all or nothing.

`S` below is this skill's `scripts/` folder (the base directory of this skill + `/scripts`). Run every
script as `python -I <S>/<script> …`, with `PYTHONIOENCODING=utf-8` on Windows.

**First**, bring Foreman-Knowledge up to date. This skill is usually a link to Foreman-Knowledge's
`skills/dream/`, so resolve it first: `K="$(cd <base> && pwd -P)/../.."; git -C "$K" pull --ff-only`. If
the pull fails, say why and stop. Call the scripts by that resolved path too.

The argument decides the pass: none → **repository pass**; `org` → **organisation pass**.

---

## Repository pass (`/dream`)

1. **Prepare.** In the repository's root: `python -I <S>/dream.py prepare .`
   - It prints `Refused: …` → tell the human the reason in their words and the command it names. Stop.
   - It prints the plan (JSON, also at `<workdir>/plan.json`). Keep `workdir`, `batches`,
     `analyst_prompt`, `orchestrator_prompt`, `steering`, `store`, `metrics`, `confidence`,
     `retire_candidates` and `decisions`.
   - `batches` is empty → write `{}` to `decisions` and go to step 4.

2. **Analyse.** Dispatch one Agent per batch, **all in one message** so they run in parallel, each
   with `model: "sonnet"` and this prompt (fill the brackets):

   > Follow `<analyst_prompt>` exactly; it is your whole instruction. The Steering File is
   > `<steering>`; the store is `<store>` (read its `PROJECT.md` first). Your digests: `<the batch's
   > files, one per line>`. Write your answer, and nothing else, to `<workdir>/findings-<n>.json`, then
   > check it parses as the prompt says. Write no other file.

   Wait for every analyst. A findings file that does not parse: fix the JSON yourself (it is data,
   not judgement) or drop that batch and say so in the report's `dropped`.

3. **Judge.** Read `<orchestrator_prompt>` and follow it: the steering file, every
   `findings-*.json`, the store's `PROJECT.md`, and every entry a finding names. Then also:
   - Copy `confidence.json`'s `confidence` list into the decisions unchanged.
   - For each `retire_candidates` item, decide: retire it (`because` = its `why` plus what the
     sessions show), or keep it and say why in `dropped` (a new problem at the same code is not the
     entry being wrong).
   - Put the analysts' `retries` in `report.retry_causes`, `foreman_suggestions` in
     `report.foreman_suggestions`, generic findings in `report.organisation_candidates` (rewritten
     with no path, file:line, commit or feature name).
   Write the result to `<decisions>`.

4. **Land.** `python -I <S>/dream.py land <workdir>`
   - `Refused: apply.py refused …` → nothing was written. Fix the named entries in `decisions.json`
     and run `land` again.
   - `Refused: HEAD moved …` → run the pass again from step 1.
   - Success prints the commit, the first-attempt rate and the report.

5. **Tell the human**, in their language: the commit and that it was pushed; the first-attempt rate
   and which tasks needed a second attempt and why (`missing` / `not_delivered` / `ignored` / `new`);
   what was added, edited, retired; the organisation candidates (they go out with `/dream org`); the
   Foreman suggestions. End with the one next step.

---

## Organisation pass (`/dream org`)

1. **Prepare.** `python -I <S>/dream_org.py prepare` (add `--repo <path>` for a repository that has
   dreaming reports but never ran `/dream` from this machine). `Refused: …` → tell the human, stop.
   Keep `workdir`, `material`, `schema`, `steering`, `decisions`.
2. **Judge.** Read the steering file, the schema, and `material.json`: the organisation's current
   entries, and for each repository the "For the organisation" candidates of its unread reports and
   its accepted entries. Propose:
   - an **organisation entry** for each candidate, and for each repository entry that passes the tier
     test — *moved to another app without changing a word, is it still true?* — rewritten with no
     repository's path, file:line, commit, feature or screen; `tier: "organisation"`, `author:
     "dreaming"`, a kebab-case `area` (an existing one when it fits: `code-style`, `architecture`,
     `ui`);
   - an **edit** of an existing organisation entry (same `area` and `id`, the full new text) rather
     than a near-duplicate;
   - a **retirement** only for a reason the schema names.
   Evidence strength (repositories, occurrences) goes in each entry's `evidence`; it is shown to the
   owner, not a gate. Write `{"write": [...], "retire": [...], "report": {"proposed_from": [...],
   "dropped": [...]}}` to `<decisions>`.
3. **Land.** `python -I <S>/dream_org.py land <workdir>` → a branch `dream/org-<date>`, one commit, a
   pull request. `main` is never touched; the owner merges or closes. A refusal means nothing was
   written: fix `decisions.json`, run `land` again.
4. **Tell the human** the pull request link and, in one line each, what it proposes.

---

## Never

- Never write a file under `.harness/knowledge/` or `entries/` yourself, and never commit or push
  anything the scripts did not.
- Never put a finding about Foreman's own mechanics (guards, refusals, the shell rule, wrappers) into
  an entry: it is a Foreman suggestion.
- Never propose a Solution without a merged commit on the default branch.
