"""Checks: a Lesson that keeps being broken becomes a check a script runs (ADR-050, owner's choice
2026-11-13 — "a rule enforced by a script is a rule; a rule living only in a prompt is a wish").

An entry names its check in its frontmatter (`"check": "trailing_lambda"`). `knowledge.py check`
runs the checks of every accepted entry whose `when.paths` match the files a Worker changed, on the
lines it added, and prints each violation as `path:line: [entry-id] message`. Each check is a function
here: (path, text) -> [(line_number, message)]. They are simple line rules, tuned against real code
(Kanso, Foreman-Proving-Ground), and err toward silence: a false alarm costs a Worker an attempt.
"""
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


def trailing_lambda(path, text):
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


def kdoc_author(path, text):
    """Every class, object, interface and function declared here has KDoc carrying `@author`."""
    lines = text.split("\n")
    found = []
    for index, raw in enumerate(lines):
        code = _strip(raw)
        if not DECLARATION.match(code) or code.lstrip().startswith(("*", "/*")):
            continue
        if re.match(r"^\s*(?:(?:private|internal|public|override)\s+)*companion\s+object\b", code):
            continue
        cursor = index - 1
        while cursor >= 0 and re.match(r"^\s*@\w+", lines[cursor]):  # annotations between KDoc and code
            cursor -= 1
        block = []
        if cursor >= 0 and lines[cursor].strip().endswith("*/"):
            while cursor >= 0:
                block.append(lines[cursor])
                if lines[cursor].strip().startswith("/**"):
                    break
                cursor -= 1
        if not block or "@author" not in "\n".join(block):
            kind = DECLARATION.match(code).group(1)
            found.append((index + 1, f"{kind} without a KDoc carrying @author"))
    return found


CHECKS = {"trailing_lambda": trailing_lambda, "kdoc_author": kdoc_author}
