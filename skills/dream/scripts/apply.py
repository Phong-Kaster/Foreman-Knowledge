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

FOLDERS = {"lessons": "lesson", "episodes": "episode", "solutions": "solution", entry.TOPICS: "topic"}


def _kind_of(folder):
    """The kind a folder holds: its FOLDERS kind, or 'lesson' for a topic's case folder 'topics/<topic>'."""
    if folder in FOLDERS:
        return FOLDERS[folder]
    head, _, topic = folder.partition("/")
    if head == entry.TOPICS and entry.ID.match(topic):
        return "lesson"
    raise entry.EntryError(f"unknown folder {folder!r}")


def _path(store, folder, identifier):
    _kind_of(folder)
    return os.path.join(store, *folder.split("/"), identifier + ".md")


def moved_from(store, decisions):
    """The files a pass's moves leave behind, to delete once the moved entries are written."""
    return [os.path.normpath(_path(store, item["moved_from"], item["meta"].get("id", "?")))
            for item in decisions.get("write", []) if item.get("moved_from")]


def _store_problems(store, pending, removed):
    """What the store as a whole would break after this pass: an id held by two files, a case whose
    topic exists neither in the store nor in this pass, or a topic's "related" link to no live topic."""
    final = {}
    if os.path.isdir(store):
        try:
            for rel, meta, _ in entry.store_entries(store):
                final[os.path.normpath(os.path.join(store, rel))] = meta
        except entry.EntryError:
            pass  # a case this pass gives its topic, or a misplaced entry: validated below by its own write
    for path in removed:
        final.pop(path, None)
    for path, (meta, _, _) in pending.items():
        final[os.path.normpath(path)] = meta
    problems, seen = [], {}
    for path, meta in sorted(final.items()):
        if meta.get("id") in seen:
            problems.append(f"{meta.get('id')}: held by both {seen[meta['id']]} and {path}; a lesson regrouped "
                            "into a topic needs 'moved_from'")
        seen[meta.get("id")] = path
    topics = {meta.get("id") for meta in final.values() if meta.get("kind") == "topic"}
    for meta in final.values():
        if meta.get("topic") and meta["topic"] not in topics:
            problems.append(f"{meta.get('id')}: its topic {meta['topic']!r} is neither in the store nor in this pass")
    problems += entry.related_problems(list(final.values()))  # a retired or merged topic takes its links along
    return problems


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
        if meta.get("kind") != _kind_of(item["folder"]) or entry.folder_of(meta) != item["folder"]:
            problems.append(f"{meta.get('id')}: a {meta.get('kind')}"
                            + (f" of topic {meta['topic']!r}" if meta.get("topic") else "")
                            + f" cannot go in {item['folder']}/")
        action = "updated" if os.path.exists(path) else "added"
        if item.get("moved_from"):  # a lesson regrouped into a topic keeps its id and its history (ADR-062)
            old = _path(store, item["moved_from"], meta.get("id", "?"))
            if not os.path.exists(old):
                problems.append(f"{meta.get('id')}: cannot move it from {item['moved_from']}/, no such entry")
            else:
                meta = entry.keep_owner(old, meta)
                action = "updated"
        meta = entry.keep_owner(path, meta)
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
    problems += _store_problems(store, pending, moved_from(store, decisions))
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
    for path in moved_from(store, decisions):
        if os.path.exists(path):
            os.remove(path)
    project.generate(store, discard_hand_edits=True)  # checked above, before any write; the entries changed since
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
