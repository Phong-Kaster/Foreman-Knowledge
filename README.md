# Foreman-Knowledge

**Every Foreman run learns something. This repository keeps it, checks it, and hands it to the next run.**

That is the whole idea. The rest of this page explains it slowly — small words first, precise words second.

> The agent forgets. The repository doesn't.
> Scripts count. Models judge. The owner decides.
> Nothing is learned until a person merges it.

📖 **Prefer to read this as a web page?** [**phong-kaster.github.io/Foreman-Knowledge**](https://phong-kaster.github.io/Foreman-Knowledge/) — the same content, bilingual (English / Tiếng Việt), as ten linked pages with a table of contents. This README stays the source of truth.

## Contents

- [1. What is it?](#1-what-is-it)
  - [Explain it like I'm five](#explain-it-like-im-five)
  - [Now the grown-up version](#now-the-grown-up-version)
  - [What a Knowledge Entry looks like](#what-a-knowledge-entry-looks-like)
  - [Why it exists](#why-it-exists)
- [2. How to use it](#2-how-to-use-it)
  - [Before you start](#before-you-start)
  - [Install the skill once](#install-the-skill-once)
  - [Connect it to Foreman](#connect-it-to-foreman)
  - [Learn from one repository: `/dream`](#learn-from-one-repository-dream)
  - [Share what is generic: `/dream org`](#share-what-is-generic-dream-org)
  - [Add a rule by hand](#add-a-rule-by-hand)
  - [Reviewing and merging](#reviewing-and-merging)
  - [Steering Dreaming](#steering-dreaming)
  - [What it will not do](#what-it-will-not-do)
- [3. The principles behind it](#3-the-principles-behind-it)
  - [a) The night shift that reads the diaries](#a-the-night-shift-that-reads-the-diaries)
  - [b) Scripts count, models judge, the owner decides](#b-scripts-count-models-judge-the-owner-decides)
  - [c) Two notebooks: one per house, one for the whole company](#c-two-notebooks-one-per-house-one-for-the-whole-company)
  - [d) A rule a script checks is a rule](#d-a-rule-a-script-checks-is-a-rule)
  - [e) Forgotten for being wrong, never for being quiet](#e-forgotten-for-being-wrong-never-for-being-quiet)
  - [Word swaps](#word-swaps)
- [4. How Dreaming works, in detail](#4-how-dreaming-works-in-detail)
  - [4.1 The cycle at a glance](#41-the-cycle-at-a-glance)
  - [4.2 A repository pass, step by step](#42-a-repository-pass-step-by-step)
  - [4.3 An organisation pass, step by step](#43-an-organisation-pass-step-by-step)
  - [4.4 The roles](#44-the-roles)
  - [4.5 The Knowledge Entry format](#45-the-knowledge-entry-format)
  - [4.6 How Knowledge reaches a Worker](#46-how-knowledge-reaches-a-worker)
  - [4.7 Scopes: rules that hold only in some apps](#47-scopes-rules-that-hold-only-in-some-apps)
  - [4.8 Confidence and forgetting](#48-confidence-and-forgetting)
  - [4.9 The one metric: first-attempt rate](#49-the-one-metric-first-attempt-rate)
  - [4.10 Safety guarantees](#410-safety-guarantees)
- [What's in this repo](#whats-in-this-repo)
  - [The scripts](#the-scripts)
- [What Foreman-Knowledge depends on](#what-foreman-knowledge-depends-on)
- [Working on this repository](#working-on-this-repository)
- [Status](#status)

---

## 1. What is it?

### Explain it like I'm five

[Foreman](https://github.com/Phong-Kaster/Foreman) hires builders who **forget everything every morning**. Foreman makes that work with a notebook on the desk: before stopping, each builder writes down what they did, and the next builder reads it.

But a notebook only helps *that one house*. And builders write a lot of noise in it. So this repository adds two things:

**Thing 1 — A night shift.**
While the builders sleep, someone reads their diaries from the day: every mistake, every retry, every time you had to correct them. They keep what is worth remembering as short rules — *"Never do X, because Y; do Z instead."* They throw away the noise, merge what was said twice, and cross out what turned out to be wrong. That night shift is called **Dreaming**, because that is what sleep does for people: replay the day, keep what mattered, drop the rest.

**Thing 2 — A company handbook.**
Some rules are true in one house only (*"this house's front door sticks"*). Others are true in every house the company ever builds (*"always label the fuse box"*). The second kind goes into one handbook that **every** builder on **every** job reads before starting. That handbook is this repository.

And one rule above both:

**Rule — Nothing goes in a notebook or the handbook until you sign it.**
The night shift never writes directly. It hands you a proposal. You read it, cross out what you disagree with, and sign. Only then does any builder see it.

That's Foreman-Knowledge. The night shift is why the same mistake is not paid for twice. The handbook is why a lesson learned in one project helps every other project. Your signature is why nothing wrong slips in unnoticed.

### Now the grown-up version

Foreman-Knowledge is the **knowledge layer of Foreman**. Foreman's agents start every task with an empty context; this repository decides what they are told before they write any code, and keeps that information accurate over time. It is two pieces:

| Piece | What it is | Where |
|---|---|---|
| **Organisation Knowledge** | The rules and lessons that hold in *every* repository: the owner's code-style, layout and UI rules, and what was learned the hard way about a stack (Kotlin, Compose, Gradle, testing, devices…). One markdown file per rule — a **Knowledge Entry**. | `entries/<area>/<id>.md` |
| **Dreaming** (`/dream`) | The process that writes Knowledge. It reads the transcripts of past Claude Code sessions, distils them into entries, and proposes them as a pull request a person reviews. It also ships `knowledge.py`, the only door through which Foreman reads any of it. | `skills/dream/` |

```mermaid
flowchart LR
  A["(1) Foreman runs<br/>and your own sessions<br/>Claude Code transcripts"]
  B["(2) /dream<br/>reads them, proposes<br/>repository lessons"]:::ai
  C["(3) You merge<br/>the repository's<br/>Dreaming PR"]:::you
  D["(4) /dream org<br/>lifts what holds<br/>in every app"]:::ai
  E["(5) You merge<br/>the organisation PR<br/>into entries/"]:::you
  F["(6) The next Foreman run<br/>briefs every Worker<br/>with what applies"]:::fm
  A --> B --> C --> D --> E --> F
  F -.->|its sessions are read by the next pass| A
  classDef you fill:#FDF0D6,stroke:#D98C10,color:#3A2600
  classDef code fill:#E9ECF1,stroke:#6B7380,color:#1B1E24
  classDef ai fill:#DCEBFF,stroke:#3D7FD9,color:#0E2A52
  classDef wk fill:#DDF5E7,stroke:#2E9E62,color:#0F3B23
  classDef fm fill:#ECE3FF,stroke:#7E57D9,color:#2A1659
```

*The big picture: from a session that went wrong to a rule the next run reads.* Colour says who acts: amber is you, grey a script, blue the Dreaming orchestrator, green an analyst, violet Foreman.

**In one line:** Dreaming proposes, you merge, Foreman delivers. Nothing reaches an agent without passing through your hands twice.

**How to read it.** The numbers match the numbers in the diagram.

1. Every Foreman run, and every Claude Code session you work in, leaves a transcript under `~/.claude/projects/`. That is the raw material.
2. `/dream` reads the transcripts of one repository since its last pass and proposes lessons for that repository's `.harness/knowledge/`. Foreman starts it by itself at the end of every run that ends `DONE` or `DONE_PARTIAL`.
3. You review and merge that pull request. Until then, nothing changes.
4. `/dream org` reads what the repository passes produced and picks out what would be true in *any* app.
5. You review and merge that pull request into `entries/` here.
6. At its next launch, Foreman pins this repository's `main`. Every Worker's Brief then carries the entries that match its task. The dashed line: that run's sessions feed the next pass.

**What you get:** fewer second attempts. A mistake that cost a Worker an attempt last week becomes a line it reads before it writes any code — and, when a script can check it, a build failure it cannot hand in.

### What a Knowledge Entry looks like

A **Knowledge Entry** is the one thing this repository stores: **one rule or lesson, in one markdown file.** Foreman reads nothing else: a rule that is not an entry never reaches an agent.

An entry has two parts: a **header** (JSON between two `---` lines) saying what it is and **when** it applies, and a short **body** written as an instruction. A real one, shortened (`entries/code-style/kotlin-no-trailing-lambda.md`):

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

Read it as: *whenever a Worker touches a `.kt` or `.kts` file, remind it of this rule; and because it names a `check`, fail its compile step if it adds a trailing lambda anyway.*

Entries come from two places: **Dreaming** writes them from past sessions, and **you** can write one yourself ([Add a rule by hand](#add-a-rule-by-hand)). Either way, a person merges it before any agent sees it. Every field is described in [4.5](#45-the-knowledge-entry-format).

### Why it exists

Foreman's goal is simple to state: **more tasks right on the first attempt.** Every second attempt has one of four causes, and each cause has its own fix:

| Cause | What it means | Who fixes it |
|---|---|---|
| `missing` | No entry covered what went wrong. | Dreaming: write the entry. |
| `not_delivered` | An entry covered it, but the Worker's Brief did not carry it. | Foreman: deliver it. |
| `ignored` | The Brief carried it and the Worker broke it anyway. | A **check**: a script that fails the compile step. |
| `new` | Nobody could have known. | Nothing yet; the next pass may learn it. |

Every pass measures the first-attempt rate and names the cause of every retry, so the next change goes where it helps most ([4.9](#49-the-one-metric-first-attempt-rate)).

---

## 2. How to use it

### Before you start

| You need | Why |
|---|---|
| **A clone of this repository** | The skill runs from it, and `/dream org` opens its pull requests here. |
| **Claude Code CLI, logged in** | The skill runs inside it and dispatches the analyst agents. |
| **Python 3** | Every script uses the standard library only. Nothing to `pip install`. |
| **git** and **GitHub CLI (`gh`), logged in** | A pass pushes a branch and opens its pull request with `gh`. |
| **A repository that uses Foreman** | Its Claude Code sessions are what a repository pass reads. |

### Install the skill once

Link the skill into your user-level skills, so it always runs the `main` you last pulled:

```bat
:: Windows (cmd)
mklink /J "%USERPROFILE%\.claude\skills\dream" "<clone>\skills\dream"
```

```bash
# macOS / Linux
ln -s <clone>/skills/dream ~/.claude/skills/dream
```

Pulling this repository updates the skill. There is nothing to reinstall.

### Connect it to Foreman

Nothing to configure by hand. The first time you run `/foreman`, it asks for the path of your Foreman-Knowledge clone and remembers it in `~/.foreman/config.json`. From then on, every launch pins the commit on this repository's `main` into the consumer's `.harness/org/` (git-ignored), so a run reads one fixed version of the Organisation Knowledge from start to end.

No clone, or no Python 3? Foreman works as before, with its Knowledge kept by hand in `PROJECT.md`.

### Learn from one repository: `/dream`

Open Claude Code in a repository that uses Foreman and type:

```text
/dream
```

- **What it reads:** that repository's Claude Code sessions (worktrees included) since the last pass. The first pass starts after the last report a pass committed, or else 7 days back. At most 20 sessions per pass, oldest first.
- **What it produces:** a pull request on a `dream/<date>` branch that changes only `.harness/knowledge/`. Its description is written for a reviewer who did not follow the run: every change comes with what happened and why it is proposed.
- **Where it can start:** from any branch, even with uncommitted changes. A pass works in a worktree of its own and never touches your checkout or your default branch.
- **A second pass before you merge** adds to the same pull request instead of opening another.
- **A repository with no remote** gets no pull request: the pass ends on a local `dream/<date>` branch, and prints which branch to merge it into and the two commands that do it. It starts from your default branch, or from the branch you have checked out when that one is ahead by `.harness/knowledge/` alone. When your branch holds knowledge alone and the default branch learned too since they parted, it stops before reading any session and prints the merge to run first ([4.2](#42-a-repository-pass-step-by-step)).
- **Foreman runs it for you** at the end of every run that ends `DONE` or `DONE_PARTIAL` ([ADR-054](https://github.com/Phong-Kaster/Foreman/blob/main/docs/adr/ADR-054-a-run-ends-by-proposing-what-it-taught-as-a-pull-request-of-its-own.md)); `-NoDream` turns that off.
- **Language:** the pull request is written in `language` from `~/.foreman/config.json` (`en` by default, or `vi`). The entries themselves are always English, because every Worker Brief is.

### Share what is generic: `/dream org`

From anywhere, type:

```text
/dream org
```

It reads no transcripts. It reads what the repository passes already produced: the "For the organisation" candidates of every report it has not read yet, and every repository's accepted entries (a general rule sometimes hides inside a local one). It proposes new entries, edits and retirements for `entries/` here, as one pull request on a `dream/org-<date>` branch.

Add `--repo <path>` for a repository that has reports but never ran `/dream` from this machine.

### Add a rule by hand

Dreaming learns from what already happened. When you already **know** a rule you want in every project, such as a code-style preference, write it yourself. Plain text is not enough: it has to become a [Knowledge Entry](#what-a-knowledge-entry-looks-like), or Foreman never reads it.

**The easy way: ask Claude.** In Claude Code, opened in this repository, say the rule in your own words:

```text
Add a rule to Foreman-Knowledge: every lambda must be passed by name inside the parentheses,
like content = { … }; never someComposable { … }.
```

Claude checks whether an entry already says it (then it proposes an edit instead of a duplicate), writes the entry with `"author": "human"`, validates it, and opens a pull request. You merge.

**By hand**, in five steps:

1. Start from an up-to-date `main` on a new branch:
   ```bash
   git checkout main && git pull --ff-only && git checkout -b rule/<id>
   ```
2. Pick an **area** (an existing folder under `entries/` when one fits: `code-style`, `ui`, `architecture`, `testing`…) and an **id** (kebab-case, unique, never reused). Look first: if an entry already covers the rule, edit that one instead.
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
   - `when` decides **when a Worker is reminded**. Fill at least one list: a file glob (organisation globs start with `**` or `*`), a kind of task, or an exact error text.
   - Name no repository's path, file, commit or feature: an organisation entry must stay true in any app. The validator refuses one that names a repository's source path.
   - If the rule only makes sense in apps that have a certain part (ads, Media3…), add a `scope` ([4.7](#47-scopes-rules-that-hold-only-in-some-apps)).
4. Validate. Exit 0 and `N/N entries valid` means the schema accepts it:
   ```bash
   python -I skills/dream/scripts/entry.py validate entries
   ```
5. Commit, push, open a pull request and merge it.

**When it takes effect:** at the next Foreman launch, which pins the latest `main`. From then on, every Worker whose task touches matching files gets the rule's summary in its Brief (in a consumer store kept by topic, the topic's rule itself: see [Topics](#topics-the-rule-in-the-brief-not-its-title)).

**Want it enforced, not just reminded?** A reminder can be ignored. To fail the compile step instead, the rule needs a `"check"`: a small function in `skills/dream/scripts/checks.py` that finds the violation in the lines a Worker adds (the four existing ones are examples). That is code, so it comes with tests, in its own pull request.

### Reviewing and merging

Every pass ends with a pull request, and **merging it is the only way Knowledge reaches an agent.**

1. Open the link the pass prints.
2. Read each change: what it says, why it is proposed, when a Worker will be reminded of it, and whether a script checks it. An edit of an entry a person wrote is shown first, with its difference.
3. Merge to accept it all. To keep only some of it, edit or delete files on the branch first, then merge. Close the pull request to reject it all.

For a repository pass after a Foreman run: merge the run's own pull request first, then the Dreaming one. The next run is briefed with what you merged.

Nothing is lost by closing: the sessions a pass read are not proposed again, and anything that recurs will be found again by a later pass.

### Steering Dreaming

[`DREAMING.md`](DREAMING.md) is the **Steering File**. Every role in a pass reads it first, and it outranks every prompt. It says:

- **Care about:** code-style violations, build and test failures, anything a person corrected by hand, work that needed more than one attempt.
- **Ignore:** environment noise such as search timeouts, and Foreman's own mechanics (guard refusals, permission denials). Findings about Foreman go to Foreman as suggestions, not into Knowledge.
- **How to write:** the shape of a Lesson, a Solution and an Episode.

Only the owner edits it. Change it to change what Dreaming pays attention to.

### What it will not do

| You might expect | What actually happens |
|---|---|
| Lessons appear in agents' Briefs as soon as a pass ends | Nothing changes until you merge the pull request. |
| A pass edits your branch | It works in its own worktree and changes only `.harness/knowledge/` (or `entries/` here), on its own `dream/…` branch. |
| A rule nobody triggered for a month disappears | Entries are never retired for being unused, only for being wrong ([4.8](#48-confidence-and-forgetting)). |
| A project-specific rule becomes an organisation rule | Only what passes the tier test, rewritten with no repository's path, file, commit or feature name. |
| Dreaming starts by itself after you merge a Loop Branch | Not built yet. Today it runs at the end of a Foreman run, or when you type `/dream`. |

---

## 3. The principles behind it

Five ideas carry the whole design. Small words first, real name second.

### a) The night shift that reads the diaries

*An agent remembers nothing between tasks. Its transcript remembers everything. Dreaming reads the transcripts after the work, not during it, and turns them into a few short rules.*

Doing it after the run, in a separate pull request, keeps the two jobs apart: the run is judged on its code, the pass on its lessons, and you can accept one without the other.
→ *out-of-band curation* ([ADR-050](https://github.com/Phong-Kaster/Foreman/blob/main/docs/adr/ADR-050-dreaming-lives-in-foreman-knowledge-and-curates-knowledge-out-of-band.md))

### b) Scripts count, models judge, the owner decides

*Anything that can be counted or checked is a script. Anything that needs judgement is a model. Anything that changes what agents are told is a person.*

A model never selects sessions, never writes a file, never commits. It reads digests and decides what is worth keeping. A script validates every entry before any is written, and a person merges. Each part does only the job it is reliable at.
→ *the division of labour* ([4.4](#44-the-roles))

### c) Two notebooks: one per house, one for the whole company

*A lesson is either true for one repository, or true for any repository. Never both.*

The test is one question: **moved to another app without changing a word, is it still true?** If yes, it is Organisation Knowledge and lives here. If no, it is Repository Knowledge and lives in that repository's `.harness/knowledge/`. A script refuses an organisation entry that names one repository's path, line or commit, so the handbook cannot fill up with one project's details.
→ *the tier test* ([4.3](#43-an-organisation-pass-step-by-step))

### d) A rule a script checks is a rule

*A rule an agent is only told can be ignored. A rule a script checks cannot be handed in broken.*

When a lesson keeps being broken although the Brief carried it (`ignored`, twice), it becomes a candidate for a **check**: a function that scans the lines a Worker added and fails its compile step. Four exist today: `trailing_lambda`, `no_comment`, `hardcoded_ui_string`, `string_in_every_locale`.
→ *learned checks* ([ADR-052](https://github.com/Phong-Kaster/Foreman/blob/main/docs/adr/ADR-052-a-worker-is-dispatched-only-with-a-complete-brief-and-its-compile-step-runs-the-learned-checks.md))

### e) Forgotten for being wrong, never for being quiet

*A rule about a rare situation is still right when that situation comes back.*

Every pass counts how often each entry was used and how often it helped. An entry is retired only when the evidence says it is wrong: its citation is gone, its source commit was reverted, or it keeps failing where it applies. Silence is never evidence.
→ *confidence and forgetting* ([4.8](#48-confidence-and-forgetting))

### Word swaps

| I said | The docs say |
|---|---|
| the night shift | a **Dreaming Pass**: `/dream` (one repository) or `/dream org` (the organisation) |
| a rule | a **Knowledge Entry**: one markdown file, JSON header plus short body |
| what happened once | an **Episode** |
| what several episodes add up to | a **Lesson**, written as an instruction |
| how a recurring job is done well | a **Solution**, numbered steps, learned only from merged commits |
| the notebook of one house | **Repository Knowledge**, in that repository's `.harness/knowledge/` |
| the company handbook | **Organisation Knowledge**, in `entries/` here |
| your instructions to the night shift | the **Steering File**, [`DREAMING.md`](DREAMING.md) |
| where the last pass stopped reading | the **Watermark** |
| a rule that only applies to some kinds of app | an entry with a **Scope** |

Full format: [`schema/knowledge-entry.md`](schema/knowledge-entry.md). The design and every decision behind it: Foreman's [ADR-050](https://github.com/Phong-Kaster/Foreman/blob/main/docs/adr/ADR-050-dreaming-lives-in-foreman-knowledge-and-curates-knowledge-out-of-band.md) and [the Dreaming plan](https://github.com/Phong-Kaster/Foreman/blob/main/docs/proposals/2026-11-11-dreaming-plan.md).

---

## 4. How Dreaming works, in detail

Sections 1–3 explain the idea. This section is the technical reference: which step runs where, which role does what, the entry format, and what is enforced by code.

### 4.1 The cycle at a glance

```mermaid
flowchart TD
  T["Claude Code transcripts<br/>~/.claude/projects"]
  subgraph RP["(1) Repository pass: /dream"]
    P1["prepare<br/>select, digest, measure, batch"]:::code
    A1["analyse<br/>one analyst per batch, in parallel"]:::wk
    J1["judge<br/>merge, keep, drop, retire"]:::ai
    L1["land<br/>validate, write, commit, PR"]:::code
    P1 --> A1 --> J1 --> L1
  end
  M1["(2) You merge<br/>.harness/knowledge/ of that repository"]:::you
  subgraph OP["(3) Organisation pass: /dream org"]
    P2["prepare<br/>unread reports, accepted entries"]:::code
    J2["judge<br/>the tier test"]:::ai
    L2["land<br/>validate, write, commit, PR"]:::code
    P2 --> J2 --> L2
  end
  M2["(4) You merge<br/>entries/ here"]:::you
  F["(5) Next Foreman run<br/>Briefs carry what applies,<br/>compile step runs the checks"]:::fm
  T --> RP --> M1 --> OP --> M2 --> F
  F -.->|new sessions| T
  classDef you fill:#FDF0D6,stroke:#D98C10,color:#3A2600
  classDef code fill:#E9ECF1,stroke:#6B7380,color:#1B1E24
  classDef ai fill:#DCEBFF,stroke:#3D7FD9,color:#0E2A52
  classDef wk fill:#DDF5E7,stroke:#2E9E62,color:#0F3B23
  classDef fm fill:#ECE3FF,stroke:#7E57D9,color:#2A1659
```

*Two passes, two merges, one delivery.* Colour says who acts: amber is you, grey a script, blue the Dreaming orchestrator, green an analyst, violet Foreman. Solid arrows lead to the next step; dashed arrows go back.

**In one line:** Scripts open and close each pass; models only judge in the middle; you merge between every stage.

**How to read it.** The numbers match the numbers in the diagram.

1. The repository pass has four steps. Only the two in the middle use a model.
2. Its pull request changes only that repository's `.harness/knowledge/`.
3. The organisation pass reads no transcripts: it reads what step 1 produced, and lifts only what passes the tier test.
4. Its pull request changes only `entries/` here.
5. Foreman pins this repository's `main` at every launch, so what you merged in step 4 reaches the next run's Workers.

### 4.2 A repository pass, step by step

| Step | Who | What happens |
|---|---|---|
| **1. Prepare** | `dream.py prepare` | Finds the base: the open Dreaming pull request's branch if there is one, else the remote default branch, else (no remote) as the table below says. Checks out a worktree of it under `~/.foreman/dream/<repository>/<stamp>/tree`. Selects the sessions newer than the Watermark (`.harness/knowledge/dreaming.json`), turns each into a digest of at most 30 KB, measures the first-attempt rate, counts confidence, and splits the digests into batches of about 60 KB. Prints the plan. |
| **2. Analyse** | Sonnet analysts | One analyst per batch, all in parallel. Each reads the Steering File, the store's `PROJECT.md` and its digests, and returns findings as JSON: entries to add, edit, merge or retire; why each retry happened; suggestions for Foreman; candidates for the organisation. Analysts write nothing else. |
| **3. Judge** | The orchestrator (the session that ran `/dream`) | Merges findings that say the same thing, keeps what recurred or what a person corrected, drops what the Steering File ignores or an existing entry already says, decides each retirement candidate, and writes a plain-language *why* for every change. Writes all of it to one `decisions.json`. |
| **4. Land** | `dream.py land` | Validates every entry before writing any (one invalid entry and nothing is written; a hand edit to `PROJECT.md` stops it too, naming the entry to change), regenerates `PROJECT.md`, keeps the report in `.harness/knowledge/dreaming/<date>.md`, advances the Watermark, commits only `.harness/knowledge/`, pushes the `dream/…` branch and opens the pull request, or comments on the open one. With no remote it leaves the branch local and prints where to merge it. A pass that changes nothing opens nothing. |
| **5. Report** | The orchestrator | Prints the pull request link, the first-attempt rate and the cause of each retry, what was added, edited or retired, the organisation candidates and the Foreman suggestions. |

**Where a pass starts when there is no remote.** Decided before any session is read:

| The branch you have checked out | The pass starts from |
|---|---|
| is the default branch, has added nothing to `.harness/knowledge/`, or HEAD is detached | the default branch |
| has knowledge the default branch lacks, and its own commits touch nothing else | your branch; merge the pass into it |
| has knowledge the default branch lacks, beside commits that touch code (a Loop Branch) | the default branch, so the code stays out; the plan's `note` says which knowledge the pass does not see |
| has commits that touch only `.harness/knowledge/`, and the default branch changed it too since they parted | nothing: refused, with the `git merge` to run first |

**Why digests.** A raw transcript can be 90 MB. A model never reads one; it reads a digest that keeps what a pass needs — the person's own messages, clustered errors, files written, entries read, merged commits, each subagent's role, Brief and verdict — and nothing else.

### 4.3 An organisation pass, step by step

| Step | Who | What happens |
|---|---|---|
| **1. Prepare** | `dream_org.py prepare` | Checks this clone is on `main`, clean and not behind `origin`. Gathers, for each known repository, the reports not yet read by an organisation pass and its accepted entries, plus the current `entries/` here. |
| **2. Judge** | The orchestrator | Applies the **tier test** to every candidate: *moved to another app without changing a word, is it still true?* What passes is rewritten with no path, `file:line`, commit, feature or screen name. It prefers editing an existing entry to adding a near-duplicate, and names a scope when the rule holds only in some apps. |
| **3. Land** | `dream_org.py land` | Validates everything (an organisation entry that names one repository's path or commit is refused), writes it on a new `dream/org-<date>` branch, keeps the report in `dreaming/<date>.md`, commits, pushes, opens the pull request, and records the reports it read so they are never proposed twice. `main` is never touched. |
| **4. Report** | The orchestrator | The pull request link, and one line per proposal. |

### 4.4 The roles

| Role | What it is | Does | Never does | Model |
|---|---|---|---|---|
| **Scripts** | Python 3, standard library, no network, no model | Select sessions, digest them, measure, count confidence, validate every entry, write, commit, push, open the pull request | Judge what is worth keeping | none |
| **Analyst** | Read-only helper, one per batch, in parallel | Reads digests and proposes findings, with examples and counts | Write any file except its own findings | **Sonnet** |
| **Orchestrator** | The session running `/dream` | Merges, judges, decides, explains each change for the reviewer | Edit an entry or `PROJECT.md` by hand, or commit anything the scripts did not | the session's model |
| **Owner** | You | Writes the Steering File; merges or closes every pull request | — | — |

### 4.5 The Knowledge Entry format

Every entry has the same shape in both tiers. The full format, the source of truth Foreman reads, is [`schema/knowledge-entry.md`](schema/knowledge-entry.md).

| Field | What it does |
|---|---|
| `id` | Kebab-case, unique, the same as the file name, never reused. |
| `kind` | `episode`, `lesson` or `solution`. |
| `tier` | `repository` or `organisation`, decided by the tier test. |
| `status` | `proposed`, `accepted` or `retired`. Only `accepted` entries reach an agent. |
| `summary` | One line, at most 200 characters: the only part an agent sees before it decides to open the entry. |
| `when` | The triggers that recall it: `paths` (file globs), `tasks` (kinds of work), `errors` (exact error text). |
| `scope` | Organisation only, optional: the kinds of app it holds in (`ads`, `imaging`, `media3`). Absent, it holds everywhere ([4.7](#47-scopes-rules-that-hold-only-in-some-apps)). |
| `constraint` | Repository only: carried verbatim in every Worker Brief, whatever the task. |
| `check` | The name of a script check that enforces the lesson on the lines a Worker adds. |
| `evidence`, `confidence` | How often and where it was met; how often it was used and helped. |
| `cites` | Repository only: `path:line` references, verified on every pass. |
| `author` | `human` for an entry a person wrote; Dreaming shows edits to these first, with their difference. |

**The body** stays short: at most 4 KB, aim for under 2 KB. A Lesson reads "**Never** X, because Y; instead Z." An Episode is a short story: the task, what was tried, what failed, what fixed it. A Solution is numbered steps naming the files they touch.

### 4.6 How Knowledge reaches a Worker

```mermaid
sequenceDiagram
  participant F as /foreman (launch)
  participant O as .harness/org/ (pinned copy)
  participant R as Orchestrator (one Iteration)
  participant K as knowledge.py
  participant W as Worker
  F->>O: pin this repository's main, write SCOPES
  R->>K: constraints
  K-->>R: every repository Constraint, verbatim
  R->>K: recall (the task's files and errors)
  K-->>R: up to 8 matching entry summaries
  R->>W: Brief = task + Constraints + recalled entries
  Note over W: a hook refuses a Brief<br/>without its recalled entries
  W->>K: check (lines the Worker added)
  K-->>W: violations of any learned check
  Note over W: fix the lines, or be sent back<br/>at most three times
```

*From a pinned commit to a Worker that cannot hand in a broken rule.*

**In one line:** Foreman never reads an entry file itself; it asks `knowledge.py` four questions, so the format can change without Foreman changing.

**How to read it.**

- Read top down, in time order. At launch, `/foreman` pins one commit of this repository into the consumer's `.harness/org/`, plus the repository's declared scopes.
- Before dispatching a Worker, the Orchestrator asks `knowledge.py` for the Constraints and for the entries that match the task. Both go into the Brief.
- A hook refuses to start a Worker whose Brief lacks the recalled entries ([ADR-052](https://github.com/Phong-Kaster/Foreman/blob/main/docs/adr/ADR-052-a-worker-is-dispatched-only-with-a-complete-brief-and-its-compile-step-runs-the-learned-checks.md)).
- The Worker's compile step runs `knowledge.py check` on the lines it added. A Worker that reports back while a check still fails is sent back to fix it ([ADR-055](https://github.com/Phong-Kaster/Foreman/blob/main/docs/adr/ADR-055-a-worker-does-not-hand-in-lines-that-break-a-learned-rule.md)).

The four commands ([ADR-051](https://github.com/Phong-Kaster/Foreman/blob/main/docs/adr/ADR-051-foreman-reaches-knowledge-only-through-foreman-knowledges-three-command-port.md)):

| Command | Used for |
|---|---|
| `constraints` | Every repository Constraint, verbatim and in order: the block every Worker Brief carries. |
| `recall` | The summary line of each entry that applies to a task: its files match `when.paths`, or its error contains a `when.errors` text. Repository and organisation, best first: an error match, then this repository, then the narrowest matching glob (`**/*ViewModel.kt` before `**/*.kt`), then an entry no check enforces, then what helped most. At most 8. In a store kept by topic, a topic that applies prints its rule verbatim and its cases, and `--topics` (the task's `Topics:` line) makes a topic apply whole; at most 4 of the 8 are topics. |
| `add` | Files an entry the engine drafted during a run (repository tier only), validated first. |
| `check` | Runs the check of every entry whose `when.paths` match a changed file, on the added lines only. |

#### Topics: the rule in the Brief, not its title

Recall used to print one summary line per entry and leave the Worker to open the file for the rule. On the Photo-Edit-Toolbox runs Workers opened 6 of the 2219 entries their Briefs listed, and the bodies were mostly a log of the times the rule had been broken. A repository store can keep its lessons by topic ([Foreman ADR-062](https://github.com/Phong-Kaster/Foreman/blob/main/docs/adr/ADR-062-knowledge-is-kept-by-topic-a-lesson-states-only-its-rule-and-the-runtime-recalls-it-for-every-worker.md)):

```text
.harness/knowledge/topics/
  notification-permission.md     rule every case shares (≤ 80 words) + cases
  notification-permission/
    android-13-plus.md           a case: Rule, Looks like, How (≤ 600 words)
    below-android-13.md
```

- A **case** is a lesson with a `topic` field and its own `when`. It states the lesson, never its history: where it was learned is in `sources`, how often in `evidence`, the story in the dream report.
- **Recall** prints a topic's path and its rule verbatim, then the paths of the cases that matched; the topic file lists the others. Summaries are left out: with them the section grew 3.9 times over 597 recorded Briefs, without them 1.6 times. Only the topic and its matched cases count as used.
- A task names topics in its `Topics:` line, chosen from `PROJECT.md`'s `## Topics`. A named topic applies even before the task touches a matching file.
- A topic may link to up to three others in `related`: topics a reader of it must also follow (permission on Android 13+ links to "one permission sheet per session"). One way, topic to topic, never a case. Recall prints their ids on a `Related:` line under the rule, never their rules, and they do not count as used; `PROJECT.md` shows them on the topic's line. `apply` and `add` refuse a link to a topic that is missing or retired, so retiring a topic means repointing every link to it in the same pass.
- `entry.py` refuses a rule over 80 words, a case over 600 (and 4 KB, as every entry), and a body naming a task id. A store without `topics/` works exactly as before.

### 4.7 Scopes: rules that hold only in some apps

Some organisation knowledge is true in every app that has a certain part, and meaningless elsewhere: an "Ad" badge on rewarded-locked content needs rewarded ads; a Media3 lesson needs Media3. A file glob cannot say that, so without scopes those entries came back in apps with no ads and no Media3.

- An organisation entry with a `scope` reaches only a repository that declared at least one of those scopes. An entry without one reaches every repository.
- A repository declares its scopes in the owner's `~/.foreman/config.json`: `"scopes": {"<repository root>": ["ads"]}`. `/foreman` writes them to `.harness/org/SCOPES` at launch; `recall` and `check` read that file.
- A repository that declared nothing gets only unscoped entries ([ADR-058](https://github.com/Phong-Kaster/Foreman/blob/main/docs/adr/ADR-058-an-organisation-entry-may-name-the-kinds-of-app-it-holds-in.md)).
- Give a scope only when the rule is about a part some apps lack. A rule about how to write Kotlin, test or document holds everywhere and has none. Reuse a scope already in use before inventing one.

### 4.8 Confidence and forgetting

`confidence.py` counts, on every pass, for every accepted entry:

- **used** — a session's Worker Brief recalled it, a session opened it, or a session wrote a file its `when.paths` match;
- **helped** — it was used, and that session shows none of the entry's own failures (no error with its `when.errors` text, no check violation tagged with its id).

An entry used at least **5** times that helped in less than **30%** of them becomes a **retire candidate**, shown to the orchestrator with its `evidence`. The orchestrator decides: the failures may be a new problem at the same code, not the entry being wrong, or a right rule broken again while it was in the Brief, which wants a check rather than a retirement.

An entry is retired (`status: retired`, with `retired_because`) only when:

| Reason | Example |
|---|---|
| A citation it makes is gone or contradicts it | The file it points at was deleted. |
| Its source commit was reverted | The fix it describes no longer exists. |
| A new Constraint or open issue points at the same code | The owner ruled differently. |
| Its confidence fails as above | Used often, rarely helped. |

**Never for being unused.** In a repository, a pass retires directly in its pull request; here, a retirement is proposed like any other change.

### 4.9 The one metric: first-attempt rate

`metrics.py` reads the digests and counts, per Foreman task (`T-001`, `T-002`…), whether any Worker dispatched for it was a second try. The task and the attempt come from the Worker's Brief header (`# WORKER BRIEF - T-003 (attempt 2 of 3)`), falling back to the Worker's name.

```text
first-attempt rate = tasks accepted on their first attempt / all tasks
```

Every pass reports this rate and names the cause of each retry (`missing`, `not_delivered`, `ignored`, `new`; see [Why it exists](#why-it-exists)). Over time it shows whether Dreaming is making Foreman better.

### 4.10 Safety guarantees

| Guarantee | Enforced by |
|---|---|
| **A person merges every change.** No pass writes to a default branch, or to `main` here. | `dream.py land`, `dream_org.py land` |
| **A pass never touches your checkout.** It works in a worktree of its own. | `dream.py prepare` |
| **All or nothing.** Every entry is validated before any is written; one invalid entry and nothing is written, with the reason printed. | `apply.py`, `entry.py` |
| **Only merged work teaches a Solution.** A Solution needs a commit on the default branch. | `entry.py` |
| **The organisation tier stays generic.** An organisation entry that names a repository's source path, `file:line` or commit is refused. | `entry.py` |
| **Headless is safe.** When Foreman runs `/dream` at the end of a run, nobody is there to answer: a pass never waits, and a refusal ends it with the reason as its last line. | `skills/dream/SKILL.md` |

---

## What's in this repo

```
Foreman-Knowledge/
├── README.md                      this page (source of truth)
├── docs/                          the same content as a bilingual web guide (GitHub Pages);
│                                  assets/guide.js draws its navigation
├── DREAMING.md                    the Steering File: what Dreaming cares about and ignores (owner only)
├── schema/knowledge-entry.md      the Knowledge Entry format, the source of truth Foreman reads
│
├── entries/<area>/<id>.md         ← ORGANISATION KNOWLEDGE — one entry per file
├── dreaming/<date>.md             reports of /dream org passes (a repository's reports stay in it)
│
└── skills/dream/                  ← THE SKILL — what your user skills link to
    ├── SKILL.md                   the orchestrator's instructions
    ├── prompts/                   the session-analyst and orchestrator prompts
    ├── scripts/                   Python 3, standard library only, no network, no model
    └── tests/                     pytest; fixtures are real transcript lines copied verbatim
```

**Organisation Knowledge today:** 93 entries in 13 areas.

| Area | Entries | Area | Entries |
|---|---|---|---|
| `testing` | 26 | `build` | 5 |
| `architecture` | 18 | `tooling` | 4 |
| `ui` | 13 | `media`, `formatting` | 2 each |
| `code-style` | 8 | `workflow`, `git`, `device` | 1 each |
| `imaging` | 6 | | |
| `docs` | 5 | | |

### The scripts

Run each as `python -I skills/dream/scripts/<script> …`.

| Script | Does |
|---|---|
| `dream.py prepare <repo>` / `land <workdir>` | The two script steps of a repository pass ([4.2](#42-a-repository-pass-step-by-step)). |
| `dream_org.py prepare` / `land <workdir>` | The two script steps of an organisation pass ([4.3](#43-an-organisation-pass-step-by-step)). |
| `digest.py <repo> <out> [--days N] [--limit N]` | One ≤ 30 KB JSON digest per session (worktrees included), plus `index.json` with the Watermark. |
| `metrics.py <digest_dir>` | The first-attempt rate. |
| `confidence.py <knowledge_dir> <digest_dir>` | Used / helped per entry; retire candidates. |
| `apply.py <knowledge_dir> <decisions.json>` | Applies a pass's decisions: the only way a pass writes. |
| `pr_body.py` | The pull request's title and body (English or Vietnamese). |
| `entry.py validate <dir>` | Validates every entry under a folder; exit 1 on any error. Every write goes through `entry.write`. |
| `knowledge.py constraints / recall / add / check` | The port Foreman uses ([4.6](#46-how-knowledge-reaches-a-worker)). |
| `match.py`, `checks.py` | Recall by trigger; the line checks behind `knowledge.py check`. |
| `project.py generate <knowledge_dir>` | Rebuilds a consumer's `PROJECT.md` from its entries. Never edit `PROJECT.md` by hand: the file carries a fingerprint of what was generated, so a hand edit stops the next rebuild, naming the entry that line comes from; `--discard-hand-edits` drops the edit on purpose (Foreman ADR-061). |
| `project.py compare <old> <new>` | Same Constraints, same order? |
| `convert.py <copy_of_knowledge_dir>` | One-off: turns a hand-written `PROJECT.md` into entries. Run it on a copy. |

---

## What Foreman-Knowledge depends on

| Tool | Why | Needed | Source |
|---|---|---|---|
| Python 3 | Runs every script, and `knowledge.py` for Foreman. Standard library only. | required | [python/cpython](https://github.com/python/cpython) |
| Claude Code CLI | Runs the `/dream` skill and dispatches its analysts. | required for a pass; Foreman's use of `knowledge.py` does not need it | [anthropics/claude-code](https://github.com/anthropics/claude-code) |
| Git | Worktrees, branches and commits of every pass; the Watermark and pinned commits. | required | [git/git](https://github.com/git/git) |
| GitHub CLI (`gh`) | Opens and comments on the Dreaming pull requests. | required for a pass | [cli/cli](https://github.com/cli/cli) |
| pytest | Tests the scripts. Used only when developing this repository. | development only | [pytest-dev/pytest](https://github.com/pytest-dev/pytest) |

No package is installed into any repository, and nothing is fetched from the network.

---

## Working on this repository

Run the tests:

```bash
python -m pytest skills/dream/tests -q
```

Digest a repository by hand, to see what a pass would read:

```bash
python -I skills/dream/scripts/digest.py <path to a repository> <out> --days 7 --limit 20
```

Rules for agents working here:

- Never write an entry except through `entry.write`; never edit `DREAMING.md`.
- A test fixture is a real transcript line copied verbatim, never a tidied one.
- No dependency outside the standard library (pytest for tests only).
- When this README changes, update the matching page under `docs/` (both languages) in the same commit.
  A new page is added to `BOOK` in `docs/assets/guide.js`, which draws every page's navigation.

---

## Status

**In use on real projects.**

- **Built:** phases P1–P6 of the Dreaming plan. `/dream` first ran end to end on Foreman-Proving-Ground on 2026-11-16, with no manual step (`db532b7`). 97 tests pass.
- **Running:** Foreman runs `/dream` at the end of every `DONE` / `DONE_PARTIAL` run. Ten organisation passes so far (2026-11-16 → 2026-12-02), which grew Organisation Knowledge to 92 entries.
- **Enforced:** four learned checks run in every Worker's compile step.

**Not built yet:**

- `/dream` starting by itself after a Loop Branch is merged. Today it runs at the end of a Foreman run, or when you type it.

**Owner to do:**

- `DREAMING.md` is still marked *Draft, 2026-11-13*. Edit it and delete the note to make it yours.

This repo stays deliberately small. New structure has to earn its place through real use, not anticipated complexity.
