"""digest.py and metrics.py over transcript lines copied verbatim from Kanso's sessions."""
import json
import os
import shutil
import subprocess

import digest
import metrics

FIXTURES = os.path.join(os.path.dirname(__file__), "fixtures")
KANSO = "D:\\Valve\\Personal\\Kanso"


def test_an_engine_session_with_a_subagent():
    result = digest.digest_session(os.path.join(FIXTURES, "engine", "3df0a5cb.jsonl"), KANSO, "Kanso")
    assert result["kind"] == "engine"
    assert result["branches"] == ["loop/kanso-curves-meitu"]
    assert result["human_turns"] == []
    keys = {cluster["key"]: cluster for cluster in result["errors"]}
    hook = next(c for k, c in keys.items() if "Android guard" in k)
    assert hook["key"].startswith("PreToolUse:Bash hook: Refused by Foreman's Android guard")
    assert hook["refusal"] is True
    when = next(c for k, c in keys.items() if "must be exhaustive" in k)
    assert when["agent"] == "a0379aff77f992869" and when["refusal"] is False
    assert result["files_written"] == [
        "app/src/main/java/com/phongkaster/kanso/ui/tool/component/toolpanel/editpanel/curvespanel/CurveGraph.kt"]
    assert result["knowledge_read"] == [".harness/knowledge/reference/constraints-verbatim.md"]
    assert result["subagents"] == [{"id": "a0379aff77f992869", "role": "loop-worker",
                                    "task": "T-004 slice 1 Lightness", "model": "sonnet",
                                    "tool_calls": 0, "errors": 1, "knowledge_read": 0}]


def test_an_interactive_session_keeps_the_human_and_drops_meta_turns():
    result = digest.digest_session(os.path.join(FIXTURES, "interactive", "83291237.jsonl"), KANSO, "Kanso")
    assert result["kind"] == "interactive"
    assert [turn["text"] for turn in result["human_turns"]] == ["what new feature are be added recently?"]


def test_the_cluster_key_masks_paths_and_numbers():
    assert digest.key_of("e: D:/a/b.kt:118:15 'when' expression must be exhaustive") == \
        "e: <path> 'when' expression must be exhaustive"


def test_a_digest_over_the_cap_is_shrunk_under_it():
    result = digest.digest_session(os.path.join(FIXTURES, "engine", "3df0a5cb.jsonl"), KANSO, "Kanso")
    result["human_turns"] = [{"uuid": str(i), "at": "", "text": "x" * 5000} for i in range(40)]
    assert digest.fit(result) <= digest.MAX_BYTES
    assert result["truncated"] is True


def _git(*args, cwd):
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True)


def test_folders_take_the_repository_and_its_deleted_worktrees_but_not_a_sibling_repository(tmp_path):
    parent = tmp_path / "Personal"
    repo, sibling = parent / "Kanso", parent / "Kanso-Other"
    for path in (repo, sibling):
        path.mkdir(parents=True)
        _git("init", "-q", cwd=path)
    projects = tmp_path / "projects"
    for cwd in (repo, parent / "Kanso-ab-p9-a", sibling):
        folder = projects / digest.encode(str(cwd))
        folder.mkdir(parents=True)
        (folder / "s.jsonl").write_text(json.dumps({"type": "user", "cwd": str(cwd)}) + "\n", encoding="utf-8")
    taken, refused = digest.find_folders(str(repo), str(projects))
    assert [os.path.basename(f) for f, _ in taken] == [digest.encode(str(repo)),
                                                       digest.encode(str(parent / "Kanso-ab-p9-a"))]
    assert [os.path.basename(f) for f, _ in refused] == [digest.encode(str(sibling))]


def test_selection_is_oldest_first_and_moves_the_watermark(tmp_path):
    folder = tmp_path / "f"
    folder.mkdir()
    for name, stamp in (("a", "2026-11-01T00:00:00.000Z"), ("b", "2026-11-03T00:00:00.000Z"),
                        ("c", "2026-11-02T00:00:00.000Z")):
        (folder / f"{name}.jsonl").write_text(json.dumps({"timestamp": stamp}, separators=(",", ":")) + "\n")
    chosen, available = digest.select([(str(folder), "")], since="2026-11-01T12", limit=1)
    assert available == 2
    assert [os.path.basename(path) for _, path in chosen] == ["c.jsonl"]


def test_merged_commits_come_from_the_default_branch_only(tmp_path):
    repo = tmp_path / "r"
    repo.mkdir()
    _git("init", "-q", "-b", "main", cwd=repo)
    env = dict(os.environ, GIT_AUTHOR_DATE="2026-11-06T07:00:00Z", GIT_COMMITTER_DATE="2026-11-06T07:00:00Z")
    for message in ("merged work",):
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty",
                        "-m", message], cwd=repo, check=True, env=env)
    _git("checkout", "-q", "-b", "loop/unmerged", cwd=repo)
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty",
                    "-m", "never merged"], cwd=repo, check=True, env=env)
    found = digest.merged_commits(str(repo), "2026-11-06T06:00:00Z", "2026-11-06T08:00:00Z", branch="main")
    assert [commit["subject"] for commit in found] == ["merged work"]


def test_first_attempt_rate_counts_a_fix_as_a_retry_but_not_a_redo_feature():
    def worker(task):
        return {"role": "loop-worker", "task": task}
    digests = [{"kind": "engine", "folder": "f", "branches": ["loop/x"], "subagents": [
        worker("T-001 slice 1: data"), worker("T-001 slice 2: ui"),
        worker("T-002 Redo pill button"),
        worker("T-003 wire screen"), worker("T-003 review fixes"),
        {"role": "loop-reviewer", "task": "T-003 fresh review"}]},
        {"kind": "interactive", "folder": "f", "branches": ["main"], "subagents": [worker("T-009 fix")]}]
    result = metrics.first_attempt_rate(digests)
    assert (result["tasks"], result["first_attempt"]) == (3, 2)
    assert result["retried"] == ["f:loop/x:T-003"]


def test_the_command_line_writes_an_index_and_one_file_per_session(tmp_path):
    repo = tmp_path / "Kanso"
    repo.mkdir()
    folder = tmp_path / "projects" / digest.encode(str(repo))
    shutil.copytree(os.path.join(FIXTURES, "engine"), folder)
    out = tmp_path / "out"
    index = digest.run(str(repo), str(out), since="", limit=20, projects=str(tmp_path / "projects"))
    assert index["digested"] == 1 and index["watermark"].startswith("2026-11-")
    assert (out / "3df0a5cb.json").exists() and (out / "index.json").exists()


def test_an_error_sample_that_carries_a_file_dump_is_cut():
    clusters = digest._cluster([(None, "Exit code N", "Exit code 1\n" + "PROJECT.md text " * 2000, "u")])
    assert len(clusters[0]["sample"]) == digest.SAMPLE_MAX


def test_a_worker_named_without_a_task_id_is_counted_by_its_brief():
    """The Tip calculator run: "Fix TipScreenTest failures" was T-003's second attempt."""
    digests = [{"kind": "engine", "folder": "f", "branches": ["loop/tip"], "subagents": [
        {"role": "loop-worker", "task": "T-002 Tip screen worker", "brief_task": "T-002", "attempt": 1},
        {"role": "loop-worker", "task": "Write TipScreenTest", "brief_task": "T-003", "attempt": 1},
        {"role": "loop-worker", "task": "Fix TipScreenTest failures", "brief_task": "T-003", "attempt": 2},
        {"role": "loop-worker", "task": "T-005 fix the fix button", "brief_task": "T-005", "attempt": 1},
        # "# WORKER BRIEF - T-004" with no attempt in it: the name decides, as before
        {"role": "loop-worker", "task": "T-004 fix Home-wait flake", "brief_task": "T-004"},
        {"role": "loop-worker", "task": "T-004 attempt 2 flake fix", "brief_task": "T-004"}]}]
    result = metrics.first_attempt_rate(digests)
    assert (result["tasks"], result["first_attempt"]) == (4, 2)
    assert result["retried"] == ["f:loop/tip:T-003", "f:loop/tip:T-004"]


def test_the_brief_header_names_the_task_and_the_attempt():
    found = digest.BRIEF.search("# WORKER BRIEF - T-003 (attempt 2 of 3, Capable tier)\n\nCompile check")
    assert found.groups() == ("T-003", "2")
    assert digest.BRIEF.search("# WORKER BRIEF - T-003\n\n## Compile check").groups() == ("T-003", None)


def test_the_entries_a_brief_recalled_are_kept_by_id():
    brief = ("# WORKER BRIEF - T-002\n\n## Constraints (binding, copied verbatim)\n\n- **Never** x\n\n"
             "## Recalled knowledge\n\n"
             "- `.harness/knowledge/lessons/kdoc-author-tag-on-every-function.md` — lesson — KDoc (matched: path a)\n"
             "- `.harness/org/entries/code-style/kotlin-no-trailing-lambda.md` — lesson — Kotlin (matched: path a)\n\n"
             "## Declared File Scope\n\n- `.harness/knowledge/lessons/not-recalled.md`\n")
    section = brief.split("## Recalled knowledge", 1)[1].split("\n## ", 1)[0]
    assert digest.RECALLED.findall(section) == ["kdoc-author-tag-on-every-function", "kotlin-no-trailing-lambda"]
