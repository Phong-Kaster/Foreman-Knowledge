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

**Status:** being built (plan phases P1-P3).
