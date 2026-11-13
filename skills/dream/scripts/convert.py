"""Convert a hand-written PROJECT.md into Knowledge Entries, once (plan phase P1).

Run it on a COPY of `.harness/knowledge/`, never the live one: it rewrites the folder.

  - every Constraint bullet  -> lessons/<id>.md  ("constraint": true, "order" = its position,
                                body = the bullet verbatim)
  - every other "## " section -> repository.md, verbatim with its heading (Repository class,
                                Toolchain, commands … — nothing is dropped)
  - "## Reference index"     -> a frontmatter ("summary", "read_when") on each reference topic
  - then PROJECT.md is regenerated, and the old one is kept as PROJECT.before.md for `compare`.

    python -I convert.py <knowledge_dir_copy>
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import entry  # noqa: E402
import project  # noqa: E402

WORDS = re.compile(r"[a-z0-9]+")
STOP = {"a", "an", "the", "to", "of", "in", "on", "or", "and", "any", "anything", "it", "is", "be",
        "never", "always", "do", "not", "from", "for", "with", "by", "at", "as", "that", "this"}
REFERENCE_LINE = re.compile(r"^- `reference/([^`]+)` — (.*?)(?: — read when (.*))?$")
REFERENCE_ROW = re.compile(r"^\|\s*`reference/([^`]+)`\s*\|\s*(.*?)\s*\|\s*(?:(.*?)\s*)?\|$")


def slug(text, taken):
    """A kebab-case id from a bullet's first meaningful words, unique within `taken`."""
    words = [w for w in WORDS.findall(text.lower().replace("**", "")) if w not in STOP][:6]
    base = "-".join(words) or "constraint"
    candidate, number = base, 2
    while candidate in taken:
        candidate, number = f"{base}-{number}", number + 1
    taken.add(candidate)
    return candidate


def summary_of(text):
    """One line: the bullet up to its first reason (':' / ', because' / ' — '), at most 200 chars."""
    line = " ".join(text.split()).replace("**", "")
    for mark in (", because", ": ", " — ", " - evidence"):
        cut = line.find(mark)
        if 20 < cut:
            line = line[:cut]
    return line if len(line) <= entry.SUMMARY_MAX else line[:entry.SUMMARY_MAX - 1] + "…"


def section(text, heading):
    """The body of one '## heading' section, without the heading."""
    lines, inside = [], False
    for line in text.replace("\r\n", "\n").split("\n"):
        if line.startswith("## "):
            inside = line[3:].strip() == heading
            continue
        if inside:
            lines.append(line)
    return "\n".join(lines).strip()


OWNED = re.compile(r"^## (Constraints\b|Reference index\b|Knowledge index\b)")


def other_sections(text):
    """Every '## ' section the entries do not own — Repository class, Toolchain, commands, anything —
    verbatim with its heading, in order. Nothing a hand-written PROJECT.md held is dropped."""
    kept, inside = [], False
    for line in text.replace("\r\n", "\n").split("\n"):
        if line.startswith("## "):
            inside = not OWNED.match(line)
        if inside:
            kept.append(line)
    return "\n".join(kept).strip()


def convert(knowledge_dir):
    """Rewrite the folder into entries; return (lessons written, reference topics annotated)."""
    source = os.path.join(knowledge_dir, "PROJECT.md")
    original = entry.read_text(source)
    with open(os.path.join(knowledge_dir, "PROJECT.before.md"), "w", encoding="utf-8",
              newline="\n") as handle:
        handle.write(original)

    taken = set()
    bullets = project.constraints_in(original)
    for order, bullet in enumerate(bullets, start=1):
        identifier = slug(bullet, taken)
        meta = {"id": identifier, "kind": "lesson", "tier": "repository", "status": "accepted",
                "summary": summary_of(bullet), "constraint": True, "order": order,
                "author": "engine",
                "sources": [{"note": "converted from the hand-written PROJECT.md (plan P1)"}]}
        entry.write(os.path.join(knowledge_dir, "lessons", identifier + ".md"), meta, bullet)

    repository = other_sections(original)
    if repository:
        with open(os.path.join(knowledge_dir, "repository.md"), "w", encoding="utf-8",
                  newline="\n") as handle:
            handle.write(repository + "\n")

    annotated = 0
    for line in section(original, "Reference index").split("\n"):
        # Two shapes in the field: Kanso's list ("- `reference/x.md` — covers — read when …") and
        # Foreman-Proving-Ground's table ("| `reference/x.md` | covers | read when |").
        match = REFERENCE_LINE.match(line.strip()) or REFERENCE_ROW.match(line.strip())
        topic = match and os.path.join(knowledge_dir, "reference", match.group(1))
        if not topic or not os.path.isfile(topic):
            continue
        text = entry.read_text(topic)
        try:
            _, body = entry.parse(text)  # already has a frontmatter: replace it
        except entry.EntryError:
            body = text
        meta = {"summary": match.group(2).strip()}
        if match.group(3):
            meta["read_when"] = match.group(3).strip()
        with open(topic, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(f"---\n{json.dumps(meta, indent=2, ensure_ascii=False)}\n---\n{body.lstrip()}")
        annotated += 1

    project.generate(knowledge_dir)
    return len(bullets), annotated


def main(argv):
    if len(argv) != 2:
        print(__doc__)
        return 2
    lessons, topics = convert(argv[1])
    print(f"{lessons} constraints -> lessons/, {topics} reference topics annotated, PROJECT.md regenerated")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv))
