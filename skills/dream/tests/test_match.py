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


def test_a_scoped_entry_reaches_only_a_repository_that_declared_its_scope(tmp_path):
    # Measured 2026-11-19: the ad-badge entry (only true in apps with rewarded ads) could be recalled in
    # Kanso, which has none, and two imaging/media entries came back for ReminderNotification.kt
    # because their globs were **/*.kt. A scope keeps such an entry to the repositories it is true in.
    knowledge, org = str(tmp_path / "k"), str(tmp_path / "harness" / "org" / "entries")
    write(org, "ui", "ad-badge", {"paths": ["**/*.kt"]}, tier="organisation", scope=["ads"])
    write(org, "imaging", "copy-a-bitmap", {"paths": ["**/*.kt"]}, tier="organisation",
          scope=["imaging", "media3"])
    write(org, "code-style", "no-trailing-lambda", {"paths": ["**/*.kt"]}, tier="organisation")
    files = ["app/src/main/java/x/notification/ReminderNotification.kt"]

    def ids(**kwargs):
        return sorted(meta["id"] for _, meta, _ in match.recall(knowledge, org, paths=files, **kwargs))

    # No SCOPES file: the repository declared nothing, so only unscoped entries reach it.
    assert ids() == ["no-trailing-lambda"]
    # The SCOPES file beside entries/ (.harness/org/SCOPES) is read when no scopes are passed.
    with open(os.path.join(os.path.dirname(org), "SCOPES"), "w", encoding="utf-8") as handle:
        handle.write("# written by /foreman\nADS\n")
    assert ids() == ["ad-badge", "no-trailing-lambda"]
    # One shared scope is enough; passed scopes win over the file; an empty set means none.
    assert ids(scopes={"media3"}) == ["copy-a-bitmap", "no-trailing-lambda"]
    assert ids(scopes=set()) == ["no-trailing-lambda"]


def test_scopes_parse_from_commas_spaces_lines_and_comments():
    assert match.parse_scopes("ads, imaging\nmedia3  # the music player\n\n# none\n") == \
        {"ads", "imaging", "media3"}
    assert match.parse_scopes("") == set()
    assert match.parse_scopes(None) == set()
    assert match.read_scopes(None) == set()
