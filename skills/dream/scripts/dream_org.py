"""`/dream org`: the two script steps of the organisation pass (plan E, ADR-050).

The organisation pass reads no transcript. It reads what every repository's passes already produced —
the "For the organisation" part of each `dreaming/<date>.md` report newer than the last organisation
pass, and each repository's accepted entries (a generic rule can hide in a repository entry) — and
proposes changes to `entries/` here as one pull request. The owner merges or closes it. A report is
read by one organisation pass only (`org_read` in ~/.foreman/config.json).

    python -I dream_org.py prepare [--repo PATH ...]
        Guard this checkout (main, clean, not behind origin), gather the material into a work folder
        under `.git/dream-org/`, and print the plan as JSON. Repositories: those `dream.py prepare`
        recorded in ~/.foreman/config.json, plus any `--repo`.

    python -I dream_org.py land <workdir> [--no-push]
        Validate every entry in `decisions.json` (all or nothing; an organisation entry naming one
        repository's path, file:line or commit is refused), write them on a new branch
        `dream/org-<date>`, keep the report in `dreaming/<date>.md`, commit, push, open the pull
        request with `gh`, and record the reports read so the same candidates are not proposed
        again. The pull request is the review; nothing reaches `main` without the owner.

`decisions.json`:
    {"write":  [{"area": "code-style", "meta": {...tier: organisation...}, "body": "..."}],
     "retire": [{"area": "ui", "id": "...", "because": "..."}],
     "report": {"proposed_from": [...], "dropped": [{"entry": "...", "why": "..."}]}}
"""
import argparse
import datetime
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.realpath(__file__))
sys.path.insert(0, HERE)
import dream  # noqa: E402
import entry  # noqa: E402

KNOWLEDGE = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))  # this Foreman-Knowledge checkout
ORG_SECTION = re.compile(r"^## For the organisation.*?$(.*?)(?=^## |\Z)", re.M | re.S)
AREA = re.compile(r"^[a-z0-9][a-z0-9-]*$")


def config_path():
    return os.environ.get("FOREMAN_CONFIG") or os.path.join(os.path.expanduser("~"), ".foreman", "config.json")


def read_config():
    path = config_path()
    if not os.path.isfile(path):
        return {}
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def write_config(config):
    path = config_path()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        json.dump(config, handle, indent=2)
        handle.write("\n")


def register(repo_root):
    """Remember a repository that ran `/dream`, so `/dream org` reads it."""
    config = read_config()
    root = repo_root.replace("\\", "/")
    known = config.setdefault("repositories", [])
    if root not in known:
        known.append(root)
        write_config(config)


def guard(root=KNOWLEDGE):
    if dream._git(root, "branch", "--show-current") != "main":
        raise dream.Refused("Foreman-Knowledge is not on main. Run `git checkout main` there.")
    if dream._git(root, "status", "--porcelain", "--untracked-files=no"):
        raise dream.Refused("Foreman-Knowledge has uncommitted changes; commit or stash them first.")
    if dream._git(root, "remote", check=False):
        dream._git(root, "fetch", "-q", "origin", "main", check=False)
        behind = dream._git(root, "rev-list", "--count", "HEAD..origin/main", check=False)
        if behind and behind != "0":
            raise dream.Refused(f"Foreman-Knowledge main is {behind} commit(s) behind origin. "
                                "Run `git pull --ff-only` there.")
    return root


def gather(repo_root, seen):
    """One repository's candidates (report sections not read by an earlier organisation pass) and its
    accepted entries."""
    store = os.path.join(repo_root, dream.STORE)
    reports = []
    folder = os.path.join(store, "dreaming")
    if os.path.isdir(folder):
        for name in sorted(os.listdir(folder)):
            if name.endswith(".md") and _key(repo_root, name) not in seen:
                text = entry.read_text(os.path.join(folder, name))
                section = ORG_SECTION.search(text)
                if section and section.group(1).strip():
                    reports.append({"report": name, "candidates": section.group(1).strip()})
    entries = []
    for kind_folder in ("lessons", "episodes", "solutions"):
        path = os.path.join(store, kind_folder)
        if os.path.isdir(path):
            for _, meta, body in entry.load_all(path):
                if meta.get("status") == "accepted":
                    entries.append({"id": meta["id"], "kind": meta["kind"], "summary": meta["summary"],
                                    "when": meta.get("when"), "body": body.strip()[:600]})
    return {"repository": os.path.basename(repo_root), "root": repo_root.replace("\\", "/"),
            "reports": reports, "entries": entries}


def _key(repo_root, report):
    return f"{os.path.basename(repo_root.rstrip('/'))}/{report}"


def organisation_index(root=KNOWLEDGE):
    found = []
    for path, meta, _ in entry.load_all(os.path.join(root, "entries")):
        area = os.path.basename(os.path.dirname(path))
        found.append({"area": area, "id": meta["id"], "status": meta["status"], "summary": meta["summary"],
                      "scope": meta.get("scope") or []})
    return found


def prepare(extra_repos=(), root=KNOWLEDGE):
    guard(root)
    config = read_config()
    seen = set(config.get("org_read", []))
    repos = []
    for repo in list(config.get("repositories", [])) + list(extra_repos):
        repo = repo.replace("\\", "/")
        if repo not in repos and os.path.isdir(os.path.join(repo, dream.STORE)):
            repos.append(repo)
    stamp = dream._now().strftime("%Y%m%dT%H%M%S-%fZ")
    workdir = os.path.join(dream._git(root, "rev-parse", "--path-format=absolute", "--git-common-dir"),
                           "dream-org", stamp)
    os.makedirs(workdir)
    material = [gather(repo, seen) for repo in repos]
    with open(os.path.join(workdir, "material.json"), "w", encoding="utf-8", newline="\n") as handle:
        json.dump({"organisation": organisation_index(root), "repositories": material}, handle,
                  ensure_ascii=False, indent=1)
    plan = {"knowledge": root.replace("\\", "/"), "head": dream._git(root, "rev-parse", "HEAD"),
            "workdir": workdir.replace("\\", "/"),
            "reports": [_key(m["root"], r["report"]) for m in material for r in m["reports"]],
            "today": datetime.date.today().isoformat(),
            "repositories": [m["repository"] for m in material],
            "candidates": sum(len(m["reports"]) for m in material),
            "material": os.path.join(workdir, "material.json").replace("\\", "/"),
            "decisions": os.path.join(workdir, "decisions.json").replace("\\", "/"),
            "schema": os.path.join(root, "schema", "knowledge-entry.md").replace("\\", "/"),
            "steering": os.path.join(root, "DREAMING.md").replace("\\", "/")}
    with open(os.path.join(workdir, "plan.json"), "w", encoding="utf-8", newline="\n") as handle:
        json.dump(plan, handle, indent=1)
    return plan


def plan_writes(root, decisions):
    """[(path, meta, body, action)], every one validated; EntryError when any is not."""
    writes, problems = [], []
    for item in decisions.get("write", []):
        meta, body, area = item["meta"], item["body"], item.get("area", "")
        if not AREA.match(area):
            problems.append(f"{meta.get('id')}: area {area!r} must be kebab-case, e.g. code-style")
            continue
        if meta.get("tier") != "organisation":
            problems.append(f"{meta.get('id')}: only organisation entries are written here")
        path = os.path.join(root, "entries", area, f"{meta.get('id', '?')}.md")
        problems += [f"{meta.get('id')}: {p}" for p in entry.validate(meta, body)]
        meta = entry.keep_owner(path, meta)
        writes.append((path, meta, body, "updated" if os.path.exists(path) else "added"))
    for item in decisions.get("retire", []):
        path = os.path.join(root, "entries", item.get("area", ""), f"{item['id']}.md")
        if not os.path.isfile(path):
            problems.append(f"{item['id']}: cannot retire, no such entry in entries/{item.get('area')}/")
            continue
        meta, body = entry.load(path)
        writes.append((path, dict(meta, status="retired", retired_because=item["because"],
                                  author="dreaming"), body, "retired"))
    if problems:
        raise entry.EntryError("nothing written:\n  " + "\n  ".join(problems))
    return writes


def report_text(writes, decisions, plan):
    lines = [f"Organisation Dreaming Pass — {plan['today']}", "=" * 40, "",
             f"Read: {', '.join(plan['repositories']) or 'no repository'}; "
             f"reports: {', '.join(plan['reports']) or 'none new'}.", ""]
    for action in ("added", "updated", "retired"):
        done = [(path, meta) for path, meta, _, act in writes if act == action]
        if done:
            lines.append(f"## {action.capitalize()} ({len(done)})")
            lines.append("")
            for path, meta in done:
                area = os.path.basename(os.path.dirname(path))
                why = meta.get("retired_because") if action == "retired" else meta["summary"]
                lines.append(f"- `entries/{area}/{meta['id']}.md` — {why}")
            lines.append("")
    extra = decisions.get("report", {})
    for key, title in (("proposed_from", "## Where each came from"), ("dropped", "## Dropped")):
        if extra.get(key):
            lines += [title, ""]
            for item in extra[key]:
                text = item if isinstance(item, str) else f"{item.get('entry')}: {item.get('why') or item.get('from')}"
                lines.append(f"- {text}")
            lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def land(workdir, push=True):
    with open(os.path.join(workdir, "plan.json"), encoding="utf-8") as handle:
        plan = json.load(handle)
    root = plan["knowledge"]
    guard(root)
    if dream._git(root, "rev-parse", "HEAD") != plan["head"]:
        raise dream.Refused("Foreman-Knowledge main moved since `prepare`; run `prepare` again.")
    with open(os.path.join(workdir, "decisions.json"), encoding="utf-8") as handle:
        decisions = json.load(handle)
    try:
        writes = plan_writes(root, decisions)
    except entry.EntryError as error:
        raise dream.Refused(f"refused, nothing was written:\n{error}")
    if not writes:
        _mark_read(plan)
        return {"pr": None, "report": "Nothing to propose; these reports will not be read again: "
                                      + (", ".join(plan["reports"]) or "none") + "."}
    branch = f"dream/org-{plan['today']}"
    if dream._git(root, "rev-parse", "--verify", "-q", branch, check=False):
        branch += "-" + dream._now().strftime("%H%M%S")
    dream._git(root, "checkout", "-q", "-b", branch)
    try:
        for path, meta, body, _ in writes:
            entry.write(path, meta, body)
        text = report_text(writes, decisions, plan)
        os.makedirs(os.path.join(root, "dreaming"), exist_ok=True)
        with open(os.path.join(root, "dreaming", f"{plan['today']}.md"), "w", encoding="utf-8",
                  newline="\n") as handle:
            handle.write(text)
        dream._git(root, "add", "--", "entries", "dreaming")
        subject = f"feat(dream): propose {len(writes)} organisation change(s) from {plan['today']}'s pass"
        message_path = os.path.join(workdir, "commit-message.txt")
        with open(message_path, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(subject + "\n\n" + text)
        dream._git(root, "commit", "-q", "-F", message_path)
        pr = None
        if push and dream._git(root, "remote", check=False):
            dream._git(root, "push", "-q", "-u", "origin", branch)
            out = subprocess.run(["gh", "pr", "create", "--base", "main", "--head", branch, "--title",
                                  subject, "--body-file", message_path], cwd=root, capture_output=True,
                                 text=True, encoding="utf-8", errors="replace")
            pr = out.stdout.strip() or f"(gh pr create failed: {out.stderr.strip()})"
    finally:
        dream._git(root, "checkout", "-q", "main", check=False)
    _mark_read(plan)
    return {"pr": pr, "branch": branch, "report": text}


def _mark_read(plan):
    """The reports this pass read are not proposed again, whether the owner merges the pull request or
    closes it: closing is the owner's no."""
    config = read_config()
    config["org_read"] = sorted(set(config.get("org_read", [])) | set(plan["reports"]))
    write_config(config)


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)
    one = commands.add_parser("prepare")
    one.add_argument("--repo", action="append", default=[])
    two = commands.add_parser("land")
    two.add_argument("workdir")
    two.add_argument("--no-push", action="store_true")
    args = parser.parse_args(argv[1:])
    try:
        if args.command == "prepare":
            note = dream.update_knowledge()
            if note:
                raise dream.Refused(note + " The organisation pass writes a branch from main.")
            print(json.dumps(prepare(args.repo), indent=1))
        else:
            result = land(args.workdir, push=not args.no_push)
            if result.get("pr"):
                print(f"Pull request: {result['pr']}")
            print(result["report"])
    except dream.Refused as reason:
        print(f"Refused: {reason}")
        return 1
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv))
