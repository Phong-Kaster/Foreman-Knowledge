"""Generate a consumer repository's PROJECT.md from its Knowledge Entries (ADR-050).

PROJECT.md is never edited by hand: it is rebuilt from `.harness/knowledge/` —
  - the Constraints block: every accepted lesson with "constraint": true, verbatim, by "order";
  - every other section (Repository class, Toolchain, commands …): `repository.md`, verbatim;
  - Reference index: one line per `reference/*.md`, from its frontmatter ("summary", "read_when": the words after "read when");
  - Topics: one line per accepted topic (id, summary, how many cases, related topics), for a plan's `Topics:`
    lines (ADR-062);
  - Knowledge index: one line per accepted, non-constraint entry outside a topic (id, summary, triggers).

    python -I project.py generate <knowledge_dir> [--discard-hand-edits]
                                                           # rewrite <knowledge_dir>/PROJECT.md
    python -I project.py compare <old PROJECT.md> <new PROJECT.md>
                                                           # same Constraints, same order? exit 1 if not
"""
import hashlib
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import entry  # noqa: E402

HEADER = (
    "# PROJECT KNOWLEDGE\n\n"
    "<!-- Generated from .harness/knowledge/ by Foreman-Knowledge's project.py. Do not edit:\n"
    "     change the entry, repository.md or a reference topic's frontmatter, then regenerate. -->\n"
)
CONSTRAINT_HEADING = re.compile(r"^## Constraints\b")
# The last line of a generated PROJECT.md: the sha256 of everything above it, line endings as "\n". A file whose
# text no longer matches it was edited by hand after it was generated.
FINGERPRINT = re.compile(r"\n<!-- fingerprint sha256:([0-9a-f]{64}) -->\n?\Z")


class HandEdited(entry.EntryError):
    """PROJECT.md was edited by hand since it was generated; regenerating it would undo the edit."""


def _sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def constraints_in(text):
    """Every Constraint bullet of a PROJECT.md, in order, across all '## Constraints…' sections.

    A bullet starts with '- ' at the left margin; an indented line continues it; a blank line or a
    heading ends it. Returned text has no leading '- ' and no trailing whitespace.
    """
    bullets, inside, current = [], False, None
    for line in text.replace("\r\n", "\n").split("\n"):
        if line.startswith("## "):
            inside = bool(CONSTRAINT_HEADING.match(line))
            current = None
            continue
        if not inside:
            continue
        if line.startswith("- "):
            current = [line[2:].rstrip()]
            bullets.append(current)
        elif current is not None and line.startswith((" ", "\t")) and line.strip():
            current.append(line.rstrip())
        else:
            current = None
    return ["\n".join(parts) for parts in bullets]


def _entries(knowledge_dir):
    return entry.store_entries(knowledge_dir)


def _triggers(when):
    parts = [f"{key}: " + " | ".join(when[key]) for key in entry.TRIGGERS if when.get(key)]
    return "; ".join(parts)


def _reference_lines(knowledge_dir):
    folder = os.path.join(knowledge_dir, "reference")
    if not os.path.isdir(folder):
        return []
    lines = []
    for name in sorted(os.listdir(folder)):
        if not name.endswith(".md"):
            continue
        try:
            meta, _ = entry.parse(entry.read_text(os.path.join(folder, name)))
        except entry.EntryError:
            meta = {}
        summary = meta.get("summary", "(no summary: add one to this topic's frontmatter)")
        line = f"- `reference/{name}` — {summary}"
        if meta.get("read_when"):
            line += f" — read when {meta['read_when']}"
        lines.append(line)
    return lines


def _constraint_entries(entries):
    """The accepted Constraint entries, in the order PROJECT.md lists them."""
    return sorted((item for item in entries if item[1].get("constraint")),
                  key=lambda item: (item[1]["order"], item[1]["id"]))


def _related_suffix(meta, accepted):
    """' · related: a, b' for a topic's links to accepted topics, as recall prints them; '' when none."""
    related = [name for name in meta.get("related") or [] if name in accepted]
    return f" · related: {', '.join(related)}" if related else ""


def render(knowledge_dir):
    """The full text of PROJECT.md for this knowledge directory, without its fingerprint line."""
    entries = [item for item in _entries(knowledge_dir) if item[1]["status"] == "accepted"]
    constraints = _constraint_entries(entries)
    topics = [item for item in entries if item[1]["kind"] == "topic"]
    cases = {}
    for _, meta, _ in entries:
        if meta.get("topic"):
            cases[meta["topic"]] = cases.get(meta["topic"], 0) + 1
    # A case reaches a Brief through its topic; the index lists the topic, the plan names it (ADR-062).
    others = [item for item in entries if not item[1].get("constraint") and item[1]["kind"] != "topic"
              and not item[1].get("topic")]

    out = [HEADER, "## Constraints\n"]
    out += [f"- {body.strip()}" for _, _, body in constraints] or ["(none)"]
    repository = os.path.join(knowledge_dir, "repository.md")
    if os.path.isfile(repository):
        out += ["", entry.read_text(repository).strip()]  # its own '## ' headings, verbatim
    references = _reference_lines(knowledge_dir)
    if references:
        out += ["", "## Reference index\n",
                "One line per topic under `.harness/knowledge/reference/`; "
                "open a topic only when your task touches it.\n"]
        out += references
    if topics:
        out += ["", "## Topics\n",
                "One line per topic under `.harness/knowledge/topics/`. Name in a task's `Topics:` line every "
                "topic whose rule that task must follow; its Worker's Brief then carries the rule.\n"]
        out += [f"- `{meta['id']}` — {meta['summary']} — {cases.get(meta['id'], 0)} case(s)"
                + _related_suffix(meta, {m['id'] for _, m, _ in topics})
                for _, meta, _ in sorted(topics, key=lambda item: item[1]["id"])]
    out += ["", "## Knowledge index\n",
            "One line per Episode, Lesson and Solution; open one when its trigger matches your task.\n"]
    out += [f"- `{rel}` — {meta['kind']} — {meta['summary']} — when {_triggers(meta['when'])}"
            for rel, meta, _ in sorted(others, key=lambda item: item[0])] or ["(none)"]
    # A source checked out with core.autocrlf=true carries CRLF; git stores PROJECT.md as LF, so the fingerprint
    # must be taken over LF too (Photo-Edit-Toolbox's store, 2026-12-04: 14 carriage returns from repository.md).
    return ("\n".join(out) + "\n").replace("\r\n", "\n")


def hand_edits(knowledge_dir):
    """What a person changed in PROJECT.md since it was generated, one line per change; empty when nothing was.

    A file with no fingerprint line (hand-written before its conversion, or generated before fingerprints
    existed) counts as unedited: there is no generated text to compare it with. Each Constraint that now differs
    from what its entry generates names that entry's file, which is where the change belongs.
    """
    path = os.path.join(knowledge_dir, "PROJECT.md")
    if not os.path.isfile(path):
        return []
    text = entry.read_text(path).replace("\r\n", "\n")
    mark = FINGERPRINT.search(text)
    if mark is None:
        return []
    body = text[:mark.start() + 1]
    if _sha(body) == mark.group(1):
        return []
    generated_now = render(knowledge_dir)
    if body == generated_now:
        return []  # regenerating changes nothing, so there is no edit to undo (a fingerprint taken over CRLF text)
    entries = [item for item in _entries(knowledge_dir) if item[1]["status"] == "accepted"]
    sources = _constraint_entries(entries)
    written, generated = constraints_in(body), constraints_in(generated_now)
    changes = []
    for index, kept in enumerate(written):
        if index < len(generated) and kept == generated[index]:
            continue
        source = f"`{sources[index][0]}`" if index < len(sources) else "no entry (a new line)"
        changes.append(f"constraint {index + 1} reads {kept[:100]!r} in PROJECT.md; its source is {source}")
    for index in range(len(written), len(generated)):
        changes.append(f"constraint {index + 1} ({sources[index][0]}) was removed from PROJECT.md")
    return changes or ["a section outside the Constraints was changed (repository.md or a reference topic is its source)"]


def assert_kept(knowledge_dir):
    """Raise HandEdited when PROJECT.md holds a hand edit that regenerating it would undo; write nothing."""
    changes = hand_edits(knowledge_dir)
    if changes:
        raise HandEdited(
            "PROJECT.md was edited by hand after it was generated, and regenerating it would undo the edit. "
            "Write each change into its source, then regenerate (or regenerate with --discard-hand-edits to drop it):\n  "
            + "\n  ".join(changes))


def generate(knowledge_dir, discard_hand_edits=False):
    """Rewrite PROJECT.md in place, ending in its fingerprint line; return its path. Raise HandEdited, writing
    nothing, when a person edited the file since it was generated, unless told to discard the edit."""
    if not discard_hand_edits:
        assert_kept(knowledge_dir)
    path = os.path.join(knowledge_dir, "PROJECT.md")
    text = render(knowledge_dir)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text + f"<!-- fingerprint sha256:{_sha(text)} -->\n")
    return path


def compare(old_text, new_text):
    """Describe how the two files' Constraints differ; an empty list means the same, in order."""
    old, new = constraints_in(old_text), constraints_in(new_text)
    problems = []
    if len(old) != len(new):
        problems.append(f"{len(old)} constraints before, {len(new)} after")
    for index, (before, after) in enumerate(zip(old, new), start=1):
        if before != after:
            problems.append(f"constraint {index} differs: {before[:80]!r} -> {after[:80]!r}")
    return problems


def main(argv):
    if len(argv) in (3, 4) and argv[1] == "generate" and argv[3:] in ([], ["--discard-hand-edits"]):
        try:
            print(generate(argv[2], discard_hand_edits=len(argv) == 4))
        except HandEdited as error:
            print(f"REFUSED {error}")
            return 1
        return 0
    if len(argv) == 4 and argv[1] == "compare":
        texts = [entry.read_text(path) for path in argv[2:]]
        problems = compare(*texts)
        for problem in problems:
            print(problem)
        print(f"{len(constraints_in(texts[1]))} constraints, "
              + ("same text, same order" if not problems else f"{len(problems)} differences"))
        return 1 if problems else 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv))
