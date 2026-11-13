"""Generate a consumer repository's PROJECT.md from its Knowledge Entries (ADR-050).

PROJECT.md is never edited by hand: it is rebuilt from `.harness/knowledge/` —
  - the Constraints block: every accepted lesson with "constraint": true, verbatim, by "order";
  - every other section (Repository class, Toolchain, commands …): `repository.md`, verbatim;
  - Reference index: one line per `reference/*.md`, from its frontmatter ("summary", "read_when": the words after "read when");
  - Knowledge index: one line per accepted, non-constraint entry (id, summary, triggers).

    python -I project.py generate <knowledge_dir>          # rewrite <knowledge_dir>/PROJECT.md
    python -I project.py compare <old PROJECT.md> <new PROJECT.md>
                                                           # same Constraints, same order? exit 1 if not
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import entry  # noqa: E402

KIND_DIRS = (("lesson", "lessons"), ("episode", "episodes"), ("solution", "solutions"))
HEADER = (
    "# PROJECT KNOWLEDGE\n\n"
    "<!-- Generated from .harness/knowledge/ by Foreman-Knowledge's project.py. Do not edit:\n"
    "     change the entry, repository.md or a reference topic's frontmatter, then regenerate. -->\n"
)
CONSTRAINT_HEADING = re.compile(r"^## Constraints\b")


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
    found = []
    for kind, folder in KIND_DIRS:
        path = os.path.join(knowledge_dir, folder)
        if os.path.isdir(path):
            for file_path, meta, body in entry.load_all(path):
                if meta["kind"] != kind:
                    raise entry.EntryError(f"{file_path}: a {meta['kind']} in {folder}/")
                found.append((f"{folder}/{os.path.basename(file_path)}", meta, body))
    return found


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
        with open(os.path.join(folder, name), encoding="utf-8") as handle:
            try:
                meta, _ = entry.parse(handle.read())
            except entry.EntryError:
                meta = {}
        summary = meta.get("summary", "(no summary: add one to this topic's frontmatter)")
        line = f"- `reference/{name}` — {summary}"
        if meta.get("read_when"):
            line += f" — read when {meta['read_when']}"
        lines.append(line)
    return lines


def render(knowledge_dir):
    """The full text of PROJECT.md for this knowledge directory."""
    entries = [item for item in _entries(knowledge_dir) if item[1]["status"] == "accepted"]
    constraints = sorted((item for item in entries if item[1].get("constraint")),
                         key=lambda item: (item[1]["order"], item[1]["id"]))
    others = [item for item in entries if not item[1].get("constraint")]

    out = [HEADER, "## Constraints\n"]
    out += [f"- {body.strip()}" for _, _, body in constraints] or ["(none)"]
    repository = os.path.join(knowledge_dir, "repository.md")
    if os.path.isfile(repository):
        with open(repository, encoding="utf-8") as handle:
            out += ["", handle.read().strip()]  # its own '## ' headings, verbatim
    references = _reference_lines(knowledge_dir)
    if references:
        out += ["", "## Reference index\n",
                "One line per topic under `.harness/knowledge/reference/`; "
                "open a topic only when your task touches it.\n"]
        out += references
    out += ["", "## Knowledge index\n",
            "One line per Episode, Lesson and Solution; open one when its trigger matches your task.\n"]
    out += [f"- `{rel}` — {meta['kind']} — {meta['summary']} — when {_triggers(meta['when'])}"
            for rel, meta, _ in sorted(others, key=lambda item: item[0])] or ["(none)"]
    return "\n".join(out) + "\n"


def generate(knowledge_dir):
    """Rewrite PROJECT.md in place; return its path."""
    path = os.path.join(knowledge_dir, "PROJECT.md")
    text = render(knowledge_dir)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)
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
    if len(argv) == 3 and argv[1] == "generate":
        print(generate(argv[2]))
        return 0
    if len(argv) == 4 and argv[1] == "compare":
        texts = []
        for path in argv[2:]:
            with open(path, encoding="utf-8") as handle:
                texts.append(handle.read())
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
