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


def test_guard_refuses_another_branch_and_a_dirty_tree_but_not_a_merged_run_folder(repo):
    dream.guard(str(repo))
    _git("checkout", "-q", "-b", "loop/x", cwd=repo)
    with pytest.raises(dream.Refused, match="not the default branch main"):
        dream.guard(str(repo))
    _git("checkout", "-q", "main", cwd=repo)
    (repo / ".harness" / "knowledge" / "PROJECT.md").write_text("changed", encoding="utf-8")
    with pytest.raises(dream.Refused, match="uncommitted"):
        dream.guard(str(repo))
    _git("checkout", "-q", "--", ".", cwd=repo)
    (repo / ".harness" / "run").mkdir()  # merged with a DONE_PARTIAL branch: not a live run
    dream.guard(str(repo))


def test_guard_refuses_an_unconverted_store(tmp_path):
    _git("init", "-q", "-b", "main", str(tmp_path), cwd=tmp_path)
    (tmp_path / "f").write_text("x", encoding="utf-8")
    _git("add", "-A", cwd=tmp_path)
    _git("commit", "-q", "-m", "init", cwd=tmp_path)
    with pytest.raises(dream.Refused, match="not converted"):
        dream.guard(str(tmp_path))


def test_prepare_then_land_commits_only_the_store_and_moves_the_watermark(repo, tmp_path):
    projects = tmp_path / "projects"
    projects.mkdir()
    plan = dream.prepare(str(repo), projects=str(projects))
    assert plan["sessions"] == 0 and plan["batches"] == []
    assert os.path.isdir(plan["workdir"]) and "/.git/dream/" in plan["workdir"].replace("\\", "/")
    decisions = {"write": [{"folder": "episodes", "body": "Task, tried, failed, fixed.", "meta": {
        "id": "tip-flake", "kind": "episode", "tier": "repository", "status": "accepted",
        "summary": "A race made the Home tests flaky", "author": "dreaming",
        "when": {"paths": ["app/src/test/**"]}}}]}
    with open(plan["decisions"], "w", encoding="utf-8") as handle:
        json.dump(decisions, handle)
    result = dream.land(plan["workdir"])
    assert result["pushed"] and "1 entry written" in result["subject"]
    changed = subprocess.run(["git", "show", "--name-only", "--format=", "HEAD"], cwd=repo,
                             capture_output=True, text=True).stdout.split()
    assert changed and all(name.startswith(".harness/knowledge/") for name in changed)
    state = json.loads((repo / ".harness" / "knowledge" / "dreaming.json").read_text(encoding="utf-8"))
    assert state["passes"][-1]["written"] == 1
    assert subprocess.run(["git", "status", "--porcelain"], cwd=repo, capture_output=True,
                          text=True).stdout == ""


def test_land_refuses_when_head_moved_since_prepare(repo, tmp_path):
    projects = tmp_path / "projects"
    projects.mkdir()
    plan = dream.prepare(str(repo), projects=str(projects))
    _git("commit", "-q", "--allow-empty", "-m", "moved", cwd=repo)
    _git("push", "-q", cwd=repo)
    with pytest.raises(dream.Refused, match="HEAD moved"):
        dream.land(plan["workdir"])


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
