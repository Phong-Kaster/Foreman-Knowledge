"""Apply an orchestrator's decisions to a store: the only way a Dreaming Pass writes (ADR-050).

Everything is validated first; if one entry is invalid, nothing is written. Then the entries are
written, retired or re-scored, PROJECT.md is regenerated, and the report is kept in the repository at
`<knowledge_dir>/dreaming/<date>.md` and printed for the pass's commit body.

    python -I apply.py <knowledge_dir> <decisions.json> [--repository Kanso]
"""
import argparse
import datetime
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import entry  # noqa: E402
import project  # noqa: E402

FOLDERS = {"lessons": "lesson", "episodes": "episode", "solutions": "solution"}


def _path(store, folder, identifier):
    if folder not in FOLDERS:
        raise entry.EntryError(f"unknown folder {folder!r}")
    return os.path.join(store, folder, identifier + ".md")


def plan(store, decisions):
    """Every file write the decisions imply, validated: [(path, meta, body, action)].

    One entry is written once: a retire or a score of an entry this pass also writes applies to the
    new version, never to the old file on disk (which would silently undo the edit).
    """
    pending, problems = {}, []  # path -> [meta, body, actions]

    def current(folder, identifier, verb):
        path = _path(store, folder, identifier)
        if path in pending:
            return path, pending[path]
        if not os.path.exists(path):
            problems.append(f"{identifier}: cannot {verb}, no such entry")
            return path, None
        meta, body = entry.load(path)
        pending[path] = [meta, body, []]
        return path, pending[path]

    for item in decisions.get("write", []):
        meta, body = item["meta"], item["body"]
        path = _path(store, item["folder"], meta.get("id", "?"))
        if meta.get("kind") != FOLDERS[item["folder"]]:
            problems.append(f"{meta.get('id')}: a {meta.get('kind')} cannot go in {item['folder']}/")
        meta = entry.keep_owner(path, meta)
        action = "updated" if os.path.exists(path) else "added"
        pending[path] = [meta, body, [action]]
    for item in decisions.get("retire", []):
        path, slot = current(item["folder"], item["id"], "retire")
        if slot:
            slot[0] = dict(slot[0], status="retired", retired_because=item["because"], author="dreaming")
            slot[2].append("retired")
    for item in decisions.get("confidence", []):
        path, slot = current(item["folder"], item["id"], "score")
        if slot:
            score = dict(slot[0].get("confidence") or {"used": 0, "helped": 0})
            score["used"] = score.get("used", 0) + item.get("used", 0)
            score["helped"] = score.get("helped", 0) + item.get("helped", 0)
            if item.get("helped"):
                score["last_confirmed"] = item.get("date", score.get("last_confirmed"))
            slot[0] = dict(slot[0], confidence=score)
            slot[2].append("scored")
    writes = []
    for path, (meta, body, actions) in pending.items():
        problems += [f"{meta.get('id')}: {p}" for p in entry.validate(meta, body)]
        writes.append((path, meta, body, actions[0]))  # reported under its first action
    if problems:
        raise entry.EntryError("nothing written:\n  " + "\n  ".join(problems))
    return writes


def report(writes, decisions, repository="this repository"):
    """The pass report, in three parts a reader cannot confuse (ADR-050):
    what was written to this repository; what is proposed to the organisation; what is about Foreman.
    """
    lines = [f"Dreaming Pass — {repository}", "=" * (len(repository) + 16), ""]
    lines += [f"## Written to {repository} (true only here)", ""]
    for action in ("added", "updated", "retired", "scored"):
        done = [meta for _, meta, _, act in writes if act == action]
        if done:
            lines.append(f"{action.capitalize()} ({len(done)}):")
            for meta in done:
                why = meta.get("retired_because") if action == "retired" else meta["summary"]
                lines.append(f"- {meta['kind']} {meta['id']}: {why}")
            lines.append("")
    extra = decisions.get("report", {})
    for key, title in (("organisation_candidates",
                        "## For the organisation (candidates for /dream org — not written anywhere yet)"),
                       ("foreman_suggestions", "## For Foreman (about the loop, not about the code)"),
                       ("retry_causes", "## Why tasks needed a second attempt"),
                       ("dropped", "## Dropped")):
        if extra.get(key):
            lines += [title, ""]
            for item in extra[key]:
                if isinstance(item, str):
                    text = item
                elif "cause" in item:
                    text = f"{item.get('task')}: {item['cause']}" + (f" ({item['entry']})" if item.get("entry") else "")                            + f" — {item.get('why', '')}"
                else:
                    text = item.get("summary") or item.get("what") or f"{item.get('entry')}: {item.get('why')}"
                lines.append(f"- {text}")
            lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def apply(store, decisions, repository="this repository", date=None):
    """Write the decisions, regenerate PROJECT.md, and keep the report in the repository's own
    `dreaming/<date>.md` — a repository pass's report never goes to Foreman-Knowledge."""
    writes = plan(store, decisions)
    project.assert_kept(store)  # a person's edit to PROJECT.md stops the pass before any entry is written
    for path, meta, body, _ in writes:
        entry.write(path, meta, body)
    project.generate(store)
    text = report(writes, decisions, repository)
    date = date or datetime.date.today().isoformat()
    os.makedirs(os.path.join(store, "dreaming"), exist_ok=True)
    name, n = f"{date}.md", 1
    while os.path.exists(os.path.join(store, "dreaming", name)):  # a second pass the same day
        n += 1
        name = f"{date}-{n}.md"
    with open(os.path.join(store, "dreaming", name), "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)
    return text


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("store")
    parser.add_argument("decisions")
    parser.add_argument("--repository", default="this repository", help="name shown in the report")
    args = parser.parse_args(argv[1:])
    with open(args.decisions, encoding="utf-8") as handle:
        decisions = json.load(handle)
    try:
        text = apply(args.store, decisions, args.repository)
    except entry.EntryError as error:
        print(error)
        return 1
    print(text)
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv))
