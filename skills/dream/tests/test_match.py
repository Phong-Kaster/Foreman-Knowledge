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


def _ranked(found):
    return [meta["id"] for _, meta, _ in found]


def test_a_narrow_glob_outranks_a_broad_one_whatever_its_id(tmp_path):
    # Measured 2026-12-02: for a *ViewModel.kt file, 24 organisation entries matched and every one was
    # untried, so the rank fell back to the id. The entry written for ViewModels ranked 19th, past the
    # 8 a Brief carries, behind entries that match every Kotlin file through **/*.kt.
    org = str(tmp_path / "org")
    for n in range(9):
        write(org, "code-style", f"a-broad-{n}", {"paths": ["**/*.kt"]}, tier="organisation")
    write(org, "architecture", "z-main-sources", {"paths": ["**/src/main/**/*.kt"]}, tier="organisation")
    write(org, "architecture", "zz-view-model", {"paths": ["**/*.kts", "**/*ViewModel.kt"]},
          tier="organisation")
    found = match.recall(str(tmp_path / "k"), org, paths=["app/src/main/java/x/CheckoutViewModel.kt"])
    assert _ranked(found)[:3] == ["zz-view-model", "z-main-sources", "a-broad-0"]
    assert len(found) == match.RECALL_LIMIT


def test_narrowness_counts_the_file_name_first_then_the_whole_glob():
    assert match.narrowness("**/*ViewModel.kt") == (12, 12)
    assert match.narrowness("**/src/main/**/*.kt") == (3, 10)
    assert match.narrowness("**/*.kt") == (3, 3)
    assert match.narrowness(r"**\ui\**\*.kt") == match.narrowness("**/ui/**/*.kt") == (3, 5)


def test_at_the_same_narrowness_an_entry_with_a_check_comes_after(tmp_path):
    # A check already fails the compile step on a broken line; the Brief's few places go first to the
    # lessons nothing else enforces.
    org = str(tmp_path / "org")
    write(org, "code-style", "a-checked", {"paths": ["**/*.kt"]}, tier="organisation", check="trailing_lambda")
    write(org, "code-style", "b-plain", {"paths": ["**/*.kt"]}, tier="organisation")
    write(org, "code-style", "c-checked-narrow", {"paths": ["**/*ViewModel.kt"]}, tier="organisation",
          check="kdoc_author")
    found = match.recall(str(tmp_path / "k"), org, paths=["app/x/HomeViewModel.kt"])
    assert _ranked(found) == ["c-checked-narrow", "b-plain", "a-checked"]


def test_an_error_match_and_this_repository_still_come_first(tmp_path):
    knowledge, org = str(tmp_path / "k"), str(tmp_path / "org")
    write(org, "architecture", "org-view-model", {"paths": ["**/*ViewModel.kt"]}, tier="organisation")
    write(knowledge, "lessons", "repo-broad", {"paths": ["**/*.kt"]})
    write(knowledge, "lessons", "repo-error", {"errors": ["boom"], "paths": ["**/*.kt"]})
    found = match.recall(knowledge, org, paths=["app/HomeViewModel.kt"], error="it went boom")
    assert _ranked(found) == ["repo-error", "repo-broad", "org-view-model"]


def test_on_the_real_entries_a_view_model_lesson_outranks_every_kotlin_wide_one():
    org = os.path.join(os.path.dirname(__file__), "..", "..", "..", "entries")
    found = match.recall(os.devnull, org, paths=["app/src/main/java/x/checkout/CheckoutViewModel.kt"],
                         limit=None, scopes=set())
    ids = _ranked(found)

    def globs(meta):
        return (meta.get("when") or {}).get("paths") or []

    narrow = [i for i, (_, meta, _) in enumerate(found) if "**/*ViewModel.kt" in globs(meta)]
    broad_only = [i for i, (_, meta, _) in enumerate(found) if globs(meta) and
                  all(g in ("**/*.kt", "**/*.kts") for g in globs(meta))]
    assert narrow and broad_only and max(narrow) < min(broad_only)
    assert ids.index("screen-state-mvvm-or-mvi") < match.RECALL_LIMIT
