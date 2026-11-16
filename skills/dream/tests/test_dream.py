"""dream.py (guard, prepare, land), confidence.py and the recall cap, on throwaway git repositories."""
import json
import os
import subprocess

import pytest

import apply
import confidence
import dream
import entry
import match

ENV = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t",
           GIT_COMMITTER_EMAIL="t@t")
LESSON = {"id": "kdoc-author", "kind": "lesson", "tier": "repository", "status": "accepted",
          "summary": "KDoc carries @author", "author": "dreaming",
          "when": {"errors": ["without a KDoc carrying @author"], "paths": ["app/src/**/*.kt"]}}


def _git(*args, cwd):
    subprocess.run(["git", *args], cwd=cwd, check=True, env=ENV, capture_output=True)


@pytest.fixture
def repo(tmp_path):
    """A repository on main, with a converted store, pushed to a bare origin."""
    origin, work = tmp_path / "origin.git", tmp_path / "app"
    _git("init", "-q", "--bare", "-b", "main", str(origin), cwd=tmp_path)
    _git("init", "-q", "-b", "main", str(work), cwd=tmp_path)
    apply.apply(str(work / ".harness" / "knowledge"),
                {"write": [{"folder": "lessons", "meta": LESSON, "body": "**Never** skip it."}]})
    _git("add", "-A", cwd=work)
    _git("commit", "-q", "-m", "init", cwd=work)
    _git("remote", "add", "origin", str(origin), cwd=work)
    _git("push", "-q", "-u", "origin", "main", cwd=work)
    _git("remote", "set-head", "origin", "main", cwd=work)
    return work


@pytest.fixture(autouse=True)
def _no_github(monkeypatch):
    """No test calls the real `gh`: every pull request goes through this recorder."""
    calls = []

    def fake(cwd, *args):
        calls.append(args)
        if args[:2] == ("pr", "create"):
            return "https://github.com/o/app/pull/7", ""
        if args[:2] == ("pr", "list"):
            return "[]", ""
        return "", ""
    monkeypatch.setattr(dream, "_gh", fake)
    return calls


def _status(repo):
    return subprocess.run(["git", "status", "--porcelain"], cwd=repo, capture_output=True, text=True).stdout


def test_a_pass_starts_from_a_loop_branch_with_a_dirty_tree_and_leaves_it_alone(repo, tmp_path):
    _git("checkout", "-q", "-b", "loop/music", cwd=repo)
    (repo / "app.kt").write_text("work in progress", encoding="utf-8")
    projects = tmp_path / "projects"
    projects.mkdir()
    plan = dream.prepare(str(repo), projects=str(projects))
    assert plan["code_branch"] == "loop/music" and plan["branch"].startswith("dream/")
    assert plan["store"].startswith(plan["tree"]) and os.path.isdir(plan["tree"])
    assert "/.git/" not in plan["workdir"]  # Claude Code refuses an agent's write under .git/
    again = dream.prepare(str(repo), projects=str(projects))  # a pass that never landed leaves no tree
    assert not os.path.isdir(plan["tree"]) and os.path.isdir(again["tree"])
    assert dream._git(str(repo), "branch", "--show-current") == "loop/music"
    assert _status(repo) == "?? app.kt\n"


def test_guard_refuses_an_unconverted_store(tmp_path):
    _git("init", "-q", "-b", "main", str(tmp_path), cwd=tmp_path)
    (tmp_path / "f").write_text("x", encoding="utf-8")
    _git("add", "-A", cwd=tmp_path)
    _git("commit", "-q", "-m", "init", cwd=tmp_path)
    with pytest.raises(dream.Refused, match="not converted"):
        dream.guard(str(tmp_path))


EPISODE = {"id": "tip-flake", "kind": "episode", "tier": "repository", "status": "accepted",
           "summary": "A race made the Home tests flaky", "author": "dreaming",
           "when": {"paths": ["app/src/test/**"]}}


def _land(plan, decisions, **kwargs):
    with open(plan["decisions"], "w", encoding="utf-8") as handle:
        json.dump(decisions, handle)
    return dream.land(plan["workdir"], **kwargs)


def test_land_pushes_a_dream_branch_and_opens_a_pull_request_never_touching_main(repo, tmp_path, _no_github):
    projects = tmp_path / "projects"
    projects.mkdir()
    main_before = dream._git(str(repo), "rev-parse", "origin/main")
    plan = dream.prepare(str(repo), projects=str(projects))
    assert plan["sessions"] == 0 and plan["batches"] == []
    result = _land(plan, {"write": [{"folder": "episodes", "meta": EPISODE, "body": "Task, tried, failed, fixed.",
                                     "why": "The Home tests failed one run in five."}]})
    assert result["pr"] == "https://github.com/o/app/pull/7" and "1 entry written" in result["subject"]
    create = next(c for c in _no_github if c[:2] == ("pr", "create"))
    assert create[create.index("--base") + 1] == "main" and create[create.index("--head") + 1] == plan["branch"]
    dream._git(str(repo), "fetch", "-q", "origin")
    assert dream._git(str(repo), "rev-parse", "origin/main") == main_before
    changed = dream._git(str(repo), "show", "--name-only", "--format=", f"origin/{plan['branch']}").split()
    assert changed and all(name.startswith(".harness/knowledge/") for name in changed)
    body = open(result["body"], encoding="utf-8").read()
    assert "A race made the Home tests flaky" in body and "The Home tests failed one run in five." in body
    assert not os.path.isdir(plan["tree"]) and _status(repo) == ""


def test_a_second_pass_adds_to_the_open_pull_request_and_skips_what_was_proposed(repo, tmp_path, monkeypatch,
                                                                               _no_github):
    projects = tmp_path / "projects"
    projects.mkdir()
    first = dream.prepare(str(repo), projects=str(projects))
    _land(dict(first), {"write": [{"folder": "episodes", "meta": EPISODE, "body": "b"}]})
    dream._remember(str(repo), "2099-01-01T00:00:00")  # later than any commit the fixture makes
    open_pr = {"number": 7, "url": "https://github.com/o/app/pull/7", "branch": first["branch"]}
    monkeypatch.setattr(dream, "open_pull_request", lambda root: open_pr)
    second = dream.prepare(str(repo), projects=str(projects))
    assert second["branch"] == first["branch"] and second["since"] == "2099-01-01T00:00:00"
    assert os.path.isfile(os.path.join(second["store"], "episodes", "tip-flake.md"))  # built on the PR
    result = _land(second, {"write": [{"folder": "episodes", "meta": dict(EPISODE, summary="Still flaky"),
                                       "body": "b2"}]})
    assert result["pr"] == open_pr["url"] and ("pr", "comment", "7") == _no_github[-1][:3]


def test_a_pass_that_changes_nothing_opens_nothing_but_moves_on(repo, tmp_path, _no_github):
    projects = tmp_path / "projects"
    projects.mkdir()
    plan = dream.prepare(str(repo), projects=str(projects))
    result = _land(plan, {})
    assert result["pr"] is None and not any(c[:2] == ("pr", "create") for c in _no_github)
    assert not os.path.isdir(plan["tree"])


def test_an_edit_of_an_owner_rule_is_shown_first_with_its_difference(repo, tmp_path):
    store = repo / ".harness" / "knowledge"
    entry.write(str(store / "lessons" / "kdoc-author.md"), dict(LESSON, author="human"), "**Never** skip it.")
    _git("commit", "-q", "-am", "owner rule", cwd=repo)
    _git("push", "-q", cwd=repo)
    projects = tmp_path / "projects"
    projects.mkdir()
    plan = dream.prepare(str(repo), projects=str(projects))
    plan["language"] = "vi"
    with open(os.path.join(plan["workdir"], "plan.json"), "w", encoding="utf-8") as handle:
        json.dump(plan, handle)
    result = _land(plan, {"write": [{"folder": "lessons", "meta": LESSON, "body": "**Never** skip it, tests too.",
                                     "why": "Tests lacked it twice."}]})
    body = open(result["body"], encoding="utf-8").read()
    assert body.index("Thay đổi luật do bạn viết") < body.index("## Cách duyệt")
    assert "+**Never** skip it, tests too." in body and "-**Never** skip it." in body
    dream._git(str(repo), "fetch", "-q", "origin")
    shown = dream._git(str(repo), "show", f"origin/{plan['branch']}:.harness/knowledge/lessons/kdoc-author.md")
    assert '"author": "human"' in shown


def test_dreaming_sessions_are_not_digested(tmp_path):
    import digest
    folder = tmp_path / "p"
    folder.mkdir()
    line = '{"type":"user","timestamp":"2026-11-16T02:00:00Z","message":{"content":"%s"}}\n'
    # As a headless pass's file opens (verbatim shape, 2026-11-16): the marker at 28 KB, not in the first 8.
    queued = '{"type":"queue-operation","operation":"enqueue","timestamp":"2026-11-16T09:50:06.084Z","content":"/dream"}\n'
    padding = '{"type":"system","tools":"%s"}\n' % ("x" * 28_000)
    (folder / "a.jsonl").write_text(padding + line % "<command-name>/dream</command-name>", encoding="utf-8")
    (folder / "b.jsonl").write_text(queued + padding + line % "x", encoding="utf-8")
    (folder / "c.jsonl").write_text(line % "fix the race", encoding="utf-8")
    (folder / "d.jsonl").write_text(line % "explain /dreams in the README", encoding="utf-8")
    chosen, _ = digest.select([(str(folder), "")], since="2026-11-01")
    assert [os.path.basename(p) for _, p in chosen] == ["c.jsonl", "d.jsonl"]


def test_batches_skip_empty_sessions_and_split_by_size(tmp_path):
    rows = [{"session": s, "bytes": b, "error_clusters": e, "human_turns": 0, "subagents": 0}
            for s, b, e in [("a", 40_000, 1), ("empty", 100, 0), ("b", 30_000, 2), ("c", 10_000, 1)]]
    groups = dream.batches({"sessions": rows}, "d")
    assert [[os.path.basename(p) for p in g] for g in groups] == [["a.json"], ["b.json", "c.json"]]


def _digest(read=(), written=(), errors=()):
    return {"knowledge_read": list(read), "files_written": list(written),
            "errors": [{"key": e, "sample": e} for e in errors]}


def test_confidence_counts_use_help_and_proposes_retirement(tmp_path):
    store = str(tmp_path)
    apply.apply(store, {"write": [{"folder": "lessons", "meta": dict(
        LESSON, confidence={"used": 4, "helped": 1}), "body": "b"}]})
    digests = [_digest(written=["app/src/main/A.kt"]),                          # used, helped
               _digest(written=["app/src/main/B.kt"],
                       errors=["A.kt:3: [kdoc-author] fun without a KDoc carrying @author"]),  # used, failed
               _digest(written=["README.md"]),                                  # not used
               _digest(read=[".harness/knowledge/lessons/kdoc-author.md"])]     # used (read), helped
    result = confidence.score(store, digests, date="2026-11-16")
    assert result["confidence"] == [{"folder": "lessons", "id": "kdoc-author", "used": 3, "helped": 2,
                                     "date": "2026-11-16"}]
    assert result["retire_candidates"] == []  # 7 used, 3 helped: 43%
    digests = [_digest(written=["app/src/main/B.kt"], errors=["without a KDoc carrying @author"])] * 3
    assert confidence.score(store, digests)["retire_candidates"][0]["id"] == "kdoc-author"  # 7 used, 1 helped


def test_recall_ranks_an_error_match_first_and_caps_the_list(tmp_path):
    store = str(tmp_path)
    writes = [{"folder": "lessons", "body": "b", "meta": dict(
        LESSON, id=f"path-{n:02}", summary=f"s{n}", when={"paths": ["app/**"]})} for n in range(10)]
    writes.append({"folder": "lessons", "body": "b", "meta": dict(
        LESSON, id="zz-error", when={"errors": ["boom"], "paths": ["app/**"]})})
    apply.apply(store, {"write": writes})
    found = match.recall(store, paths=["app/A.kt"], error="it went boom")
    assert len(found) == match.RECALL_LIMIT and found[0][1]["id"] == "zz-error"
    assert len(match.recall(store, paths=["app/A.kt"], limit=None)) == 11


def test_update_knowledge_pulls_main_and_leaves_another_branch_alone(tmp_path):
    origin, work = tmp_path / "k.git", tmp_path / "k"
    _git("init", "-q", "--bare", "-b", "main", str(origin), cwd=tmp_path)
    _git("clone", "-q", str(origin), str(work), cwd=tmp_path)
    (work / "a").write_text("1", encoding="utf-8")
    _git("add", "-A", cwd=work)
    _git("commit", "-q", "-m", "a", cwd=work)
    _git("push", "-q", "origin", "HEAD:main", cwd=work)
    other = tmp_path / "other"
    _git("clone", "-q", str(origin), str(other), cwd=tmp_path)
    (other / "b").write_text("2", encoding="utf-8")
    _git("add", "-A", cwd=other)
    _git("commit", "-q", "-m", "b", cwd=other)
    _git("push", "-q", "origin", "HEAD:main", cwd=other)
    assert dream.update_knowledge(str(work)) == "" and (work / "b").exists()
    _git("checkout", "-q", "-b", "feat/x", cwd=work)
    assert "not main" in dream.update_knowledge(str(work))
