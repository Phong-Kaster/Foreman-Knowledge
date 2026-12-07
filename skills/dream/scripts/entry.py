"""Read, validate and write Knowledge Entries (schema/knowledge-entry.md).

An entry is one markdown file: a JSON object between two `---` lines, then the body. Every write goes
through `write()`, which refuses an entry that breaks the schema, so a malformed entry never lands.

    python -I entry.py validate <dir>     # validate every *.md under <dir>; exit 1 on any error
"""
import codecs
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))  # python -I does not add it; validate imports checks

KINDS = ("episode", "lesson", "solution", "topic")
TIERS = ("repository", "organisation")
STATUSES = ("proposed", "accepted", "retired")
AUTHORS = ("dreaming", "engine", "human")
TRIGGERS = ("errors", "paths", "tasks")
ID = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
# 'com/phongkaster/kanso/': one app's source path. Only the slash form: a dotted name such as
# 'com.google.android.material' is a library a stack lesson may rightly name.
REPOSITORY_PACKAGE = re.compile(r"\b(com|org|io|net|dev|app)/[a-z0-9_]+/[a-z0-9_]+/")
SUMMARY_MAX = 200
BODY_MAX = 4096
FENCE = "---"
# A store kept by topic (Foreman ADR-062): topics/<topic>.md holds the rule every case shares, and each case is
# topics/<topic>/<case>.md, a lesson with a "topic" field. Both are short so a Worker's Brief can carry the rule
# itself: on the Photo-Edit-Toolbox runs Workers opened 6 of the 2219 entries their Briefs listed, and the bodies
# were 158 words on average, most of it an incident log the dream reports already held.
TOPICS = "topics"
FOLDER_OF_KIND = {"lesson": "lessons", "episode": "episodes", "solution": "solutions"}
TOPIC_RULE_MAX = 80   # words of a topic's rule, between **Rule.** and **Cases**
CASE_BODY_MAX = 600   # words of a case's whole body (owner, 2026-12-07; was 150)
# A topic may name, in "related", the topics a reader of it must also follow: one way, topic to topic, never a
# case. The Brief prints their ids, not their rules (owner, 2026-12-07, option A). Three is a guess, not measured.
RELATED_MAX = 3
RULE_LABEL = "**Rule.**"
CASES_LABEL = "**Cases**"
TASK_ID = re.compile(r"\bT-\d{3}\b")  # the engine's task ids: T-001, T-012


def read_text(path):
    """A Markdown file the engine or a person wrote: UTF-8, with any byte that is not UTF-8 read as
    Windows-1252 — byte by byte, never the whole file.

    Found on Foreman-Proving-Ground, 2026-11-13: its PROJECT.md was UTF-8 with one stray byte 0x97
    (an em dash in Windows-1252, written by PowerShell 5.1, whose Set-Content defaults to the ANSI
    code page). UTF-8 alone crashed the port; reading the whole file as Windows-1252 instead turned its
    real UTF-8 dashes into 'â€”' and that mojibake was committed. Everything this package writes is UTF-8.
    """
    with open(path, "rb") as handle:
        data = handle.read()
    if data.startswith(b"\xef\xbb\xbf"):
        data = data[3:]
    return data.decode("utf-8", errors=_CP1252_FALLBACK)


def _cp1252_bytes(error):
    bad = error.object[error.start:error.end]
    return bad.decode("cp1252", errors="replace"), error.end


_CP1252_FALLBACK = "foreman-cp1252-fallback"
codecs.register_error(_CP1252_FALLBACK, _cp1252_bytes)


def repair_mojibake(text):
    """Undo UTF-8 that was read as Windows-1252 ('â€”' -> '—'), line by line, only where it round-trips."""
    out = []
    for line in text.split("\n"):
        try:
            fixed = line.encode("cp1252").decode("utf-8")
        except (UnicodeEncodeError, UnicodeDecodeError):
            fixed = line
        out.append(fixed)
    return "\n".join(out)


class EntryError(ValueError):
    """Raised when a file is not an entry or an entry breaks the schema."""


def parse(text):
    """Split an entry's text into its frontmatter object and its body."""
    text = text.replace("\r\n", "\n")
    if not text.startswith(FENCE + "\n"):
        raise EntryError("no frontmatter: the file must start with a '---' line")
    end = text.find("\n" + FENCE + "\n", len(FENCE))
    if end < 0:
        raise EntryError("frontmatter is not closed by a '---' line")
    try:
        meta = json.loads(text[len(FENCE) + 1:end])
    except ValueError as error:
        raise EntryError(f"frontmatter is not a JSON object: {error}") from None
    if not isinstance(meta, dict):
        raise EntryError("frontmatter is not a JSON object")
    return meta, text[end + len(FENCE) + 2:].strip("\n")


def dump(meta, body):
    """Render an entry as text: frontmatter keys in schema order, then the body."""
    order = ["id", "kind", "topic", "tier", "status", "summary", "related", "when", "constraint", "order", "author"]
    ordered = {key: meta[key] for key in order if key in meta}
    ordered.update({key: value for key, value in meta.items() if key not in ordered})
    return f"{FENCE}\n{json.dumps(ordered, indent=2, ensure_ascii=False)}\n{FENCE}\n{body.strip()}\n"


def keep_owner(path, meta):
    """The meta to write over the entry at `path`: an entry the owner wrote stays the owner's.

    Dreaming may extend a rule the owner set — its evidence goes in `sources` — but the rule stays
    `author: human`. The organisation pass of 2026-11-16 rewrote kotlin-no-trailing-lambda as
    `dreaming` when it added one paragraph (Foreman-Knowledge PR #8).

    A `scope` the entry already has is kept when the new text names none: the organisation pass is
    shown each entry's summary, not its frontmatter, so an edit would otherwise drop the scope and
    send the entry back to every repository (Foreman ADR-058). Naming a scope changes it.
    """
    if os.path.exists(path):
        try:
            old, _ = load(path)
        except EntryError:
            return meta
        if old.get("author") == "human" and meta.get("author") != "human":
            meta = dict(meta, author="human")
        if old.get("scope") and "scope" not in meta:
            meta = dict(meta, scope=old["scope"])
    return meta


def organisation_problems(meta, body):
    """Why an organisation entry is really about one repository; an empty list means it is not.

    The test (ADR-050): moved to another app without changing a word, is it still true? A script can
    check the mechanical half of it — an organisation entry cites no line of any repository, names no
    repository's commits, matches files only through generic globs ('**/…', '*…'), and names no
    repository's source path (the 'com/<owner>/<app>/' part).
    """
    problems = []
    if meta.get("cites"):
        problems.append("an organisation entry cites no repository's file:line; that evidence stays "
                        "in the repository's own entry")
    if meta.get("commits"):
        problems.append("an organisation entry names no repository's commits")
    for path in (meta.get("when") or {}).get("paths") or []:
        if isinstance(path, str) and not path.startswith(("**", "*")):
            problems.append(f"organisation path {path!r} is one repository's path; use a generic glob "
                            "such as '**/ui/**/*.kt'")
    text = json.dumps(meta.get("when") or {}) + body
    if REPOSITORY_PACKAGE.search(text):
        problems.append("an organisation entry names a repository's source path; rewrite it without it")
    return problems


def validate(meta, body):
    """Return every way the entry breaks the schema; an empty list means it is valid."""
    problems = []

    def need(key, allowed=None):
        if key not in meta:
            problems.append(f"missing '{key}'")
        elif allowed and meta[key] not in allowed:
            problems.append(f"'{key}' is {meta[key]!r}, expected one of {', '.join(allowed)}")

    need("id")
    if "id" in meta and not (isinstance(meta["id"], str) and ID.match(meta["id"])):
        problems.append(f"'id' {meta['id']!r} is not kebab-case")
    need("kind", KINDS)
    need("tier", TIERS)
    need("status", STATUSES)
    need("author", AUTHORS)
    need("summary")
    summary = meta.get("summary")
    if summary is not None and (not isinstance(summary, str) or not summary.strip()
                                or "\n" in summary or len(summary) > SUMMARY_MAX):
        problems.append(f"'summary' must be one non-empty line of at most {SUMMARY_MAX} characters")

    constraint = meta.get("constraint", False)
    if constraint is not False:
        if constraint is not True:
            problems.append("'constraint' must be true or absent")
        elif meta.get("kind") != "lesson":
            problems.append("only a lesson can be a constraint")
        if not isinstance(meta.get("order"), int):
            problems.append("a constraint needs an integer 'order'")

    when = meta.get("when")
    if meta.get("kind") == "topic":
        pass  # a topic's trigger is the union of its cases' (topic_problems refuses one of its own)
    elif when is None:
        if constraint is not True:
            problems.append("missing 'when': an entry with no trigger is recalled only by luck")
    elif not isinstance(when, dict) or set(when) - set(TRIGGERS):
        problems.append(f"'when' must be an object with only {', '.join(TRIGGERS)}")
    else:
        lists = [when[key] for key in when]
        if any(not isinstance(item, list) or not all(isinstance(x, str) and x.strip() for x in item)
               for item in lists):
            problems.append("every 'when' trigger must be a list of non-empty strings")
        elif not any(lists) and constraint is not True:
            problems.append("'when' needs at least one non-empty trigger")

    if meta.get("tier") == "organisation":
        problems += organisation_problems(meta, body)
    elif meta.get("kind") == "solution" and not meta.get("commits"):
        problems.append("a solution needs 'commits': only merged work teaches (ADR-050)")
    if "check" in meta:
        import checks  # local: checks never imports entry
        if meta["check"] not in checks.CHECKS:
            problems.append(f"'check' {meta['check']!r} is not one of {', '.join(sorted(checks.CHECKS))}")
        if not (meta.get("when") or {}).get("paths"):
            problems.append("an entry with a 'check' needs 'when.paths': the files the check runs on")
    if "scope" in meta:
        scope = meta["scope"]
        if meta.get("tier") != "organisation":
            problems.append("only an organisation entry has a 'scope': a repository entry already "
                            "reaches one repository")
        if not isinstance(scope, list) or not scope or not all(isinstance(x, str) and ID.match(x)
                                                               for x in scope):
            problems.append("'scope' must be a non-empty list of kebab-case names, such as [\"ads\"]")
    if meta.get("status") == "retired" and not meta.get("retired_because"):
        problems.append("a retired entry needs 'retired_because'")
    for key in ("sources", "commits", "cites"):
        if key in meta and not isinstance(meta[key], list):
            problems.append(f"'{key}' must be a list")

    problems += topic_problems(meta, body)

    if not body.strip():
        problems.append("the body is empty")
    elif len(body.encode("utf-8")) > BODY_MAX:
        problems.append(f"the body is over {BODY_MAX} bytes: split it into two entries")
    return problems


def words(text):
    """How many words a text has: runs of non-whitespace."""
    return len(text.split())


def topic_rule(body):
    """A topic's rule: the text after **Rule.** up to **Cases** (or the end), whitespace folded."""
    start = body.find(RULE_LABEL)
    if start < 0:
        return ""
    rest = body[start + len(RULE_LABEL):]
    end = rest.find(CASES_LABEL)
    return " ".join((rest if end < 0 else rest[:end]).split())


def topic_problems(meta, body):
    """The rules a topic or a case must keep (Foreman ADR-062); an empty list for any other entry."""
    problems = []
    kind, topic = meta.get("kind"), meta.get("topic")
    if "related" in meta:
        problems += _related_shape(meta)
    if kind == "topic":
        if meta.get("tier") != "repository":
            problems.append("a topic is a repository entry: organisation entries stay grouped by area")
        for key in ("when", "constraint", "check", "topic"):
            if key in meta:
                problems.append(f"a topic has no '{key}': its cases carry the triggers and the checks")
        rule = topic_rule(body)
        if not rule:
            problems.append(f"a topic's body starts with its rule after '{RULE_LABEL}'")
        elif words(rule) > TOPIC_RULE_MAX:
            problems.append(f"the topic's rule is {words(rule)} words, over {TOPIC_RULE_MAX}: keep the rule every "
                            "case shares and move the rest into a case")
    elif topic is not None:
        if kind != "lesson":
            problems.append("only a lesson can be a case of a topic")
        if not (isinstance(topic, str) and ID.match(topic)):
            problems.append(f"'topic' {topic!r} is not kebab-case")
        if meta.get("tier") != "repository":
            problems.append("only a repository lesson can be a case of a topic")
        if meta.get("constraint"):
            problems.append("a Constraint is not a case: every Brief already carries it verbatim")
        if RULE_LABEL not in body:
            problems.append(f"a case's body starts with its rule after '{RULE_LABEL}'")
        if words(body) > CASE_BODY_MAX:
            problems.append(f"the case is {words(body)} words, over {CASE_BODY_MAX}: state the lesson, not its "
                            "history (the history is in 'evidence', 'sources' and the dream reports)")
        found = TASK_ID.search(body)
        if found:
            problems.append(f"the case names task {found.group(0)}: a lesson states the rule, not where it was "
                            "learned ('sources' records that)")
    return problems


def _related_shape(meta):
    """The rules a "related" field keeps on its own entry; whether its topics exist is related_problems'."""
    related = meta["related"]
    if meta.get("kind") != "topic":
        return ["only a topic has 'related': a case belongs to one topic, and topics link to topics"]
    if not (isinstance(related, list) and all(isinstance(name, str) and ID.match(name) for name in related)):
        return ["'related' is a list of topic ids in kebab-case"]
    problems = []
    if len(related) > RELATED_MAX:
        problems.append(f"'related' names {len(related)} topics, over {RELATED_MAX}: keep the ones a reader of "
                        "this topic must also follow")
    if meta.get("id") in related:
        problems.append("'related' names the topic itself")
    if len(set(related)) != len(related):
        problems.append("'related' names a topic twice")
    return problems


def related_problems(metas):
    """[message] for every link of a live topic to a topic that is not live in `metas` (a retired topic links
    nowhere, and nothing may link to it). Writers refuse these; recall skips such a link."""
    live = {meta.get("id") for meta in metas if meta.get("kind") == "topic" and meta.get("status") != "retired"}
    problems = []
    for meta in metas:
        related = meta.get("related")
        if meta.get("kind") != "topic" or meta.get("status") == "retired" or not isinstance(related, list):
            continue
        for name in related:
            if name not in live:
                problems.append(f"{meta.get('id')}: related topic {name!r} is not a live topic of this store; "
                                "point it at the topic that replaced it, or drop it")
    return problems


def folder_of(meta):
    """The folder of the store an entry belongs in, relative to the store: 'lessons', 'topics',
    'topics/<topic>' for a case."""
    if meta.get("kind") == "topic":
        return TOPICS
    if meta.get("topic"):
        return f"{TOPICS}/{meta['topic']}"
    return FOLDER_OF_KIND.get(meta.get("kind"), "")


def store_entries(knowledge_dir):
    """Every entry of a repository store: [(path relative to the store, meta, body)], sorted.

    Reads lessons/, episodes/, solutions/ and topics/ (topics/<topic>.md and topics/<topic>/<case>.md).
    Raises EntryError on an entry in the wrong folder or a case whose topic does not exist.
    """
    found = []
    for folder in (*FOLDER_OF_KIND.values(), TOPICS):
        root = os.path.join(knowledge_dir, folder)
        if not os.path.isdir(root):
            continue
        for path, meta, body in load_all(root):
            rel = os.path.relpath(path, knowledge_dir).replace("\\", "/")
            if os.path.dirname(rel) != folder_of(meta):
                raise EntryError(f"{path}: a {meta['kind']}"
                                 + (f" of topic {meta['topic']!r}" if meta.get("topic") else "")
                                 + f" belongs in {folder_of(meta)}/")
            found.append((rel, meta, body))
    topics = {meta["id"] for _, meta, _ in found if meta["kind"] == "topic"}
    for rel, meta, _ in found:
        if meta.get("topic") and meta["topic"] not in topics:
            raise EntryError(f"{rel}: its topic {meta['topic']!r} has no {TOPICS}/{meta['topic']}.md")
    return found


def load(path):
    """Read one entry file; raise EntryError naming the file if it is not a valid entry."""
    try:
        meta, body = parse(read_text(path))
    except EntryError as error:
        raise EntryError(f"{path}: {error}") from None
    problems = validate(meta, body)
    if problems:
        raise EntryError(f"{path}: " + "; ".join(problems))
    expected = os.path.splitext(os.path.basename(path))[0]
    if meta["id"] != expected:
        raise EntryError(f"{path}: 'id' {meta['id']!r} does not match the file name {expected!r}")
    return meta, body


def write(path, meta, body):
    """Validate, then write the entry; nothing is written if it breaks the schema."""
    problems = validate(meta, body)
    expected = os.path.splitext(os.path.basename(path))[0]
    if meta.get("id") != expected:
        problems.append(f"'id' {meta.get('id')!r} does not match the file name {expected!r}")
    if problems:
        raise EntryError(f"{path}: " + "; ".join(problems))
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(dump(meta, body))


def load_all(root):
    """Load every entry under root, sorted by path. Raises on the first invalid one."""
    found = []
    for directory, _, files in os.walk(root):
        for name in sorted(files):
            if name.endswith(".md"):
                found.append(os.path.join(directory, name))
    return [(path, *load(path)) for path in sorted(found)]


def main(argv):
    if len(argv) != 3 or argv[1] != "validate":
        print(__doc__.strip().splitlines()[-1].strip())
        return 2
    failures, count, ids = 0, 0, {}
    for directory, _, files in os.walk(argv[2]):
        for name in sorted(files):
            if not name.endswith(".md"):
                continue
            path = os.path.join(directory, name)
            count += 1
            try:
                meta, _ = load(path)
            except EntryError as error:
                failures += 1
                print(f"INVALID {error}")
                continue
            if meta["id"] in ids:
                failures += 1
                print(f"INVALID {path}: duplicate id, also {ids[meta['id']]}")
            ids[meta["id"]] = path
    print(f"{count - failures}/{count} entries valid")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv))
