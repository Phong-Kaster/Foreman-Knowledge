"""Recall by trigger: which Knowledge Entries apply to this task (ADR-050, Q8).

The script half of recall. Given the files a task will touch and, on a retry, the error it failed
with, it prints the summary line of every accepted entry whose `when.paths` matches one of the files or
whose `when.errors` text appears in the error. The engine pastes these lines into the Worker Brief and
picks by kind of task (`when.tasks`) from the index itself, which needs meaning a script does not have.

Constraints are left out: the Brief already carries every one of them verbatim (ADR-016).

    python -I match.py <knowledge_dir> [--org <org_entries_dir>] [--paths FILE ...] [--error-file F]
"""
import argparse
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import entry  # noqa: E402

FOLDERS = ("lessons", "episodes", "solutions")


def glob_regex(pattern):
    """A path glob as a regex: '**/' any directories (or none), '*' within one segment, '?' one char."""
    out, i = [], 0
    pattern = pattern.replace("\\", "/")
    while i < len(pattern):
        if pattern.startswith("**/", i):
            out.append("(?:.*/)?")
            i += 3
        elif pattern.startswith("**", i):
            out.append(".*")
            i += 2
        elif pattern[i] == "*":
            out.append("[^/]*")
            i += 1
        elif pattern[i] == "?":
            out.append("[^/]")
            i += 1
        else:
            out.append(re.escape(pattern[i]))
            i += 1
    return re.compile("^" + "".join(out) + "$", re.IGNORECASE)


def _fold(text):
    return re.sub(r"\s+", " ", text).strip().lower()


def matches(meta, paths, error):
    """The reasons this entry applies: ['path a/b.kt', 'error …']; empty when it does not."""
    when = meta.get("when") or {}
    reasons = []
    for pattern in when.get("paths") or []:
        regex = glob_regex(pattern)
        hit = next((p for p in paths if regex.match(p.replace("\\", "/"))), None)
        if hit:
            reasons.append(f"path {hit}")
            break
    folded = _fold(error) if error else ""
    for text in when.get("errors") or []:
        if folded and _fold(text) in folded:
            reasons.append(f"error '{text}'")
            break
    return reasons


def _candidates(knowledge_dir, org_dir):
    for folder in FOLDERS:
        path = os.path.join(knowledge_dir, folder)
        if os.path.isdir(path):
            for file_path, meta, _ in entry.load_all(path):
                yield f".harness/knowledge/{folder}/{os.path.basename(file_path)}", meta
    if org_dir and os.path.isdir(org_dir):
        for file_path, meta, _ in entry.load_all(org_dir):
            rel = os.path.relpath(file_path, org_dir).replace("\\", "/")
            yield f".harness/org/entries/{rel}", meta


def recall(knowledge_dir, org_dir=None, paths=(), error="", include_constraints=False):
    """[(path, meta, reasons)] for every accepted entry that applies; Constraints only when asked
    (the Brief already carries them verbatim, ADR-016; a check may still belong to one)."""
    found = []
    for rel, meta in _candidates(knowledge_dir, org_dir):
        if meta["status"] != "accepted" or (meta.get("constraint") and not include_constraints):
            continue
        reasons = matches(meta, paths, error)
        if reasons:
            found.append((rel, meta, reasons))
    return found


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("knowledge_dir")
    parser.add_argument("--org")
    parser.add_argument("--paths", nargs="*", default=[])
    parser.add_argument("--error-file")
    args = parser.parse_args(argv[1:])
    error = ""
    if args.error_file:
        with open(args.error_file, encoding="utf-8", errors="ignore") as handle:
            error = handle.read()
    found = recall(args.knowledge_dir, args.org, args.paths, error)
    for rel, meta, reasons in found:
        print(f"- `{rel}` — {meta['kind']} — {meta['summary']} (matched: {'; '.join(reasons)})")
    if not found:
        print("(no entry matches this task's files or error)")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv))
