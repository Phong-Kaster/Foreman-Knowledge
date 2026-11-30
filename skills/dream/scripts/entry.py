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

KINDS = ("episode", "lesson", "solution")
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
    order = ["id", "kind", "tier", "status", "summary", "when", "constraint", "order", "author"]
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
    if when is None:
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

    if not body.strip():
        problems.append("the body is empty")
    elif len(body.encode("utf-8")) > BODY_MAX:
        problems.append(f"the body is over {BODY_MAX} bytes: split it into two entries")
    return problems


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
