# Foreman-Knowledge

**What every Foreman run learns, kept in one place, and the process that keeps it true.**

This repository holds two things:

- **Organisation Knowledge**: the rules and lessons that hold in *every* project, whatever the
  repository: the owner's own code-style, layout and UI rules, and what was learned the hard way about a
  technology stack (Kotlin, Compose, Gradle, testing, devices…).
- **Dreaming**: the process that writes that Knowledge. It reads the transcripts of past Claude Code
  sessions, distils them into short entries, and proposes them as pull requests that a person reviews.

> The agent forgets. The repository doesn't.
> Scripts count. Models judge. The owner decides.
> Nothing is learned until a person merges it.

📖 **Prefer to read this as a web page?** Open [`docs/index.html`](docs/index.html): the same content,
bilingual (English / Tiếng Việt), with a navigable sidebar. This README stays the source of truth.

## Contents

- [1. What is Dreaming?](#1-what-is-dreaming)
  - [The short version](#the-short-version)
  - [What is a Knowledge Entry?](#what-is-a-knowledge-entry)
  - [Why it exists](#why-it-exists)
  - [The words this page uses](#the-words-this-page-uses)
- [2. How to use it](#2-how-to-use-it)
  - [Before you start](#before-you-start)
  - [Install the skill once](#install-the-skill-once)
  - [Learn from one repository: `/dream`](#learn-from-one-repository-dream)
  - [Share what is generic: `/dream org`](#share-what-is-generic-dream-org)
  - [Add a rule by hand](#add-a-rule-by-hand)
  - [Reviewing and merging](#reviewing-and-merging)
  - [Steering Dreaming](#steering-dreaming)
- [3. How Dreaming works](#3-how-dreaming-works)
  - [3.1 The cycle at a glance](#31-the-cycle-at-a-glance)
  - [3.2 A repository pass, step by step](#32-a-repository-pass-step-by-step)
  - [3.3 An organisation pass, step by step](#33-an-organisation-pass-step-by-step)
  - [3.4 Who does what](#34-who-does-what)
  - [3.5 The Knowledge Entry](#35-the-knowledge-entry)
  - [3.6 How Knowledge reaches a Worker](#36-how-knowledge-reaches-a-worker)
  - [3.7 Confidence and forgetting](#37-confidence-and-forgetting)
  - [3.8 The one metric: first-attempt rate](#38-the-one-metric-first-attempt-rate)
  - [3.9 Safety guarantees](#39-safety-guarantees)
- [4. What's in this repository](#4-whats-in-this-repository)
- [5. Working on this repository](#5-working-on-this-repository)
- [6. Status](#6-status)

---

## 1. What is Dreaming?

### The short version

[Foreman](https://github.com/Phong-Kaster/Foreman) builds features with AI agents that start every task
with an empty memory. Whatever an agent learned yesterday (that a build fails a certain way, that the
owner corrected a habit) is gone today unless someone writes it down.

**Dreaming is that someone.** The name comes from what sleep does for people: the day is replayed, what
mattered is kept, the noise is dropped. A **Dreaming Pass** replays past sessions in the same way:

1. It reads what happened: every error, every retry, every correction a person typed.
2. It keeps what is worth remembering as short **Knowledge Entries**: "**Never** X, because Y;
   instead Z."
3. It drops what was noise, merges what was said twice, and retires what turned out to be wrong.
4. It proposes the result as a **pull request**. Only after a person merges it does any agent see it.

The next time a Foreman Worker starts a task, the entries that apply to that task are put in its brief.
The mistake that cost an attempt last week is now a line it reads before it writes any code.

### What is a Knowledge Entry?

A **Knowledge Entry** is the one thing this repository stores: **one rule or lesson, in one markdown
file.** Every entry under `entries/` is one, and so is everything Dreaming writes. Foreman reads
nothing else: a rule that is not an entry does not reach an agent.

An entry has two parts:

1. **A header** (JSON between two `---` lines): its name, what kind it is, a one-line summary, and
   **when** it applies: which files, which error text, which kind of task.
2. **A body**: the rule itself, short, written as an instruction.

A real one, shortened (`entries/code-style/kotlin-no-trailing-lambda.md`):

```text
---
{
  "id": "kotlin-no-trailing-lambda",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "Kotlin: pass every lambda argument by name inside the parentheses, never as a trailing lambda",
  "when": { "paths": ["**/*.kt", "**/*.kts"], "tasks": ["write or edit Kotlin code"] },
  "author": "human",
  "check": "trailing_lambda"
}
---
**Never** pass a lambda after the closing parenthesis (a trailing lambda), because the owner's style is
that every lambda argument is named inside the parentheses; instead write it by name:

- `Row(verticalAlignment = …, content = { … })`
- `IconButton(onClick = onUndo, content = { … })`
```

Read it as: *whenever a Worker touches a `.kt` or `.kts` file, remind it of this rule; and because it
names a `check`, also fail its build if it adds a trailing lambda anyway.*

Entries come from two places: **Dreaming** writes them from past sessions, and **you** can write one
yourself ([Add a rule by hand](#add-a-rule-by-hand)). Either way, a person merges it before any agent
sees it. Every field is explained in [3.5 The Knowledge Entry](#35-the-knowledge-entry).

### Why it exists

Foreman's goal is simple to state: **more tasks right on the first attempt.** Every second attempt has
one of four causes, and each cause has its own fix:

| Cause | What it means | Who fixes it |
|---|---|---|
| `missing` | No entry covered what went wrong. | Dreaming: write the entry. |
| `not_delivered` | An entry covered it, but the Worker's brief did not carry it. | Foreman: deliver it. |
| `ignored` | The brief carried it and the Worker broke it anyway. | A **check**: a script that fails the build. |
| `new` | Nobody could have known. | Nothing yet; the next pass may learn it. |

Dreaming measures that rate on every pass and names the cause of every retry, so the next change goes
where it helps most.

### The words this page uses

| Term | Meaning |
|---|---|
| **Knowledge Entry** | One markdown file: a JSON frontmatter (id, kind, triggers, evidence) and a short body. The unit of everything here. |
| **Episode** | What happened once: the task, what was tried, what failed, what fixed it. |
| **Lesson** | What several episodes add up to, written as an instruction. |
| **Solution** | How a recurring kind of work is done well, as numbered steps. Learned only from merged commits. |
| **Repository Knowledge** | Entries true for one repository. They live in that repository, under `.harness/knowledge/`. |
| **Organisation Knowledge** | Entries true in any repository. They live here, under `entries/`. |
| **Dreaming Pass** | One run of `/dream` (one repository) or `/dream org` (the organisation). |
| **Steering File** | [`DREAMING.md`](DREAMING.md): the owner's instructions on what Dreaming should care about and what it should ignore. |
| **Watermark** | Where the last pass stopped reading, so the next one starts there. |

---

## 2. How to use it

### Before you start

| You need | Why |
|---|---|
| **A clone of this repository** | The skill runs from it, and `/dream org` writes its pull requests here. |
| **Claude Code**, logged in | The skill runs inside it; it dispatches the analyst agents. |
| **Python 3** | Every script uses the standard library only. Nothing to `pip install`. |
| **git** and **GitHub CLI (`gh`)**, logged in | A pass pushes a branch and opens its pull request with `gh`. |
| **A repository that uses Foreman** | Its Claude Code sessions are what a repository pass reads. |

### Install the skill once

Link the skill into your user skills, so it always runs the latest `main` of this clone (Windows):

```bat
mklink /J "%USERPROFILE%\.claude\skills\dream" "D:\Valve\Personal\Foreman-Knowledge\skills\dream"
```

On macOS or Linux, `ln -s <clone>/skills/dream ~/.claude/skills/dream` does the same. Pulling this
repository updates the skill; there is nothing to reinstall.

### Learn from one repository: `/dream`

Open Claude Code in a repository that uses Foreman and type:

```text
/dream
```

- **What it reads:** that repository's Claude Code sessions (worktrees included) since the last pass.
  The first pass starts after the last report a pass committed, or else 7 days back. At most 20 sessions
  per pass, oldest first.
- **What it produces:** a pull request on a `dream/<date>` branch that changes only
  `.harness/knowledge/`. Its description is written for a reviewer who did not follow the run: every
  change comes with what happened and why it is proposed.
- **Where it can start:** from any branch, even with uncommitted changes. A pass works in a worktree of
  its own and never touches your checkout or your default branch.
- **A second pass before you merge** adds to the same pull request instead of opening another.
- **Foreman runs it for you** at the end of every run that ends `DONE` or `DONE_PARTIAL`
  ([ADR-054](https://github.com/Phong-Kaster/Foreman/blob/main/docs/adr/ADR-054-a-run-ends-by-proposing-what-it-taught-as-a-pull-request-of-its-own.md)).
- **Language:** the pull request is written in `language` from `~/.foreman/config.json` (`en` by
  default, or `vi`). The entries themselves are always English, because every Worker brief is.

### Share what is generic: `/dream org`

From anywhere, type:

```text
/dream org
```

It reads no transcripts. Instead, it reads what the repository passes already produced: the "For the
organisation" candidates of every report it has not read yet, and every repository's accepted entries
(a general rule sometimes hides inside a local one). It proposes new entries, edits and retirements for
`entries/` here, as one pull request on a `dream/org-<date>` branch.

Add `--repo <path>` for a repository that has reports but never ran `/dream` from this machine.

### Add a rule by hand

Dreaming learns from what already happened. When you already **know** a rule you want in every
project, such as a code-style preference, write it yourself. Plain text is not enough: it has to
become a [Knowledge Entry](#what-is-a-knowledge-entry), or Foreman never reads it.

**The easy way: ask Claude.** In Claude Code, opened in this repository, say the rule in your own
words, for example:

```text
Add a rule to Foreman-Knowledge: every lambda must be passed by name inside the parentheses,
like content = { … }; never someComposable { … }.
```

Claude checks whether an entry already says it (then it proposes an edit instead of a duplicate),
writes the entry with `"author": "human"`, validates it, and opens a pull request. You merge.

**By hand**, in five steps:

1. Start from an up-to-date `main` on a new branch:
   ```bash
   git checkout main && git pull --ff-only && git checkout -b rule/<id>
   ```
2. Pick an **area** (an existing folder under `entries/` when one fits: `code-style`, `ui`,
   `architecture`, `testing`…) and an **id** (kebab-case, unique, never reused). Look first: if an
   entry already covers the rule, edit that one instead.
3. Create `entries/<area>/<id>.md` from this template:
   ```text
   ---
   {
     "id": "<id, same as the file name>",
     "kind": "lesson",
     "tier": "organisation",
     "status": "accepted",
     "summary": "<one line, at most 200 characters: the rule itself>",
     "when": {
       "paths":  ["**/*.kt"],
       "tasks":  ["write or edit Kotlin code"],
       "errors": []
     },
     "author": "human"
   }
   ---
   **Never** <X>, because <Y>; instead <Z>.

   - `<a short example of the right way>`
   ```
   - `when` decides **when a Worker is reminded**. Fill at least one list: a file glob (organisation
     globs start with `**` or `*`), a kind of task, or an exact error text.
   - Name no repository's path, file, commit or feature: an organisation entry must stay true in any
     app. The validator refuses one that names a repository's source path.
4. Validate. Exit 0 and `N/N entries valid` means it is accepted by the schema:
   ```bash
   python -I skills/dream/scripts/entry.py validate entries
   ```
5. Commit, push, open a pull request and merge it.

**When it takes effect:** at the next Foreman launch, which pins the latest `main` of this repository.
From then on, every Worker whose task touches matching files gets the rule's summary in its brief.

**Want it enforced, not just reminded?** A reminder can be ignored. To fail the build instead, the rule
needs a `"check"`: a small function in `skills/dream/scripts/checks.py` that finds the violation in
the lines a Worker adds (the four existing ones are examples). That is code, so it comes with tests, in
its own pull request.

### Reviewing and merging

Every pass ends with a pull request, and **merging it is the only way Knowledge reaches an agent.**

1. Open the link the pass prints.
2. Read each change: what it says, why it is proposed, when a Worker will be reminded of it. An edit of
   an entry a person wrote is shown first, with its difference.
3. Merge to accept it all. To keep some of it, edit or delete files on the branch first, then merge.
   Close the pull request to reject it all.

Nothing is lost by closing: the sessions a pass read are not proposed again, and anything that recurs
will be found again by a later pass.

### Steering Dreaming

[`DREAMING.md`](DREAMING.md) is the Steering File. Every role in a pass reads it first, and it outranks
every prompt. It says:

- **Care about:** code-style violations, build and test failures, anything a person corrected by hand,
  work that needed more than one attempt.
- **Ignore:** environment noise such as search timeouts, and Foreman's own mechanics (guard refusals,
  permission denials). Findings about Foreman go to Foreman as suggestions, not into Knowledge.
- **How to write:** the shape of a Lesson, a Solution and an Episode.

Only the owner edits it. Change it to change what Dreaming pays attention to.

---

## 3. How Dreaming works

### 3.1 The cycle at a glance

```text
  Foreman run / your session              (Claude Code transcripts, ~/.claude/projects)
            │
            ▼
  /dream  ── repository pass ──────────────────────────────────────────────┐
   1 prepare   script   pick sessions after the watermark, digest each     │
                        to ≤ 30 KB, measure, count confidence, batch       │
   2 analyse   Sonnet   one analyst per batch, in parallel → findings      │
   3 judge     model    the orchestrator merges, keeps, drops, retires     │
   4 land      script   validate all → write → commit → push → PR          │
            │                                                              │
            ▼                                                              │
  PR  dream/<date>  ──► owner merges ──► .harness/knowledge/ (repository)  │
                                              │                            │
                                              │ "For the organisation"     │
                                              ▼ candidates in the report   │
  /dream org ── organisation pass ── judge ── land ──► PR dream/org-<date> │
                                              │                            │
                                              ▼ owner merges               │
                                     entries/ here (organisation)          │
            ┌─────────────────────────────────┘                            │
            ▼                                                              │
  Next Foreman run: every Worker brief carries the entries                 │
  that apply to its task; its compile step runs their checks ──────────────┘
```

### 3.2 A repository pass, step by step

| Step | Who | What happens |
|---|---|---|
| **1. Prepare** | `dream.py prepare` | Finds the base: the open Dreaming pull request's branch if there is one, else the remote default branch. Checks out a worktree of it under `~/.foreman/dream/<repository>/<stamp>/tree`. Selects the sessions newer than the watermark (`.harness/knowledge/dreaming.json`), turns each into a digest of at most 30 KB, measures the first-attempt rate, counts confidence, and splits the digests into batches of about 60 KB. Prints the plan. |
| **2. Analyse** | Sonnet analysts | One analyst per batch, all in parallel. Each reads the Steering File, the store's `PROJECT.md`, and its digests, and returns findings as JSON: entries to add, edit, merge or retire; why each retry happened; suggestions for Foreman; candidates for the organisation. Analysts write nothing else. |
| **3. Judge** | The orchestrator (the session that ran `/dream`) | Merges findings that say the same thing, keeps what recurred or what a person corrected, drops what the Steering File ignores or an existing entry already says, decides each retirement candidate, and writes a plain-language *why* for every change. Writes all of it to one `decisions.json`. |
| **4. Land** | `dream.py land` | Validates every entry before writing any (one invalid entry and nothing is written), regenerates `PROJECT.md`, keeps the report in `.harness/knowledge/dreaming/<date>.md`, advances the watermark, commits only `.harness/knowledge/`, pushes the `dream/…` branch and opens the pull request, or comments on the open one. A pass that changes nothing opens nothing. |
| **5. Report** | The orchestrator | Tells you the pull request link, the first-attempt rate and the cause of each retry, what was added, edited or retired, the organisation candidates and the Foreman suggestions. |

Why digests: a raw transcript can be 90 MB. A model never reads one; it reads a digest that keeps what a
pass needs (the person's own messages, clustered errors, files written, entries read, merged commits,
each subagent's role, brief and verdict) and nothing else.

### 3.3 An organisation pass, step by step

| Step | Who | What happens |
|---|---|---|
| **1. Prepare** | `dream_org.py prepare` | Checks this clone is on `main`, clean and not behind `origin`. Gathers, for each known repository, the reports not yet read by an organisation pass and its accepted entries, plus the current `entries/` here. |
| **2. Judge** | The orchestrator | Applies the **tier test** to every candidate: *moved to another app without changing a word, is it still true?* What passes is rewritten with no path, file:line, commit, feature or screen name. It prefers editing an existing entry to adding a near-duplicate. |
| **3. Land** | `dream_org.py land` | Validates everything (an organisation entry that names one repository's path or commit is refused), writes it on a new `dream/org-<date>` branch, keeps the report in `dreaming/<date>.md`, commits, pushes, opens the pull request, and records the reports it read so they are never proposed twice. `main` is never touched. |
| **4. Report** | The orchestrator | The pull request link, and one line per proposal. |

### 3.4 Who does what

Dreaming splits the work by what each part is good at. **Anything that can be counted or checked is a
script. Anything that needs judgement is a model. Anything that changes what agents are told is a
person.**

| Part | Does | Never does |
|---|---|---|
| **Scripts** (Python, standard library, no network, no model) | Select sessions, digest them, measure the first-attempt rate, count confidence, validate every entry, write, commit, push, open the pull request. | Judge what is worth keeping. |
| **Analysts** (Sonnet, one per batch, in parallel) | Read digests and propose findings, with examples and counts. | Write any file except their own findings. |
| **Orchestrator** (the session running `/dream`) | Merge, judge, decide, explain each change for the reviewer. | Edit an entry or `PROJECT.md` by hand, or commit anything the scripts did not. |
| **Owner** | Writes the Steering File; merges or closes every pull request. | — |

### 3.5 The Knowledge Entry

Every entry has the same shape in both tiers. The full format, the source of truth Foreman reads, is
[`schema/knowledge-entry.md`](schema/knowledge-entry.md).

```text
---
{
  "id": "kotlin-no-trailing-lambda",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "Kotlin: pass every lambda argument by name inside the parentheses, never as a trailing lambda",
  "when": {
    "paths":  ["**/*.kt", "**/*.kts"],
    "tasks":  ["write or edit Kotlin code"],
    "errors": ["Named arguments are prohibited for non-Kotlin functions"]
  },
  "author": "human",
  "check": "trailing_lambda"
}
---
**Never** pass a lambda after the closing parenthesis, because …; instead …
```

The fields that matter most:

| Field | What it does |
|---|---|
| `kind` | `episode`, `lesson` or `solution`. |
| `tier` | `repository` or `organisation`, decided by the tier test above. |
| `status` | `proposed`, `accepted` or `retired`. Only `accepted` entries reach an agent. |
| `summary` | One line, at most 200 characters: the only part an agent sees before it decides to open the entry. |
| `when` | The triggers that recall it: an error text, a file glob, a kind of task. |
| `constraint` | Repository lessons only: carried verbatim in every Worker brief, whatever the task. |
| `check` | The name of a script check that enforces the lesson on the lines a Worker adds. |
| `evidence`, `confidence` | How often and where it was met; how often it was used and helped. |
| `cites` | Repository entries only: `path:line` references, verified on every pass. |

A body stays short (at most 4 KB, aim for under 2 KB). A lesson reads "**Never** X, because Y; instead
Z." An episode is a short story. A solution is numbered steps naming the files they touch.

### 3.6 How Knowledge reaches a Worker

Foreman never reads the entry format itself. It calls four commands of
[`knowledge.py`](skills/dream/scripts/knowledge.py), so the format can change without Foreman changing
([ADR-051](https://github.com/Phong-Kaster/Foreman/blob/main/docs/adr/ADR-051-foreman-reaches-knowledge-only-through-foreman-knowledges-three-command-port.md)):

| Command | Used for |
|---|---|
| `constraints` | Every repository Constraint, verbatim and in order: the block every Worker brief carries. |
| `recall` | The summary line of each entry that applies to a task: its files match `when.paths`, or its error contains a `when.errors` text. Repository and organisation, best first, at most 8. |
| `add` | Files an entry the engine drafted during a run (repository tier only), validated first. |
| `check` | Runs the check of every entry whose `when.paths` match a changed file, on the added lines only. The Worker's compile step runs it, so a learned rule fails before review. |

At launch, Foreman pins one commit of this repository's `main` into the consumer's `.harness/org/`, so
every run reads one fixed version of the Organisation Knowledge. A hook refuses to start a Worker whose
brief lacks its Constraints or its recalled entries
([ADR-052](https://github.com/Phong-Kaster/Foreman/blob/main/docs/adr/ADR-052-a-worker-is-dispatched-only-with-a-complete-brief-and-its-compile-step-runs-the-learned-checks.md)).

Four checks exist today: `trailing_lambda`, `kdoc_author`, `hardcoded_ui_string`,
`string_in_every_locale`. A lesson that keeps being broken (`ignored` twice) is a candidate for a new
one: *a rule enforced by a script is a rule; a rule living only in a prompt is a wish.*

### 3.7 Confidence and forgetting

`confidence.py` counts, on every pass, for every accepted entry:

- **used**: a session's Worker brief recalled it, a session opened it, or a session wrote a file its
  `when.paths` match;
- **helped**: it was used, and that session shows none of the entry's own failures (no error with its
  `when.errors` text, no check violation tagged with its id).

An entry used at least 5 times that helped less than 30% of them becomes a **retire candidate**. The
orchestrator decides: the failures may be a new problem at the same code, not the entry being wrong.

An entry is retired (`status: retired`, with `retired_because`) only when a citation it makes is gone
or contradicts it, its source commit is reverted, a new Constraint or open issue points at the same
code, or its confidence fails as above. **Never for being unused.** In a repository, a pass retires
directly in its pull request; here, retirement is proposed like any other change.

### 3.8 The one metric: first-attempt rate

`metrics.py` reads the digests and counts, per Foreman task (T-001, T-002…), whether any Worker
dispatched for it was a second try. The task and the attempt come from the Worker's brief header
(`# WORKER BRIEF - T-003 (attempt 2 of 3)`), falling back to the Worker's name.

```text
first-attempt rate = tasks accepted on their first attempt / all tasks
```

Every pass reports this rate and names the cause of each retry (`missing`, `not_delivered`, `ignored`,
`new`; see [Why it exists](#why-it-exists)). Over time it shows whether Dreaming is making Foreman
better.

### 3.9 Safety guarantees

- **A person merges every change.** No pass writes to a default branch or to `main` here.
- **A pass never touches your checkout.** It works in a worktree of its own.
- **All or nothing.** Every entry is validated before any is written. One invalid entry, and nothing
  is written; the reason is printed.
- **Only merged work teaches a Solution.** A Solution needs a commit on the default branch.
- **The organisation tier stays generic.** `entry.py` refuses an organisation entry that names a
  repository's source path, `file:line` or commit.
- **Headless is safe.** When Foreman runs `/dream` at the end of a run, there is nobody to ask: a pass
  never waits for an answer, and a refusal ends it with the reason as its last line.

---

## 4. What's in this repository

```text
README.md                     this page (source of truth)
docs/index.html               the same content as a bilingual web page
DREAMING.md                   the Steering File: what Dreaming cares about and ignores (owner-only)
schema/knowledge-entry.md     the Knowledge Entry format, the source of truth Foreman reads
entries/<area>/<id>.md        Organisation Knowledge, one entry per file
dreaming/<date>.md            reports of /dream org passes (a repository's reports stay in that repository)
skills/dream/SKILL.md         the /dream skill: the orchestrator's instructions
skills/dream/prompts/         the session-analyst and orchestrator prompts
skills/dream/scripts/         Python 3, standard library only, no network, no model
skills/dream/tests/           pytest; fixtures are real transcript lines copied verbatim
```

**Organisation Knowledge today:** 72 entries in 12 areas. The largest are `testing` (21),
`architecture` (14), `ui` (8), `code-style` (7) and `build`, `docs` (5 each); the rest are `tooling`,
`imaging`, `media`, `device`, `git`, `workflow`.

**Scripts** (run each as `python -I <script> …`):

| Script | Does |
|---|---|
| `dream.py prepare <repo>` / `land <workdir>` | The two script steps of a repository pass (§3.2). |
| `dream_org.py prepare` / `land <workdir>` | The two script steps of an organisation pass (§3.3). |
| `digest.py <repo> <out> [--days N] [--limit N]` | One ≤ 30 KB JSON digest per session (worktrees included), plus `index.json` with the watermark. |
| `metrics.py <digest_dir>` | The first-attempt rate. |
| `confidence.py <knowledge_dir> <digest_dir>` | Used / helped per entry; retire candidates. |
| `apply.py <knowledge_dir> <decisions.json>` | Applies a pass's decisions: the only way a pass writes. |
| `pr_body.py` | The pull request's title and body (English or Vietnamese). |
| `entry.py validate <dir>` | Validates every entry under a folder; exit 1 on any error. Every write goes through `entry.write`. |
| `knowledge.py constraints / recall / add / check` | The port Foreman uses (§3.6). |
| `match.py`, `checks.py` | Recall by trigger; the line checks behind `knowledge.py check`. |
| `project.py generate <knowledge_dir>` | Rebuilds a consumer's `PROJECT.md` from its entries. Never edit `PROJECT.md` by hand. |
| `project.py compare <old> <new>` | Same Constraints, same order? |
| `convert.py <copy_of_knowledge_dir>` | One-off: turns a hand-written `PROJECT.md` into entries. Run it on a copy. |

---

## 5. Working on this repository

Run the tests:

```bash
python -m pytest skills/dream/tests -q
```

Digest a repository by hand, to see what a pass would read:

```bash
python -I skills/dream/scripts/digest.py D:/Valve/Personal/Kanso <out> --days 7 --limit 20
```

Rules for agents working here:

- Never write an entry except through `entry.write`; never edit `DREAMING.md`.
- A test fixture is a real transcript line copied verbatim, never a tidied one.
- No dependency outside the standard library (pytest for tests only).
- When this README changes, update `docs/index.html` (both languages) in the same commit.

The design and every decision behind it: Foreman's
[ADR-050](https://github.com/Phong-Kaster/Foreman/blob/main/docs/adr/ADR-050-dreaming-lives-in-foreman-knowledge-and-curates-knowledge-out-of-band.md)
and [the Dreaming plan](https://github.com/Phong-Kaster/Foreman/blob/main/docs/proposals/2026-11-11-dreaming-plan.md).

---

## 6. Status

| | |
|---|---|
| **Built** | Phases P1–P6 of the Dreaming plan. `/dream` first ran end to end on Foreman-Proving-Ground on 2026-11-16 with no manual step (`db532b7`). 87 tests pass. |
| **In use** | Foreman runs `/dream` at the end of every `DONE` / `DONE_PARTIAL` run. Seven organisation passes so far (2026-11-16 → 2026-11-26). |
| **Not built yet** | `/dream` starting by itself after a Loop Branch is merged. |
| **Owner to do** | `DREAMING.md` is still marked *Draft, 2026-11-13*: edit it and delete the note to make it yours. |
