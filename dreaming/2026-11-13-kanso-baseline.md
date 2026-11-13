# Kanso baseline, before any Dreaming Pass (2026-11-13)

Plan phase P3. Computed by `skills/dream/scripts/digest.py` and `metrics.py` over every Kanso
transcript on the owner's machine; no model was called.

| | Value |
|---|---|
| Transcript folders | 14 — `D--Valve-Personal-Kanso` and 13 deleted worktrees (`-ab-*`, `-bench-*`, `-new`); none refused |
| Sessions | 175 — 135 engine, 40 interactive |
| Human turns kept | 229 |
| Largest digest | 29,898 bytes (cap 30,000); 1 of 175 had to be shrunk |
| Time | 11 s for all 175 sessions |
| Merged work found | 140 commits on `main` linked to 101 sessions |
| **First-attempt rate** | **72.5% — 66 of 91 tasks** |
| Last 7 days alone | 70.0% — 7 of 10 tasks (20 of 21 sessions, the first pass's window) |

The first-attempt rate is approximate: it reads the Worker task names (`T-003 review fixes` is a retry;
`T-003 Redo pill button` is not — Kanso has a Redo feature). It is computed the same way after each
pass, which is what the comparison needs.

## The most frequent error clusters

| Errors | Cluster |
|---:|---|
| 112 | `PreToolUse:Bash hook: Refused by Foreman's subagent shell guard …` |
| 42 | `Ripgrep search timed out after N seconds …` |
| 29 | `Refused by Foreman's read guard: constraints-verbatim.md is N lines …` |
| 24 | `/usr/bin/bash: -c: line N: unexpected EOF while looking for matching ''` |
| 21 | `Refused by Foreman's read guard: PROJECT.md is N lines (N KB), too long …` |
| 13 | `File does not exist. Note: your current working directory is …` |
| 10 | `Refused by Foreman's read guard: ISSUES.md is N lines …` |

Every cluster of the 2026-11-11 pilot is present, including the Kotlin
`'when' expression must be exhaustive` errors after HSL, CURVES and LIGHTNESS were added (4 sessions).
Five of the seven are about Foreman's own mechanics, which `DREAMING.md` tells Dreaming to ignore and
send to Foreman's Suggestion Box instead.
