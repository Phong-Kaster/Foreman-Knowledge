"""dream_org.py: gather from the repositories, validate all or nothing, branch and commit, never main."""
import json
import os
import subprocess

import pytest

import apply
import dream
import dream_org
import entry

ENV = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t",
           GIT_COMMITTER_EMAIL="t@t")
ORG = {"id": "java-calls-positional", "kind": "lesson", "tier": "organisation", "status": "accepted",
       "summary": "Java methods take positional arguments", "author": "dreaming",
       "when": {"errors": ["Named arguments are prohibited for non-Kotlin functions"]}}
REPORT = """Dreaming Pass — app
====================

## Written to app (true only here)

## For the organisation (candidates for /dream org — not written anywhere yet)

- Java methods take positional arguments (1 repository)

## For Foreman (about the loop, not about the code)

- something about the loop
"""


def _git(*args, cwd):
    subprocess.run(["git", *args], cwd=cwd, check=True, env=ENV, capture_output=True)


@pytest.fixture
def knowledge(tmp_path):
    root = tmp_path / "Foreman-Knowledge"
    _git("init", "-q", "-b", "main", str(root), cwd=tmp_path)
    (root / "entries" / "code-style").mkdir(parents=True)
    (root / "README.md").write_text("k", encoding="utf-8")
    _git("add", "-A", cwd=root)
    _git("commit", "-q", "-m", "init", cwd=root)
    return root


@pytest.fixture
def consumer(tmp_path):
    store = tmp_path / "app" / ".harness" / "knowledge"
    apply.apply(str(store), {"write": [{"folder": "lessons", "body": "b", "meta": {
        "id": "local", "kind": "lesson", "tier": "repository", "status": "accepted",
        "summary": "a local rule", "author": "dreaming", "when": {"paths": ["app/**"]}}}]}, date="2026-11-13")
    (store / "dreaming" / "2026-11-13.md").write_text(REPORT, encoding="utf-8")
    return tmp_path / "app"


def test_prepare_reads_each_report_once(knowledge, consumer):
    dream_org.register(str(consumer))
    plan = dream_org.prepare(root=str(knowledge))
    material = json.loads(open(plan["material"], encoding="utf-8").read())
    repo = material["repositories"][0]
    assert repo["reports"][0]["candidates"].startswith("- Java methods take positional")
    assert "something about the loop" not in repo["reports"][0]["candidates"]
    assert [e["id"] for e in repo["entries"]] == ["local"]
    with open(plan["decisions"], "w", encoding="utf-8") as handle:
        json.dump({"write": []}, handle)
    dream_org.land(plan["workdir"], push=False)
    again = json.loads(open(dream_org.prepare(root=str(knowledge))["material"], encoding="utf-8").read())
    assert again["repositories"][0]["reports"] == []


def test_land_writes_on_a_branch_and_leaves_main_alone(knowledge, consumer):
    plan = dream_org.prepare([str(consumer)], root=str(knowledge))
    with open(plan["decisions"], "w", encoding="utf-8") as handle:
        json.dump({"write": [{"area": "code-style", "meta": ORG, "body": "**Never** name them."}]}, handle)
    result = dream_org.land(plan["workdir"], push=False)
    assert result["branch"].startswith("dream/org-")
    assert dream._git(str(knowledge), "branch", "--show-current") == "main"
    assert not (knowledge / "entries" / "code-style" / "java-calls-positional.md").exists()
    files = dream._git(str(knowledge), "show", "--name-only", "--format=", result["branch"]).split()
    assert "entries/code-style/java-calls-positional.md" in files
    assert any(name.startswith("dreaming/") for name in files)


def test_an_entry_naming_one_repository_is_refused_and_nothing_is_written(knowledge, consumer):
    plan = dream_org.prepare([str(consumer)], root=str(knowledge))
    local = dict(ORG, id="leaky", cites=["app/src/main/java/com/x/A.kt:3"])
    with open(plan["decisions"], "w", encoding="utf-8") as handle:
        json.dump({"write": [{"area": "code-style", "meta": ORG, "body": "b"},
                             {"area": "code-style", "meta": local, "body": "b"}]}, handle)
    with pytest.raises(dream.Refused, match="nothing was written"):
        dream_org.land(plan["workdir"], push=False)
    assert dream._git(str(knowledge), "branch", "--list", "dream/*") == ""


def test_a_second_pass_the_same_day_keeps_the_first_report(tmp_path):
    apply.apply(str(tmp_path), {}, date="2026-11-16")
    apply.apply(str(tmp_path), {}, date="2026-11-16")
    assert sorted(os.listdir(tmp_path / "dreaming")) == ["2026-11-16-2.md", "2026-11-16.md"]


def test_an_organisation_edit_keeps_the_owner_as_author(knowledge, consumer):
    path = knowledge / "entries" / "code-style" / "java-calls-positional.md"
    entry.write(str(path), dict(ORG, author="human"), "**Never** name them.")
    _git("add", "-A", cwd=knowledge)
    _git("commit", "-q", "-m", "owner rule", cwd=knowledge)
    plan = dream_org.prepare([str(consumer)], root=str(knowledge))
    with open(plan["decisions"], "w", encoding="utf-8") as handle:
        json.dump({"write": [{"area": "code-style", "meta": ORG, "body": "**Never** name them; also DSLs."}]}, handle)
    branch = dream_org.land(plan["workdir"], push=False)["branch"]
    text = dream._git(str(knowledge), "show", f"{branch}:entries/code-style/java-calls-positional.md")
    assert '"author": "human"' in text and "also DSLs" in text


def test_an_organisation_edit_keeps_the_scope_unless_it_names_one(knowledge, consumer):
    # The pass is shown each entry's summary, not its frontmatter; an edit must not send a scoped
    # entry back to every repository (Foreman ADR-058).
    path = knowledge / "entries" / "code-style" / "java-calls-positional.md"
    entry.write(str(path), dict(ORG, scope=["ads"]), "**Never** name them.")
    _git("add", "-A", cwd=knowledge)
    _git("commit", "-q", "-m", "scoped rule", cwd=knowledge)
    plan = dream_org.prepare([str(consumer)], root=str(knowledge))
    assert [e["scope"] for e in dream_org.organisation_index(str(knowledge))] == [["ads"]]
    with open(plan["decisions"], "w", encoding="utf-8") as handle:
        json.dump({"write": [{"area": "code-style", "meta": ORG, "body": "**Never** name them; also DSLs."}]}, handle)
    branch = dream_org.land(plan["workdir"], push=False)["branch"]
    meta, body = entry.parse(dream._git(str(knowledge), "show", f"{branch}:entries/code-style/java-calls-positional.md"))
    assert meta["scope"] == ["ads"] and "also DSLs" in body
    assert entry.keep_owner(str(path), dict(ORG, scope=["media3"]))["scope"] == ["media3"]
