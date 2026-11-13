# The Knowledge Entry

One entry is one markdown file: a frontmatter block, then a short body. The same shape is used in
both tiers — `entries/<area>/<id>.md` here (Organisation Knowledge) and
`.harness/knowledge/{lessons,episodes,solutions}/<id>.md` in a consumer repository (Repository
Knowledge). Foreman reads entries in this shape; this file is the source of truth for it (ADR-050).

The frontmatter is a **JSON object** between two `---` lines. JSON is valid YAML, so any YAML reader
accepts it, and the scripts parse it with Python's standard library alone — no dependency to install.
Entries are written through `skills/dream/scripts/entry.py`, which validates before it writes.

```text
---
{
  "id": "tool-enum-when-exhaustive",
  "kind": "lesson",
  "tier": "repository",
  "status": "accepted",
  "summary": "Adding an editing-tool enum value breaks every `when` over it",
  "when": {
    "errors": ["'when' expression must be exhaustive"],
    "paths": ["app/src/main/java/**/ui/tool/**"],
    "tasks": ["add an editing tool"]
  },
  "author": "dreaming",
  "sources": [{"session": "b27e90c4-466f-…", "agent": "a349459f1a9c64567", "uuid": "7c1e…"}],
  "evidence": {"errors": 22, "agents": 13, "sessions": 3, "repos": 1, "first": "2026-10-26", "last": "2026-11-06"},
  "confidence": {"used": 9, "helped": 8, "last_confirmed": "2026-11-06"},
  "cites": ["app/src/main/java/com/phongkaster/kanso/navigation/Tool.kt:12"]
}
---
**Never** add a value to the editing-tool enum without adding its branch to every `when` over it,
because the build stops at the first non-exhaustive `when`; instead grep the enum's name first.
```

## Fields

| Field | Required | Values | Meaning |
|---|---|---|---|
| `id` | yes | kebab-case, unique in its store, never reused | the file name without `.md` |
| `kind` | yes | `episode` · `lesson` · `solution` | what happened once · what many episodes add up to · how recurring work is done well |
| `tier` | yes | `repository` · `organisation` | where it lives |
| `status` | yes | `proposed` · `accepted` · `retired` | only `accepted` entries reach an agent |
| `summary` | yes | one line, ≤ 200 characters | the only part every agent sees before deciding to open the entry |
| `when` | yes, unless `constraint` | object of `errors` · `paths` · `tasks`, each a list of strings; at least one non-empty | the triggers that recall it: an error text, a file glob, a kind of task |
| `author` | yes | `dreaming` · `engine` · `human` | who wrote this version |
| `constraint` | lessons only | `true` | injected verbatim into every Worker Brief (Foreman ADR-016); needs no `when` |
| `order` | constraints only | integer | position in the generated Constraints block |
| `sources` | no | list of objects (`session`, `agent`, `uuid`, or `note`) | the transcripts or documents behind it |
| `commits` | solutions: yes | list of SHAs | the merged commits a Solution was learned from (ADR-050: only merged work teaches) |
| `evidence` | no | object of counts and dates | how often and where it was met — strength, never a gate |
| `confidence` | no | `used`, `helped`, `last_confirmed` | computed by Dreaming from the transcripts |
| `cites` | no | list of `path:line` | checked at HEAD every pass; a citation that is gone retires the entry |
| `retired_because` | when `retired` | string | why it was retired, with its evidence |

## Body

- A **lesson** is the instruction it implies: "**Never** X, because Y; instead Z."
- An **episode** is a short story: the task, what was tried, what failed, what fixed it.
- A **solution** is numbered steps naming the files they touch.

The body stays short (4 KB at most; aim for under 2 KB). A longer one is split into two entries.

## Retiring

Dreaming retires an entry (`status: retired`, `retired_because` set) when a citation it makes is gone
or contradicts it, when its source commit is reverted, when a new Constraint or Open Issue points at
the same code, or when it has been used at least 5 times and helped less than 30% of them. Never for
being unused. In a repository it retires directly; here it proposes the retirement in a pull request.
