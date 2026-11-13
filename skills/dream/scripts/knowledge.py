"""The port: the only three commands Foreman uses to reach Knowledge (Foreman ADR-051).

Foreman never reads or writes the entry format itself. It calls these commands, and everything
behind them — the schema, the folders, PROJECT.md's layout, how triggers match — can change without
Foreman changing, as long as the three commands keep their meaning.

    python -I knowledge.py constraints <knowledge_dir>
        Every Constraint, verbatim, in order, one "- " bullet each: what every Worker Brief carries
        (Foreman ADR-016). A repository not yet converted to entries is read from its hand-written
        PROJECT.md, so Foreman works the same on both.

    python -I knowledge.py recall <knowledge_dir> [--org <dir>] [--paths FILE ...] [--error-file F]
        The summary line of every entry that applies to a task: its files match an entry's
        `when.paths`, or its error contains an entry's `when.errors` text. Repository and organisation.

    python -I knowledge.py add <knowledge_dir> <draft.md>
        Files a new or changed entry written by the engine as a draft: validated first (nothing is
        written if it is invalid, and the reason is printed), put in the folder its kind names, a
        new Constraint placed last, PROJECT.md regenerated. Exit 1 when refused.

Exit 0 on success, 1 when a draft is refused, 2 on a usage error.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import entry  # noqa: E402
import match  # noqa: E402
import project  # noqa: E402

FOLDER_OF = {"lesson": "lessons", "episode": "episodes", "solution": "solutions"}


def _converted(knowledge_dir):
    return any(os.path.isdir(os.path.join(knowledge_dir, folder)) for folder in FOLDER_OF.values())


def constraints(knowledge_dir):
    """Every Constraint's text, in order."""
    if not _converted(knowledge_dir):
        path = os.path.join(knowledge_dir, "PROJECT.md")
        if not os.path.isfile(path):
            return []
        with open(path, encoding="utf-8") as handle:
            return project.constraints_in(handle.read())
    lessons = os.path.join(knowledge_dir, "lessons")
    found = entry.load_all(lessons) if os.path.isdir(lessons) else []
    chosen = [(meta["order"], meta["id"], body) for _, meta, body in found
              if meta.get("constraint") and meta["status"] == "accepted"]
    return [body.strip() for _, _, body in sorted(chosen)]


def add(knowledge_dir, draft_path):
    """File a draft entry; return (path, action). Raise EntryError, writing nothing, if invalid."""
    with open(draft_path, encoding="utf-8") as handle:
        meta, body = entry.parse(handle.read())
    folder = FOLDER_OF.get(meta.get("kind"))
    if not folder:
        raise entry.EntryError(f"{draft_path}: 'kind' must be one of {', '.join(FOLDER_OF)}")
    if meta.get("tier") != "repository":
        raise entry.EntryError(f"{draft_path}: a run writes only repository Knowledge; an organisation "
                               "lesson is proposed by /dream org, never added here")
    if os.path.isfile(os.path.join(knowledge_dir, "PROJECT.md")) and not _converted(knowledge_dir):
        raise entry.EntryError("this repository's PROJECT.md is still hand-written; adding an entry would "
                               "regenerate it from that one entry and drop everything else. Record the "
                               "Constraint in PROJECT.md as before; the first /dream converts it")
    path = os.path.join(knowledge_dir, folder, f"{meta.get('id', '')}.md")
    exists = os.path.isfile(path)
    if meta.get("constraint") and "order" not in meta:
        if exists:
            meta["order"] = entry.load(path)[0].get("order")
        else:
            orders = [m.get("order", 0) for _, m, _ in entry.load_all(os.path.join(knowledge_dir, "lessons"))
                      if m.get("constraint")] if os.path.isdir(os.path.join(knowledge_dir, "lessons")) else []
            meta["order"] = max(orders, default=0) + 1
    entry.write(path, meta, body)  # validates; raises before writing anything
    project.generate(knowledge_dir)
    return path, "updated" if exists else "added"


def main(argv):
    parser = argparse.ArgumentParser(prog="knowledge.py", description="Foreman's port to Knowledge.")
    commands = parser.add_subparsers(dest="command", required=True)
    one = commands.add_parser("constraints")
    one.add_argument("knowledge_dir")
    two = commands.add_parser("recall")
    two.add_argument("knowledge_dir")
    two.add_argument("--org")
    two.add_argument("--paths", nargs="*", default=[])
    two.add_argument("--error-file")
    three = commands.add_parser("add")
    three.add_argument("knowledge_dir")
    three.add_argument("draft")
    try:
        args = parser.parse_args(argv[1:])
    except SystemExit as stop:
        return 2 if stop.code else 0

    if args.command == "constraints":
        for text in constraints(args.knowledge_dir):
            print(f"- {text}")
        return 0
    if args.command == "recall":
        error = ""
        if args.error_file:
            with open(args.error_file, encoding="utf-8", errors="ignore") as handle:
                error = handle.read()
        found = match.recall(args.knowledge_dir, args.org, args.paths, error)
        for rel, meta, reasons in found:
            print(f"- `{rel}` — {meta['kind']} — {meta['summary']} (matched: {'; '.join(reasons)})")
        if not found:
            print("(no entry matches this task's files or error)")
        return 0
    try:
        path, action = add(args.knowledge_dir, args.draft)
    except entry.EntryError as error:
        print(f"REFUSED {error}")
        return 1
    print(f"{action} {path.replace(os.sep, '/')}; PROJECT.md regenerated")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv))
