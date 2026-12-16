"""Checks: a Lesson that keeps being broken becomes a check a script runs (ADR-050, owner's choice
2026-11-13 — "a rule enforced by a script is a rule; a rule living only in a prompt is a wish").

An entry names its check in its frontmatter (`"check": "trailing_lambda"`). `knowledge.py check`
runs the checks of every accepted entry whose `when.paths` match the files a Worker changed, on the
lines it added, and prints each violation as `path:line: [entry-id] message`. Each check is a function
here: (path, text, repo) -> [(line_number, message)]; `repo` is the repository root, for a check that
must read another file (a translation). They are simple line rules, tuned against real code
(Kanso, Foreman-Proving-Ground), and err toward silence: a false alarm costs a Worker an attempt.
"""
import os
import re

KEYWORDS = {"if", "when", "for", "while", "catch", "else", "try", "finally", "do", "init", "fun",
            "class", "object", "interface", "constructor", "get", "set", "return", "companion",
            "enum", "sealed", "data", "abstract", "open", "override", "private", "internal",
            "public", "protected", "suspend", "inline", "annotation", "value", "inner", "import",
            "package", "typealias", "val", "var", "is", "in", "throw", "where", "by"}
DECLARATION = re.compile(r"^\s*(?:@\w+(?:\([^)]*\))?\s+)*(?:(?:private|internal|public|protected|override|"
                         r"open|abstract|sealed|data|enum|inner|inline|suspend|operator|infix|tailrec|"
                         r"external|annotation|value|const|lateinit|companion|actual|expect)\s+)*"
                         r"(fun|class|object|interface)\b")
NAME_BEFORE_PARENS = re.compile(r"([A-Za-z_][A-Za-z0-9_]*)\s*(?:<[^<>]*>)?$")
NAME_BEFORE_BRACE = re.compile(r"(?:^|[^\w:.@])([A-Za-z_][A-Za-z0-9_]*)$|\.([A-Za-z_][A-Za-z0-9_]*)$")
SUPERTYPES = re.compile(r":\s*[\w<>?, .()]*$")


def _strip(line):
    """The line without strings and line comments, so a brace inside them is never read as code."""
    line = re.sub(r'"(?:\\.|[^"\\])*"', '""', line)
    line = re.sub(r"'(?:\\.|[^'\\])'", "''", line)
    line = re.sub(r"/\*.*?\*/", "", line)  # `/* a ) here */` must not move the parenthesis count
    return line.split("//", 1)[0]


LOOK_BACK = 80  # lines an argument list may span before its `) {`


def _opening_paren(prefix, previous):
    """(the code line holding the `(` that the `)` ending `prefix` closes, its index), searching this line
    and then the lines before it: `Box(` … `) {` spans lines. None when it is not found."""
    depth = 0
    lines = [prefix] + list(reversed(previous[-LOOK_BACK:]))
    for back, code in enumerate(lines):
        for index in range(len(code) - 1, -1, -1):
            depth += {")": 1, "(": -1}.get(code[index], 0)
            if depth == 0:
                above = next((line for line in lines[back + 1:] if line.strip()), "")
                return code, index, above
    return None


def _brace_owner(code, pos, previous=()):
    """The call a `{` at `pos` is passed to as a trailing lambda, or None when it is not one.
    `previous` holds the code of the lines before, for a call whose arguments span lines."""
    prefix = code[:pos].rstrip()
    if prefix.endswith(")"):
        found = _opening_paren(prefix, list(previous))
        if not found:
            return None
        line, index, above = found
        if line is not prefix and DECLARATION.match(line):  # `fun X(` … `) {` closes a parameter list
            return None
        head = line[:index].rstrip()
        name = NAME_BEFORE_PARENS.search(head)
        if not name or name.group(1) in KEYWORDS:
            return None
        before = head[:name.start(1)].rstrip() or above.rstrip()  # `) :` may end the line above
        if re.search(r"(?<![?:]):$", before):  # `) : Base(` … `) {`, `: this(` … `) {`, never `?: run(`
            return None
        return name.group(1)
    name = NAME_BEFORE_BRACE.search(prefix)
    if not name:
        return None
    word = name.group(1) or name.group(2)
    if word in KEYWORDS or SUPERTYPES.search(prefix):  # `class X : Y {`, `) : Type {`
        return None
    return word


def trailing_lambda(path, text, repo=None):
    """`Row(...) {`, `items.forEach {` or `keys.sumOf { it.width }`: a lambda passed after the call.
    The rule: pass it by name inside the parentheses."""
    found = []
    in_block_comment = False
    previous = []  # the code of every line before this one, comments emptied
    for number, raw in enumerate(text.split("\n"), start=1):
        line = raw
        if in_block_comment:
            if "*/" not in line:
                previous.append("")
                continue
            line, in_block_comment = line.split("*/", 1)[1], False
        if "/*" in line and "*/" not in line.split("/*", 1)[1]:
            line, in_block_comment = line.split("/*", 1)[0], True
        code = _strip(line)
        before = list(previous)
        previous.append(code)
        if "{" not in code or DECLARATION.match(code) or re.search(r"\bobject\s*:", code):
            continue
        for brace in re.finditer(r"\{", code):
            owner = _brace_owner(code, brace.start(), before)
            if owner:
                found.append((number, f"trailing lambda after `{owner}`: pass it by name inside the "
                                      f"parentheses, e.g. `{owner}(…, content = {{ … }})`"))
                break
    return found


def retired(path, text, repo=None):
    return []


def _close_block(text, start, nested):
    depth, index = 1, start + 2
    while index < len(text) and depth:
        if text.startswith("*/", index):
            depth, index = depth - 1, index + 2
        elif nested and text.startswith("/*", index):
            depth, index = depth + 1, index + 2
        else:
            index += 1
    return index


def _close_quote(text, start):
    mark = "'''" if text.startswith("'''", start) else "'"
    index = start + len(mark)
    while index < len(text) and not text.startswith(mark, index):
        if len(mark) == 1 and text[index] == "\n":
            return index
        index += 2 if text[index] == "\\" else 1
    return index + len(mark)


def _comment_spans(text, java):
    spans, modes, index = [], [["code", 0]], 0
    while index < len(text):
        mode = modes[-1]
        char = text[index]
        if mode[0] == "code":
            if text.startswith("//", index):
                end = text.find("\n", index)
                end = len(text) if end < 0 else end
                spans.append((index, end))
                index = end
                continue
            if text.startswith("/*", index):
                end = _close_block(text, index, nested=not java)
                spans.append((index, end))
                index = end
                continue
            if char == "'":
                index = _close_quote(text, index)
                continue
            if text.startswith('"""', index):
                modes.append(["raw", 0])
                index += 3
                continue
            if char == '"':
                modes.append(["string", 0])
            elif char == "{":
                mode[1] += 1
            elif char == "}":
                if mode[1] == 0 and len(modes) > 1:
                    modes.pop()
                else:
                    mode[1] -= 1
            index += 1
            continue
        if not java and text.startswith("${", index):
            modes.append(["code", 0])
            index += 2
        elif char == "\\" and (java or mode[0] == "string"):
            index += 2
        elif mode[0] == "raw" and text.startswith('"""', index) and not text.startswith('""""', index):
            modes.pop()
            index += 3
        elif mode[0] == "string" and char in '"\n':
            modes.pop()
            index += 1
        else:
            index += 1
    return spans


def _removed_lines(repo):
    if repo is None:
        return []
    import subprocess
    try:
        out = subprocess.run(["git", "-C", repo, "diff", "-U0", "--no-color", "HEAD"], capture_output=True,
                             text=True, encoding="utf-8", errors="replace", timeout=60)
    except (OSError, subprocess.SubprocessError):
        return []
    return [line[1:].strip() for line in out.stdout.split("\n")
            if line.startswith("-") and not line.startswith("--- ")]


def _comments_allowed(path, repo):
    listed = os.path.join(repo or "", ".harness", "org", "COMMENTS_ALLOWED")
    if repo is None or not os.path.isfile(listed):
        return False
    import match
    with open(listed, encoding="utf-8-sig") as handle:
        globs = [line.strip() for line in handle if line.strip()]
    return any(match.glob_regex(glob).match(path.replace("\\", "/")) for glob in globs)


COMMENTED_CODE = (".kt", ".kts", ".java", ".gradle", ".xml")


def no_comment(path, text, repo=None):
    suffix = os.path.splitext(path)[1].lower()
    if suffix not in COMMENTED_CODE or _comments_allowed(path, repo):
        return []
    if suffix == ".xml":
        spans = [found.span() for found in re.finditer(r"<!--.*?(?:-->|\Z)", text, re.S)]
    else:
        spans = _comment_spans(text, java=suffix == ".java")
    removed = _removed_lines(repo) if spans else []
    found = []
    for start, end in spans:
        first = text.count("\n", 0, start) + 1
        lines = text[start:end].split("\n")
        for offset, raw in enumerate(lines):
            words = raw.strip()
            if len(lines) > 1 and not re.search(r"\w", words):
                continue
            if any(old.endswith(words) for old in removed):
                continue
            found.append((first + offset, f"comment `{words[:60]}`: the owner allows no comment in code, KDoc "
                                          "included; delete it and let the names say it"))
    return found


# A name a person's words are given to: `text =`, `contentDescription =`, `playLabel =`, `description =`
# (the music run's MusicControlButton). Not `label` alone: that is an animation's debug name.
TEXT_NAME = re.compile(r"\b([A-Za-z_]\w*)\s*=(?!=)")
TEXT_NAME_END = re.compile(r"(?i)(text|label|title|description|message|placeholder|hint|headline)$")
LITERAL = re.compile(r"\"((?:\\.|[^\"\\])*)\"")
ANNOTATIONS_ONLY = re.compile(r"^\s*(?:@[\w.]+(?:\([^)]*\))?\s*)+$")
PREVIEW = re.compile(r"@\w*Preview\w*")  # @Preview, @PreviewLightDark, a project's @ThemePreviews
FUN = re.compile(r"\bfun\b")
TEXT_POSITIONAL = re.compile(r"\bText\(\s*\"((?:\\.|[^\"\\])*)\"")
TOAST = re.compile(r"\bToast\.makeText\([^,]+,\s*\"((?:\\.|[^\"\\])*)\"")
TEST_SOURCE = re.compile(r"(^|/)src/(test|androidTest|testFixtures|sharedTest)[^/]*/|Test\.kt$")


def _uncommented(line):
    """The line up to a `//` that is not inside a string literal, with inline `/* */` removed."""
    out, in_string, index = [], False, 0
    while index < len(line):
        char = line[index]
        if in_string:
            out.append(char)
            if char == "\\" and index + 1 < len(line):
                out.append(line[index + 1])
                index += 1
            elif char == '"':
                in_string = False
        elif char == '"':
            in_string = True
            out.append(char)
        elif line.startswith("//", index):
            break
        elif line.startswith("/*", index):
            end = line.find("*/", index + 2)
            if end < 0:
                break
            index = end + 1
        else:
            out.append(char)
        index += 1
    return "".join(out)


def _words(literal):
    """True when a string literal, its `$templates` taken out, holds words a person reads."""
    bare = re.sub(r"\$\{[^}]*\}|\$\w+|\\.", " ", literal)
    return bool(re.search(r"[^\W\d_]{2,}", bare))


def _ui_literal(code):
    """The first string literal with words in it that this line gives to a person: after a name like
    `text =` or `playLabel =`, as `Text("…")`'s first argument, or as a Toast's text. None otherwise."""
    for name in TEXT_NAME.finditer(code):
        if name.group(1) == "label" or not TEXT_NAME_END.search(name.group(1)):
            continue
        rest = code[name.end():]
        stop = re.search(r",\s*[A-Za-z_]\w*\s*=(?!=)", rest)  # the next named argument starts
        for literal in LITERAL.finditer(rest[:stop.start()] if stop else rest):
            if _words(literal.group(1)):
                return literal.group(1)
    for pattern in (TEXT_POSITIONAL, TOAST):
        for literal in pattern.finditer(code):
            if _words(literal.group(1)):
                return literal.group(1)
    return None


def hardcoded_ui_string(path, text, repo=None):
    """`Text("Play")`, `contentDescription = "Pause"`: words a person reads, written in Kotlin instead of
    read from string resources, so no translation can reach them. Only inside the body of a `@Composable`
    function, never in a preview (`@Preview`, `@PreviewLightDark`, …), whose sample text is fine, never at
    file level (a `sampleText` value), never in tests. `label = "…"` is an animation's debug name, not
    text. Earned by the music run (Foreman-Proving-Ground, 2026-11-16): T-001 wrote Play / Pause / Next /
    Previous in Kotlin with the rule in its Brief, and only the Reviewer caught it."""
    if not path.endswith(".kt") or TEST_SOURCE.search(path.replace("\\", "/")) or "@Composable" not in text:
        return []
    found, in_block_comment = [], False
    pending, region, depth = None, None, 0  # region: [kind, depth at its `fun`, body opened yet]
    for number, raw in enumerate(text.split("\n"), start=1):
        line = raw
        if in_block_comment:
            if "*/" not in line:
                continue
            line, in_block_comment = line.split("*/", 1)[1], False
        if "/*" in line and "*/" not in line.split("/*", 1)[1]:
            line, in_block_comment = line.split("/*", 1)[0], True
        code = _uncommented(line)
        declares = bool(DECLARATION.match(code) and FUN.search(code))
        if ANNOTATIONS_ONLY.match(code) or declares:
            if PREVIEW.search(code):
                pending = "preview"
            elif "@Composable" in code and pending is None:
                pending = "composable"
        if declares and (region is None or not region[2]):
            region = [pending, depth, False] if pending else None
            pending = None
        if region and region[0] == "composable":
            hit = _ui_literal(code)
            if hit:
                found.append((number, f"user-facing text \"{hit[:40]}\" is written in Kotlin: put it in "
                                      "res/values/strings.xml and every values-<locale>/strings.xml, and read "
                                      "it with stringResource(R.string.…)"))
        blanked = _strip(code)
        depth += blanked.count("{") - blanked.count("}")
        if region:
            if depth > region[1]:
                region[2] = True
            elif region[2]:
                region = None  # the function's body closed
    return found


LOCALE_DIR = re.compile(r"^values-(?:[a-z]{2,3}(?:-r[A-Z]{2})?|b\+[A-Za-z0-9+]+)$")
RESOURCE_NAME = re.compile(r"<(string|plurals|string-array)\b[^>]*\bname=\"([^\"]+)\"")


def string_in_every_locale(path, text, repo=None):
    """A string added to `res/values/strings.xml` that a `values-<locale>/strings.xml` beside it lacks.
    Lint's MissingTranslation says the same, but only when the Iteration builds; this says it to the
    Worker that added the line. `translatable="false"` strings need no translation."""
    normal = path.replace("\\", "/")
    if repo is None or not re.search(r"(^|/)res/values/strings\.xml$", normal):
        return []
    res = os.path.join(repo, os.path.dirname(os.path.dirname(normal)))
    locales = []
    for name in sorted(os.listdir(res)) if os.path.isdir(res) else []:
        other = os.path.join(res, name, "strings.xml")
        if LOCALE_DIR.match(name) and os.path.isfile(other):
            with open(other, encoding="utf-8", errors="replace") as handle:
                names = {m.group(2) for m in RESOURCE_NAME.finditer(handle.read())}
            locales.append((name, names))
    found = []
    for number, line in enumerate(text.split("\n"), start=1):
        resource = RESOURCE_NAME.search(line)
        if not resource or 'translatable="false"' in line:
            continue
        missing = [name for name, names in locales if resource.group(2) not in names]
        if missing:
            found.append((number, f"string \"{resource.group(2)}\" has no translation in "
                                  f"{', '.join(m + '/strings.xml' for m in missing)}: add it there in the same change"))
    return found


CHECKS = {"trailing_lambda": trailing_lambda, "no_comment": no_comment, "kdoc_author": retired,
          "hardcoded_ui_string": hardcoded_ui_string, "string_in_every_locale": string_in_every_locale}
