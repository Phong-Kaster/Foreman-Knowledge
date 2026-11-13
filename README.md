# Foreman-Knowledge

Organisation Knowledge for [Foreman](https://github.com/Phong-Kaster/Foreman) runs, and **Dreaming**, the
process that curates it.

- **Organisation Knowledge** — every instruction to an agent that is not tied to one repository's code:
  the owner's own rules (code style, screen layout, UI) and lessons learned about a technology stack.
  Read by Foreman runs only, pinned to one commit per run.
- **Dreaming** — reads the transcripts of the sessions in the repositories that use Foreman, distils
  them into Episodes, Lessons and Solutions, and keeps that Knowledge true: merges, retires, proposes.
  `/dream` curates one repository's `.harness/knowledge/`; `/dream org` proposes changes here as a pull
  request. No agent writes this repository directly; the owner merges or closes.

The design and every decision behind it: Foreman's
[ADR-050](https://github.com/Phong-Kaster/Foreman/blob/main/docs/adr/ADR-050-dreaming-lives-in-foreman-knowledge-and-curates-knowledge-out-of-band.md)
and [the dreaming plan](https://github.com/Phong-Kaster/Foreman/blob/main/docs/proposals/2026-11-11-dreaming-plan.md).

**Status:** P1-P3 built (format, seed, digester, baseline). The Dreaming Pass itself — `/dream`,
`/dream org` — is next (P4-P6).

## Layout

```text
schema/knowledge-entry.md     the Knowledge Entry format — the source of truth Foreman reads
entries/<area>/<id>.md        Organisation Knowledge, one entry per file
DREAMING.md                   the Steering File: what Dreaming cares about, what it ignores (owner-only)
dreaming/                     reports of /dream org only — a repository's pass report stays in that repository
skills/dream/scripts/         Python 3, standard library only, no network, no model
skills/dream/tests/           pytest; fixtures are real transcript lines copied verbatim
```

## Scripts

| Script | Does |
|---|---|
| `entry.py validate <dir>` | Validates every entry under a folder; exit 1 on any error. All writes go through `entry.write`. |
| `digest.py <repo> <out> [--days N] [--limit N]` | One ≤ 30 KB JSON digest per session of a repository (worktrees included), plus `index.json` with the watermark. |
| `metrics.py <digest_dir>` | The first-attempt rate. |
| `project.py generate <knowledge_dir>` | Rebuilds a consumer's `PROJECT.md` from its entries. Never edit `PROJECT.md` by hand. |
| `project.py compare <old> <new>` | Same Constraints, same order? |
| `convert.py <copy_of_knowledge_dir>` | One-off: a hand-written `PROJECT.md` into entries. Run it on a copy. |

```bash
python -I skills/dream/scripts/digest.py D:/Valve/Personal/Kanso <out> --days 7 --limit 20
python -m pytest skills/dream/tests -q
```

## Rules for agents working here

- Never write an entry except through `entry.write`; never edit `DREAMING.md`.
- A test fixture is a real transcript line copied verbatim, never a tidied one.
- No dependency outside the standard library (pytest for tests only).
