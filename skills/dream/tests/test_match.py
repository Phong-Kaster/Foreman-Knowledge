"""match.py: the right entries come back for a task's files and error, and only those."""
import os

import entry
import match


def write(root, folder, ident, when, tier="repository", **extra):
    meta = dict({"id": ident, "kind": {"lessons": "lesson", "episodes": "episode"}.get(folder, "lesson"),
                 "tier": tier, "status": "accepted", "summary": ident.replace("-", " "),
                 "when": when, "author": "dreaming"}, **extra)
    entry.write(os.path.join(root, folder, ident + ".md"), meta, "body")


def test_globs():
    assert match.glob_regex("**/*.kt").match("app/src/main/Foo.kt")
    assert match.glob_regex("**/*.kt").match("Foo.kt")
    assert match.glob_regex("app/src/main/java/**/ui/tool/**").match("app/src/main/java/com/x/ui/tool/a/B.kt")
    assert not match.glob_regex("app/*.kt").match("app/src/Foo.kt")


def test_paths_errors_and_what_is_left_out(tmp_path):
    knowledge, org = str(tmp_path / "k"), str(tmp_path / "org")
    write(knowledge, "lessons", "enum-when", {"errors": ["'when' expression must be exhaustive"],
                                              "paths": ["app/src/main/java/**/ui/tool/**"]})
    write(knowledge, "episodes", "curve-drag-crash", {"errors": ["Cannot coerce value to an empty range"]})
    write(knowledge, "lessons", "a-constraint", {}, constraint=True, order=1)
    write(knowledge, "lessons", "gone", {"paths": ["**/*.kt"]}, status="retired", retired_because="x")
    write(org, "code-style", "no-trailing-lambda", {"paths": ["**/*.kt"]}, tier="organisation")

    by_path = match.recall(knowledge, org, paths=["app/src/main/java/com/x/ui/tool/CurvesPanel.kt"])
    assert sorted(meta["id"] for _, meta, _ in by_path) == ["enum-when", "no-trailing-lambda"]
    assert any(rel == ".harness/org/entries/code-style/no-trailing-lambda.md" for rel, _, _ in by_path)

    error = "e: file:///D:/x/CurvesPanel.kt:118:15 'when'  expression must be\nexhaustive. Add the 'LIGHTNESS' branch"
    by_error = match.recall(knowledge, None, paths=[], error=error)
    assert [meta["id"] for _, meta, _ in by_error] == ["enum-when"]

    assert match.recall(knowledge, None, paths=["README.md"], error="BUILD SUCCESSFUL") == []
