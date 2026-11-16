"""`/dream`: the two steps of one repository Dreaming Pass that a script owns (plan D, ADR-050).

The steps in between — the session analysts and the orchestrator's judgement — need a model and are
driven by `skills/dream/SKILL.md`. Everything that can be checked or counted is done here.

    python -I dream.py prepare <repo> [--limit 20] [--days 7]
        Guard (on the default branch — so no Foreman run in this checkout —, nothing uncommitted in
        tracked files, not behind the remote, the store converted to entries), select the sessions newer than
        the watermark in `.harness/knowledge/dreaming.json` (first pass: since the last report a pass
        by hand committed, else the last 7 days), digest them,
        measure the first-attempt rate, count confidence, and split the digests into analyst batches.
        Everything goes to a work folder under `.git/dream/`, outside the working tree; the plan is
        printed as JSON and kept as `plan.json` there.

    python -I dream.py land <workdir> [--no-push]
        Apply the orchestrator's `decisions.json` through apply.py (all or nothing), advance the
        watermark, commit only `.harness/knowledge/` with the report as the body, and push the default
        branch. A pass that learned nothing still lands, so the watermark moves.

Exit 0 on success, 1 when refused (the reason is printed), 2 on a usage error.
"""
import argparse
import datetime
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.realpath(__file__))  # through the ~/.claude/skills/dream junction
sys.path.insert(0, HERE)
import apply as applier  # noqa: E402
import confidence  # noqa: E402
import digest  # noqa: E402
import entry  # noqa: E402
import metrics  # noqa: E402

STORE = os.path.join(".harness", "knowledge")
STATE = "dreaming.json"
BATCH_BYTES = 60_000  # what one Sonnet analyst reads comfortably: two to six digests


class Refused(Exception):
    pass


def _git(repo, *args, check=True):
    out = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True, encoding="utf-8",
                         errors="replace", timeout=120)
    if check and out.returncode != 0:
        raise Refused(f"git {' '.join(args)} failed: {out.stderr.strip() or out.stdout.strip()}")
    return out.stdout.strip()


def _now():
    return datetime.datetime.now(datetime.timezone.utc)


KNOWLEDGE = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))  # the Foreman-Knowledge checkout


def update_knowledge(root=KNOWLEDGE):
    """Pull Foreman-Knowledge's main before a pass, so it runs the latest scripts and prompts.

    The skill used to ask the model to resolve the ~/.claude/skills/dream link and pull itself; two
    passes on 2026-11-16 failed at that step (`pwd -P` gave /d/Valve/…, a junction path is no git
    repository). The script knows its real path. Another branch checked out (someone developing
    Dreaming) is left alone, with a note."""
    branch = _git(root, "branch", "--show-current", check=False)
    if branch != "main":
        return f"Foreman-Knowledge is on {branch or 'a detached HEAD'}, not main: not pulled."
    if _git(root, "remote", check=False):
        out = subprocess.run(["git", "-C", root, "pull", "-q", "--ff-only"], capture_output=True,
                             text=True, encoding="utf-8", errors="replace", timeout=120)
        if out.returncode != 0:
            raise Refused(f"could not update Foreman-Knowledge ({root}): {out.stderr.strip()}")
    return ""


def guard(repo):
    """The checkout a pass may land on, or Refused with the reason. Returns (root, default branch)."""
    root = _git(repo, "rev-parse", "--show-toplevel")
    default = digest.default_branch(root).split("/", 1)[-1]
    branch = _git(root, "branch", "--show-current")
    if not default or branch != default:
        raise Refused(f"on {branch or 'a detached HEAD'}, not the default branch {default or '?'}: "
                      f"a pass lands on the default branch (ADR-050). Run `git checkout {default}`.")
    # A Foreman run works on its Loop Branch, so being on the default branch already means no run is
    # live in this checkout. `.harness/run/` is no sign of one: a branch merged before its Cleanup
    # Commit (DONE_PARTIAL) brings it to the default branch (Foreman-Proving-Ground PR #2).
    dirty = _git(root, "status", "--porcelain", "--untracked-files=no")
    store_untracked = _git(root, "status", "--porcelain", "--", STORE.replace(os.sep, "/"))
    if dirty or store_untracked:
        raise Refused("uncommitted changes:\n" + (dirty or store_untracked) +
                      "\nCommit or stash them first; a pass commits only its own work.")
    if _git(root, "remote", check=False):
        _git(root, "fetch", "-q", "origin", default, check=False)
        behind = _git(root, "rev-list", "--count", f"HEAD..origin/{default}", check=False)
        if behind and behind != "0":
            raise Refused(f"{default} is {behind} commit(s) behind origin. Run `git pull --ff-only`.")
    store = os.path.join(root, STORE)
    if not any(os.path.isdir(os.path.join(store, f)) for f in ("lessons", "episodes", "solutions")):
        raise Refused(f"{STORE} is not converted to entries yet. Run once:\n"
                      f"  python -I {os.path.join(HERE, 'convert.py')} {store}")
    return root, default


def read_state(store):
    path = os.path.join(store, STATE)
    if not os.path.isfile(path):
        return {"watermark": "", "passes": []}
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def _last_pass(root):
    """When the last pass landed, for a store dreamed before dreaming.json existed (a pass by hand):
    the commit time of the newest report, in UTC. Empty when there is none."""
    epoch = _git(root, "log", "-1", "--format=%ct", "--", STORE.replace(os.sep, "/") + "/dreaming",
                 check=False)
    if not epoch.isdigit():
        return ""
    return datetime.datetime.fromtimestamp(int(epoch), datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")


def batches(index, digest_dir, limit_bytes=BATCH_BYTES):
    """Digest files grouped for the analysts, oldest first; a session with nothing in it is skipped."""
    groups, current, size = [], [], 0
    for row in index["sessions"]:
        if not (row["error_clusters"] or row["human_turns"] or row["subagents"]):
            continue
        path = os.path.join(digest_dir, row["session"] + ".json").replace("\\", "/")
        if current and size + row["bytes"] > limit_bytes:
            groups.append(current)
            current, size = [], 0
        current.append(path)
        size += row["bytes"]
    if current:
        groups.append(current)
    return groups


def prepare(repo, limit=20, days=7, projects=None):
    root, default = guard(repo)
    store = os.path.join(root, STORE)
    state = read_state(store)
    since = state.get("watermark") or _last_pass(root) or         (_now() - datetime.timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%S")
    stamp = _now().strftime("%Y%m%dT%H%M%S-%fZ")
    common = _git(root, "rev-parse", "--path-format=absolute", "--git-common-dir")
    workdir = os.path.join(common, "dream", stamp)
    digest_dir = os.path.join(workdir, "digests")
    index = digest.run(root, digest_dir, since, limit, projects)
    digests = confidence.load_digests(digest_dir)
    rate = metrics.first_attempt_rate(digests)
    scored = confidence.score(store, digests)
    with open(os.path.join(workdir, "confidence.json"), "w", encoding="utf-8", newline="\n") as handle:
        json.dump(scored, handle, indent=1)
    knowledge = KNOWLEDGE
    import dream_org  # noqa: E402  (imports this module)
    dream_org.register(root)
    plan = {
        "repo": root.replace("\\", "/"), "repository": os.path.basename(root), "default_branch": default,
        "head": _git(root, "rev-parse", "HEAD"), "workdir": workdir.replace("\\", "/"),
        "store": store.replace("\\", "/"), "since": since, "watermark": index["watermark"],
        "sessions": index["digested"], "available": index["available"],
        "steering": os.path.join(knowledge, "DREAMING.md").replace("\\", "/"),
        "analyst_prompt": os.path.join(HERE, "..", "prompts", "session-analyst.md").replace("\\", "/"),
        "orchestrator_prompt": os.path.join(HERE, "..", "prompts", "orchestrator.md").replace("\\", "/"),
        "batches": batches(index, digest_dir),
        "metrics": rate, "confidence": os.path.join(workdir, "confidence.json").replace("\\", "/"),
        "retire_candidates": scored["retire_candidates"],
        "decisions": os.path.join(workdir, "decisions.json").replace("\\", "/"),
    }
    with open(os.path.join(workdir, "plan.json"), "w", encoding="utf-8", newline="\n") as handle:
        json.dump(plan, handle, indent=1)
    return plan


def _rate_line(rate):
    if rate.get("rate") is None:
        return "First-attempt rate: no Foreman task in these sessions."
    return (f"First-attempt rate: {rate['rate']:.1%} ({rate['first_attempt']} of {rate['tasks']} tasks"
            + (f"; second attempts: {', '.join(r.rsplit(':', 2)[-2] + ' ' + r.rsplit(':', 1)[-1] for r in rate['retried'])}"
               if rate["retried"] else "") + ").")


def land(workdir, push=True):
    with open(os.path.join(workdir, "plan.json"), encoding="utf-8") as handle:
        plan = json.load(handle)
    root = plan["repo"]
    root_now, default = guard(root)
    if _git(root_now, "rev-parse", "HEAD") != plan["head"]:
        raise Refused("HEAD moved since `prepare`; run `prepare` again so the pass judges what is there now.")
    decisions_path = os.path.join(workdir, "decisions.json")
    decisions = {}
    if os.path.isfile(decisions_path):
        with open(decisions_path, encoding="utf-8") as handle:
            decisions = json.load(handle)
    elif plan["sessions"]:
        raise Refused(f"no decisions.json in {workdir}: the orchestrator has not judged this pass yet.")
    store = plan["store"]
    decisions.setdefault("report", {})["first_attempt"] = plan["metrics"]
    try:
        report = applier.apply(store, decisions, plan["repository"])
    except entry.EntryError as error:
        raise Refused(f"apply.py refused the decisions, nothing was written:\n{error}")
    state = read_state(store)
    state["watermark"] = plan["watermark"] or state.get("watermark", "")
    state.setdefault("passes", []).append({
        "date": _now().strftime("%Y-%m-%d"), "since": plan["since"], "watermark": state["watermark"],
        "sessions": plan["sessions"], "written": len(decisions.get("write", [])),
        "retired": len(decisions.get("retire", [])), "first_attempt": plan["metrics"].get("rate"),
        "tasks": plan["metrics"].get("tasks")})
    with open(os.path.join(store, STATE), "w", encoding="utf-8", newline="\n") as handle:
        json.dump(state, handle, indent=1)
        handle.write("\n")
    written = len(decisions.get("write", []))
    subject = (f"chore(dream): learn from {plan['sessions']} session(s), "
               f"{written} entr{'y' if written == 1 else 'ies'} written")
    message = subject + "\n\n" + _rate_line(plan["metrics"]) + "\n\n" + report.strip() + "\n"
    _git(root, "add", "--", STORE.replace(os.sep, "/"))
    message_path = os.path.join(workdir, "commit-message.txt")
    with open(message_path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(message)
    _git(root, "commit", "-q", "-F", message_path)
    sha = _git(root, "rev-parse", "--short", "HEAD")
    pushed = False
    if push and _git(root, "remote", check=False):
        _git(root, "push", "-q", "origin", default)
        pushed = True
    return {"commit": sha, "pushed": pushed, "subject": subject, "report": report,
            "rate": _rate_line(plan["metrics"])}


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)
    one = commands.add_parser("prepare")
    one.add_argument("repo")
    one.add_argument("--limit", type=int, default=20)
    one.add_argument("--days", type=int, default=7)
    one.add_argument("--projects")
    two = commands.add_parser("land")
    two.add_argument("workdir")
    two.add_argument("--no-push", action="store_true")
    args = parser.parse_args(argv[1:])
    try:
        if args.command == "prepare":
            note = update_knowledge()
            if note:
                print(note, file=sys.stderr)
            print(json.dumps(prepare(args.repo, args.limit, args.days, args.projects), indent=1))
        else:
            result = land(args.workdir, push=not args.no_push)
            print(f"{result['commit']} {result['subject']}" + (" (pushed)" if result["pushed"] else ""))
            print(result["rate"])
            print(result["report"])
    except Refused as reason:
        print(f"Refused: {reason}")
        return 1
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv))
