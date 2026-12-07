"""The port: the only commands Foreman uses to reach Knowledge (Foreman ADR-051).

Foreman never reads or writes the entry format itself. It calls these commands, and everything
behind them — the schema, the folders, PROJECT.md's layout, how triggers match — can change without
Foreman changing, as long as the three commands keep their meaning.

    python -I knowledge.py constraints <knowledge_dir>
        Every Constraint, verbatim, in order, one "- " bullet each: what every Worker Brief carries
        (Foreman ADR-016). A repository not yet converted to entries is read from its hand-written
        PROJECT.md, so Foreman works the same on both.

    python -I knowledge.py recall <knowledge_dir> [--org <dir>] [--scopes a,b] [--paths FILE ...]
                                  [--error-file F] [--topics a,b]
        In a store kept by topic (Foreman ADR-062), each topic that applies prints its path and rule verbatim,
        then the paths of the cases that matched; `--topics` (the task's `Topics:` line) makes a
        topic apply whole. At most 4 topics, each one slot of the 8.
        The summary line of each entry that applies to a task: its files match an entry's
        `when.paths`, or its error contains an entry's `when.errors` text. Repository and organisation,
        best first (an error match, this repository, the narrowest matching glob, no check behind it,
        what helped most), at most 8. An organisation
        entry with a `scope` comes back only when this repository declared one of its scopes: the
        SCOPES file beside `--org` (`.harness/org/SCOPES`), or `--scopes`; none declared, only unscoped
        entries (Foreman ADR-058).

    python -I knowledge.py add <knowledge_dir> <draft.md>
        Files a new or changed entry written by the engine as a draft: validated first (nothing is
        written if it is invalid, and the reason is printed), put in the folder its kind names, a
        new Constraint placed last, PROJECT.md regenerated. Exit 1 when refused.

    python -I knowledge.py check <knowledge_dir> [--org <dir>] [--scopes a,b] [--repo <root>]
        Runs the check of every accepted entry in this repository's scopes that names one ("check":
        "trailing_lambda") and whose `when.paths` match a file changed since HEAD, on the lines added since HEAD only (a new file
        counts whole). Prints `path:line: [entry-id] message`; exit 1 when anything is broken. The
        Worker's compile wrapper runs it, so a learned rule fails before the Reviewer sees the code.

Exit 0 on success, 1 when a draft is refused or a check fails, 2 on a usage error.
"""
import argparse
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import checks  # noqa: E402
import entry  # noqa: E402
import match  # noqa: E402
import project  # noqa: E402

FOLDER_OF = {"lesson": "lessons", "episode": "episodes", "solution": "solutions"}


def _converted(knowledge_dir):
    return any(os.path.isdir(os.path.join(knowledge_dir, folder))
               for folder in (*FOLDER_OF.values(), entry.TOPICS))


def constraints(knowledge_dir):
    """Every Constraint's text, in order."""
    if not _converted(knowledge_dir):
        path = os.path.join(knowledge_dir, "PROJECT.md")
        if not os.path.isfile(path):
            return []
        return project.constraints_in(entry.read_text(path))
    lessons = os.path.join(knowledge_dir, "lessons")
    found = entry.load_all(lessons) if os.path.isdir(lessons) else []
    chosen = [(meta["order"], meta["id"], body) for _, meta, body in found
              if meta.get("constraint") and meta["status"] == "accepted"]
    return [body.strip() for _, _, body in sorted(chosen)]


def add(knowledge_dir, draft_path):
    """File a draft entry; return (path, action). Raise EntryError, writing nothing, if invalid."""
    meta, body = entry.parse(entry.read_text(draft_path))
    if meta.get("kind") not in entry.KINDS:
        raise entry.EntryError(f"{draft_path}: 'kind' must be one of {', '.join(entry.KINDS)}")
    folder = entry.folder_of(meta)  # a case goes in topics/<topic>/, a topic in topics/ (ADR-062)
    if meta.get("topic") and not os.path.isfile(os.path.join(knowledge_dir, entry.TOPICS, meta["topic"] + ".md")):
        raise entry.EntryError(f"{draft_path}: its topic {meta['topic']!r} has no {entry.TOPICS}/{meta['topic']}.md; "
                               "file the topic first")
    if meta.get("tier") != "repository":
        raise entry.EntryError(f"{draft_path}: a run writes only repository Knowledge; an organisation "
                               "lesson is proposed by /dream org, never added here")
    if os.path.isfile(os.path.join(knowledge_dir, "PROJECT.md")) and not _converted(knowledge_dir):
        raise entry.EntryError("this repository's PROJECT.md is still hand-written; adding an entry would "
                               "regenerate it from that one entry and drop everything else. Record the "
                               "Constraint in PROJECT.md as before; the first /dream converts it")
    path = os.path.join(knowledge_dir, *folder.split("/"), f"{meta.get('id', '')}.md")
    exists = os.path.isfile(path)
    if meta.get("constraint") and "order" not in meta:
        if exists:
            meta["order"] = entry.load(path)[0].get("order")
        else:
            orders = [m.get("order", 0) for _, m, _ in entry.load_all(os.path.join(knowledge_dir, "lessons"))
                      if m.get("constraint")] if os.path.isdir(os.path.join(knowledge_dir, "lessons")) else []
            meta["order"] = max(orders, default=0) + 1
    if meta.get("related"):
        others = [m for _, m, _ in entry.store_entries(knowledge_dir) if m.get("id") != meta.get("id")]
        broken = [problem for problem in entry.related_problems(others + [meta])
                  if problem.startswith(f"{meta.get('id')}:")]  # this draft's links only
        if broken:
            raise entry.EntryError(f"{draft_path}: " + "; ".join(broken))
    project.assert_kept(knowledge_dir)  # a person's edit to PROJECT.md is never undone by a filed draft
    entry.write(path, meta, body)  # validates; raises before writing anything
    project.generate(knowledge_dir, discard_hand_edits=True)  # checked above, before the write
    return path, "updated" if exists else "added"


def _git(repo, *args):
    out = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True, encoding="utf-8",
                         errors="replace", timeout=60)
    return out.stdout if out.returncode == 0 else ""


def added_lines(repo):
    """{path: set of line numbers added since HEAD}, a new file counting whole. Only these are checked:
    old code a Worker merely touched is not its task (Kanso's main holds 585 trailing lambdas)."""
    added = {}
    current = None
    for line in _git(repo, "diff", "-U0", "--no-color", "HEAD").split("\n"):
        if line.startswith("+++ "):
            current = None if line.endswith("/dev/null") else line[6:] if line.startswith("+++ b/") else None
            if current:
                added.setdefault(current, set())
        elif line.startswith("@@") and current:
            hunk = re.search(r"\+(\d+)(?:,(\d+))?", line)
            start, count = int(hunk.group(1)), int(hunk.group(2) or 1)
            added[current].update(range(start, start + count))
    for path in _git(repo, "ls-files", "--others", "--exclude-standard").split("\n"):
        if path.strip():
            added[path.strip()] = None  # a new file: every line
    return added


def check(knowledge_dir, org_dir=None, repo=".", scopes=None):
    """[(path, line, entry id, message)] for every rule-with-a-check broken in a line added since HEAD.
    `scopes` None reads the repository's SCOPES file, as recall does."""
    changed = added_lines(repo)
    if not changed:
        return []
    violations = []
    paths = list(changed)
    for _, meta, reasons in match.recall(knowledge_dir, org_dir, paths, "", include_constraints=True, limit=None,
                                         scopes=scopes):
        rule = checks.CHECKS.get(meta.get("check") or "")
        if not rule:
            continue
        for path in paths:
            if not any(match.glob_regex(p).match(path) for p in (meta.get("when") or {}).get("paths") or []):
                continue
            full = os.path.join(repo, path)
            if not os.path.isfile(full):
                continue
            for line, message in rule(path, entry.read_text(full), repo):
                lines = changed[path]
                if lines is None or line in lines:
                    violations.append((path, line, meta["id"], message))
    return sorted(set(violations))


def main(argv):
    parser = argparse.ArgumentParser(prog="knowledge.py", description="Foreman's port to Knowledge.")
    commands = parser.add_subparsers(dest="command", required=True)
    one = commands.add_parser("constraints")
    one.add_argument("knowledge_dir")
    two = commands.add_parser("recall")
    two.add_argument("knowledge_dir")
    two.add_argument("--org")
    two.add_argument("--scopes")
    two.add_argument("--paths", nargs="*", default=[])
    two.add_argument("--error-file")
    two.add_argument("--topics", default="")
    three = commands.add_parser("add")
    three.add_argument("knowledge_dir")
    three.add_argument("draft")
    four = commands.add_parser("check")
    four.add_argument("knowledge_dir")
    four.add_argument("--org")
    four.add_argument("--scopes")
    four.add_argument("--repo", default=".")
    try:
        args = parser.parse_args(argv[1:])
    except SystemExit as stop:
        return 2 if stop.code else 0
    scopes = match.parse_scopes(args.scopes) if getattr(args, "scopes", None) is not None else None

    if args.command == "constraints":
        for text in constraints(args.knowledge_dir):
            print(f"- {text}")
        return 0
    if args.command == "recall":
        error = ""
        if args.error_file:
            with open(args.error_file, encoding="utf-8", errors="ignore") as handle:
                error = handle.read()
        slots = match.recall_slots(args.knowledge_dir, args.org, args.paths, error,
                                   match.parse_topics(args.topics), scopes)
        print("\n".join(match.render(slots)))
        return 0
    if args.command == "check":
        violations = check(args.knowledge_dir, args.org, args.repo, scopes)
        for rel, line, ident, message in violations:
            print(f"{rel}:{line}: [{ident}] {message}")
        if violations:
            print(f"{len(violations)} violation(s) in lines you added: fix them, then run the compile "
                  "check again. Each one is a rule this repository or the organisation already learned.")
        return 1 if violations else 0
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
