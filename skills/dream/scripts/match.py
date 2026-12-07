"""Recall by trigger: which Knowledge Entries apply to this task (ADR-050, Q8).

The script half of recall. Given the files a task will touch and, on a retry, the error it failed
with, it prints the summary line of every accepted entry whose `when.paths` matches one of the files or
whose `when.errors` text appears in the error. The engine pastes these lines into the Worker Brief and
picks by kind of task (`when.tasks`) from the index itself, which needs meaning a script does not have.

Constraints are left out: the Brief already carries every one of them verbatim (ADR-016).

An organisation entry with a `scope` (["ads"]) reaches only a repository that declared one of those
scopes; an entry with none reaches every repository. The repository's scopes are the SCOPES file
beside the organisation's entries (`.harness/org/SCOPES`, written by /foreman from the owner's
`~/.foreman/config.json`), or `--scopes`. No file means no scopes: only unscoped entries reach it
(Foreman ADR-058).

A store kept by topic (Foreman ADR-062) prints, for each topic that applies, its path, its rule verbatim and the
paths of the cases that matched, then the ids of its related topics; the topic file lists its other cases. A
task names topics with `--topics` (its `Topics:` line); a named topic applies whole.

    python -I match.py <knowledge_dir> [--org <org_entries_dir>] [--scopes a,b] [--paths FILE ...]
                       [--error-file F] [--topics a,b]
"""
import argparse
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import entry  # noqa: E402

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
    for rel, meta, _ in entry.store_entries(knowledge_dir):
        yield f".harness/knowledge/{rel}", meta
    if org_dir and os.path.isdir(org_dir):
        for file_path, meta, _ in entry.load_all(org_dir):
            rel = os.path.relpath(file_path, org_dir).replace("\\", "/")
            yield f".harness/org/entries/{rel}", meta


SCOPES_FILE = "SCOPES"


def parse_scopes(text):
    """The scope names in a SCOPES file or a --scopes value: separated by commas, spaces or lines,
    lower-cased; '#' starts a comment."""
    names = set()
    for line in (text or "").splitlines():
        for name in re.split(r"[,\s]+", line.split("#", 1)[0]):
            if name:
                names.add(name.lower())
    return names


def read_scopes(org_dir):
    """The scopes this repository declared: the SCOPES file beside `org_dir` (`.harness/org/SCOPES`
    next to `.harness/org/entries/`). Missing file or no organisation: no scopes."""
    if not org_dir:
        return set()
    path = os.path.join(os.path.dirname(os.path.normpath(org_dir)), SCOPES_FILE)
    return parse_scopes(entry.read_text(path)) if os.path.isfile(path) else set()


def in_scope(meta, scopes):
    """True when the entry reaches a repository with these scopes: it has no scope, or shares one."""
    wanted = meta.get("scope")
    return not wanted or bool({name.lower() for name in wanted} & set(scopes))


def parse_topics(text):
    """The topic ids a task named (its `Topics:` line): separated by commas or spaces, backticks dropped;
    '-' alone means none."""
    names = [name.strip("`").lower() for name in re.split(r"[,\s]+", text or "")]
    return [name for name in names if name and name != "-"]


RECALL_LIMIT = 8  # a Brief carries at most this many recalled entries; a long Brief gets skimmed


def narrowness(pattern):
    """How narrow a path glob is: the fixed characters of its file-name part, then of the whole glob.

    `**/*ViewModel.kt` is (12, 12), `**/src/main/**/*.kt` (3, 10), `**/*.kt` (3, 3): a glob written for
    one kind of file says more about the task than one that matches every Kotlin file.
    """
    pattern = pattern.replace("\\", "/")

    def fixed(text):
        return len(re.sub(r"[*?/]", "", text))

    return fixed(pattern.rsplit("/", 1)[-1]), fixed(pattern)


def _narrowest(meta, paths):
    """The narrowness of the narrowest `when.paths` glob that matches one of the files; (0, 0) if none."""
    best = (0, 0)
    for pattern in (meta.get("when") or {}).get("paths") or []:
        regex = glob_regex(pattern)
        if any(regex.match(p.replace("\\", "/")) for p in paths):
            best = max(best, narrowness(pattern))
    return best


def _rank(item, paths=()):
    """An error match first, then this repository before the organisation, then the narrowest glob,
    then an entry no check enforces before one a check does, then what helped most, then the id.

    Measured 2026-12-02: no organisation entry had been used yet, so the order fell back to the id,
    and for a *ViewModel.kt file the ViewModel lessons ranked as low as 19th of 24, behind lessons that
    match every Kotlin file. An entry with a `check` already fails the compile step on a broken line,
    so at the same narrowness it gives its place to one nothing else enforces.
    """
    rel, meta, reasons = item
    score = meta.get("confidence") or {}
    used = score.get("used", 0)
    ratio = score.get("helped", 0) / used if used else 0.5  # an untried entry sits in the middle
    file_part, whole = _narrowest(meta, paths)
    return (not any(r.startswith("error") for r in reasons), rel.startswith(".harness/org/"),
            -file_part, -whole, bool(meta.get("check")), -ratio, -used, meta["id"])


def recall(knowledge_dir, org_dir=None, paths=(), error="", include_constraints=False,
           limit=RECALL_LIMIT, scopes=None):
    """[(path, meta, reasons)] for the accepted entries that apply, best first, at most `limit`
    (None: all); Constraints only when asked (the Brief already carries them verbatim, ADR-016; a
    check may still belong to one). `scopes` None reads the repository's SCOPES file."""
    if scopes is None:
        scopes = read_scopes(org_dir)
    found = []
    for rel, meta in _candidates(knowledge_dir, org_dir):
        if meta["status"] != "accepted" or (meta.get("constraint") and not include_constraints):
            continue
        if not in_scope(meta, scopes):
            continue
        reasons = matches(meta, paths, error)
        if reasons:
            found.append((rel, meta, reasons))
    found.sort(key=lambda item: _rank(item, paths))
    return found if limit is None else found[:limit]


TOPIC_LIMIT = 4  # at most this many of the RECALL_LIMIT slots go to topics (Foreman ADR-062)


def _topics(knowledge_dir):
    """{topic id: (rel, meta, body, [(case rel, case meta)])} for the accepted topics of a store."""
    entries = entry.store_entries(knowledge_dir) if os.path.isdir(knowledge_dir) else []
    topics = {meta["id"]: (f".harness/knowledge/{rel}", meta, body, []) for rel, meta, body in entries
              if meta["kind"] == "topic" and meta["status"] == "accepted"}
    for rel, meta, _ in entries:
        if meta.get("topic") in topics and meta["status"] == "accepted" and not meta.get("constraint"):
            topics[meta["topic"]][3].append((f".harness/knowledge/{rel}", meta))
    return topics


def recall_slots(knowledge_dir, org_dir=None, paths=(), error="", topics=(), scopes=None):
    """What a Brief's Recalled knowledge section carries, best first: a list of slots, at most RECALL_LIMIT.

    A slot is ("entry", rel, meta, reasons) for an entry outside any topic, or
    ("topic", rel, meta, body, matched, others) for a topic: `matched` the cases that apply,
    [(rel, meta, reasons)]; `others` its other cases, [(rel, meta)]. A topic applies when one of its cases
    matches the task's files or error, or when the task names it (`topics`, from its `Topics:` line). A topic
    and its matched cases take one slot, and topics take at most TOPIC_LIMIT. Order: an error match first,
    then the topics the task named, then the rest as `recall` ranks them.
    """
    known = _topics(knowledge_dir)
    named = [name for name in dict.fromkeys(topics) if name in known]
    slots, by_topic = [], {}
    for rel, meta, reasons in recall(knowledge_dir, org_dir, paths, error, limit=None, scopes=scopes):
        topic = meta.get("topic") if meta.get("topic") in known else None
        if topic is None:
            slots.append(["entry", rel, meta, reasons])
        elif topic in by_topic:
            by_topic[topic][4].append((rel, meta, reasons))
        else:
            t_rel, t_meta, t_body, _ = known[topic]
            by_topic[topic] = ["topic", t_rel, t_meta, t_body, [(rel, meta, reasons)], []]
            slots.append(by_topic[topic])
    for name in named:
        if name not in by_topic:
            t_rel, t_meta, t_body, _ = known[name]
            by_topic[name] = ["topic", t_rel, t_meta, t_body, [], []]
            slots.append(by_topic[name])
    for name, slot in by_topic.items():
        matched = {rel for rel, _, _ in slot[4]}
        slot[5] = [(rel, meta) for rel, meta in known[name][3] if rel not in matched]
        if slot[2].get("related"):  # only links to accepted topics reach a Brief; writers refuse the others
            slot[2] = dict(slot[2], related=[other for other in slot[2]["related"] if other in known])

    def key(index_slot):
        index, slot = index_slot
        reasons = [r for _, _, rs in slot[4] for r in rs] if slot[0] == "topic" else slot[3]
        has_error = any(r.startswith("error") for r in reasons)
        is_named = slot[0] == "topic" and slot[2]["id"] in named
        return (not has_error, not is_named, index)

    chosen, topic_count = [], 0
    for _, slot in sorted(enumerate(slots), key=key):
        if slot[0] == "topic":
            if topic_count >= TOPIC_LIMIT:
                continue
            topic_count += 1
        chosen.append(tuple(slot))
        if len(chosen) >= RECALL_LIMIT:
            break
    return chosen


def render(slots):
    """The lines recall prints for a Brief.

    Only lines that start with "- `" at the left margin name what the Brief delivers: an entry, a topic,
    and the cases of a topic that matched. The digest counts those as used (digest.RECALLED).

    A topic prints its path and rule, a matched case its path only: the rule is what the Worker needs, and
    the summaries made the section 3.9 times as long as the eight lines it replaced (597 toolbox Briefs,
    2026-12-07). Unmatched cases are not printed; the topic file lists them.
    A topic's "related" ids follow its rule on a `  Related:` line: names only, never their rules (owner,
    2026-12-07); the Worker opens one when it needs it.
    """
    lines = []
    for slot in slots:
        if slot[0] == "entry":
            _, rel, meta, reasons = slot
            lines.append(f"- `{rel}` — {meta['kind']} — {meta['summary']} (matched: {'; '.join(reasons)})")
            continue
        _, rel, meta, body, matched, others = slot
        reasons = list(dict.fromkeys(r for _, _, rs in matched for r in rs)) or ["topic named by the task"]
        lines.append(f"- `{rel}` — topic (matched: {'; '.join(reasons)})")
        lines.append(f"  Rule: {entry.topic_rule(body)}")
        if meta.get("related"):
            lines.append(f"  Related: {', '.join(meta['related'])}")
        for case_rel, _, case_reasons in matched:
            lines.append(f"- `{case_rel}` — case (matched: {'; '.join(case_reasons)})")
    return lines or ["(no entry matches this task's files or error)"]


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("knowledge_dir")
    parser.add_argument("--org")
    parser.add_argument("--scopes")
    parser.add_argument("--paths", nargs="*", default=[])
    parser.add_argument("--error-file")
    parser.add_argument("--topics", default="")
    args = parser.parse_args(argv[1:])
    error = ""
    if args.error_file:
        with open(args.error_file, encoding="utf-8", errors="ignore") as handle:
            error = handle.read()
    scopes = parse_scopes(args.scopes) if args.scopes is not None else None
    slots = recall_slots(args.knowledge_dir, args.org, args.paths, error, parse_topics(args.topics), scopes)
    print("\n".join(render(slots)))
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv))
