"""`/dream`: the two steps of one repository Dreaming Pass that a script owns (plan D, ADR-050, ADR-054).

The steps in between — the session analysts and the orchestrator's judgement — need a model and are
driven by `skills/dream/SKILL.md`. Everything that can be checked or counted is done here.

A pass never writes to the checkout it was started from, nor to the default branch. It works in a
worktree of its own, based on the open Dreaming pull request when there is one (the new pass is added to
it) or else on the remote default branch, and it ends by pushing that branch and opening (or adding to)
the pull request. A repository with no remote is based on its default branch, or on the checked-out
branch when that one is ahead by knowledge alone; there the pass ends on a local `dream/…` branch.
The owner reviews the knowledge on its own, apart from the run's code (ADR-054). So a pass can run from
anywhere: from a Loop Branch at the end of a run, or from a dirty working tree.

    python -I dream.py prepare <repo> [--limit 20] [--days 7]
        Find the base (the open Dreaming pull request's branch, else origin's default branch; with no
        remote, `_local_start`), check out a worktree of it under
        `~/.foreman/dream/<repository>/<stamp>/tree`, select the sessions newer than the
        watermark (the base's `.harness/knowledge/dreaming.json`, or what this machine already
        proposed, whichever is later; first pass: since the last report a pass committed, else the last
        7 days), digest them, measure the first-attempt rate, count confidence, and split the digests
        into analyst batches. The plan is printed as JSON and kept as `plan.json` in the work folder.

    python -I dream.py land <workdir> [--no-push]
        Apply the orchestrator's `decisions.json` through apply.py (all or nothing) in the worktree,
        advance the watermark, commit only `.harness/knowledge/`, push the branch and open the pull
        request with `gh` (its body: pr_body.py), or comment the new pass on the open one. A pass that
        changes nothing opens nothing; either way the sessions it read are not proposed again.

Exit 0 on success, 1 when refused (the reason is printed), 2 on a usage error.
"""
import argparse
import datetime
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.realpath(__file__))  # through the ~/.claude/skills/dream junction
sys.path.insert(0, HERE)
import apply as applier  # noqa: E402
import confidence  # noqa: E402
import digest  # noqa: E402
import entry  # noqa: E402
import metrics  # noqa: E402
import pr_body  # noqa: E402

STORE = os.path.join(".harness", "knowledge")
STATE = "dreaming.json"
PROPOSED = "proposed.json"  # in <git-common-dir>/dream/: this machine's record of sessions already proposed
BATCH_BYTES = 60_000  # what one Sonnet analyst reads comfortably: two to six digests
BRANCH_PREFIX = "dream/"


class Refused(Exception):
    pass


def _git(repo, *args, check=True):
    out = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True, encoding="utf-8",
                         errors="replace", timeout=120)
    if check and out.returncode != 0:
        raise Refused(f"git {' '.join(args)} failed: {out.stderr.strip() or out.stdout.strip()}")
    return out.stdout.strip()


def _gh(cwd, *args):
    """(stdout, error) of a `gh` call; stdout is None when it failed or gh is missing."""
    try:
        out = subprocess.run(["gh", *args], cwd=cwd, capture_output=True, text=True, encoding="utf-8",
                             errors="replace", timeout=180)
    except (OSError, subprocess.SubprocessError) as error:
        return None, str(error)
    return (out.stdout.strip() if out.returncode == 0 else None), out.stderr.strip()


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


def language():
    """The language the pull request is written in: `language` in ~/.foreman/config.json, else English."""
    import dream_org  # noqa: E402  (imports this module)
    return dream_org.read_config().get("language") or "en"


def open_pull_request(root):
    """This repository's open Dreaming pull request, {number, url, branch}, or None.

    A second pass before the owner merged the first adds to it, so the owner never reviews two requests
    that both rewrite PROJECT.md and dreaming.json."""
    out, _ = _gh(root, "pr", "list", "--state", "open", "--json", "number,url,headRefName", "--limit", "100")
    if not out:
        return None
    for pr in json.loads(out):
        if pr.get("headRefName", "").startswith(BRANCH_PREFIX) and not pr["headRefName"].startswith("dream/org-"):
            return {"number": pr["number"], "url": pr["url"], "branch": pr["headRefName"]}
    return None


def _converted(root, ref):
    folders = _git(root, "ls-tree", "-d", "--name-only", ref, STORE.replace(os.sep, "/") + "/", check=False)
    return any(line.rsplit("/", 1)[-1] in ("lessons", "episodes", "solutions", "topics") for line in folders.split("\n"))


def _commits(root, old, new, *paths):
    return int(_git(root, "rev-list", "--count", "--full-history", f"{old}..{new}", "--", *paths))


def _local_start(root, default):
    here = _git(root, "branch", "--show-current", check=False)
    store = STORE.replace(os.sep, "/")
    if not here or not _git(root, "rev-parse", "--verify", "-q", "HEAD", check=False) \
            or not _git(root, "diff", "--name-only", default, "HEAD", "--", store):
        return default, ""
    learned = _commits(root, default, "HEAD", store)
    if not learned:
        return default, ""
    if _commits(root, default, "HEAD", f":(exclude){store}"):
        return default, (
            f"{here} holds {learned} commit(s) under {store} that {default} lacks, beside commits that change other "
            f"files. This pass starts from {default}, so the code stays out of it, and it does not see that knowledge: "
            f"it may propose some of it again, and merging {here} later may conflict in {store}. To have it seen, "
            f"merge {here} into {default} before running /dream.")
    if _commits(root, "HEAD", default, store):
        raise Refused(
            f"{here} and {default} have both changed {store} since they parted: {here} has "
            f"{_commits(root, default, 'HEAD')} commit(s) {default} lacks, {default} has "
            f"{_commits(root, 'HEAD', default)} commit(s) {here} lacks. A pass started from either would miss "
            f"what the other learned. Bring {default} into {here}:\n"
            f'  git -C "{root}" merge {default}\n'
            "If PROJECT.md conflicts, settle the entries first, then regenerate it and commit:\n"
            f'  python -I "{os.path.join(HERE, "project.py")}" generate "{root}/{store}" --discard-hand-edits\n'
            "Then run /dream again. No session was read.")
    return here, ""


def guard(repo):
    """Where a pass starts from, or Refused with the reason: (root, default branch, base commit, open pull
    request or None, the branch a person merges the pass into, a note for the person or "")."""
    root = _git(repo, "rev-parse", "--show-toplevel")
    default = digest.default_branch(root).split("/", 1)[-1]
    if not default:
        raise Refused("cannot tell this repository's default branch: no origin/HEAD, no main, no master.")
    pr, target, note = None, default, ""
    if _git(root, "remote", check=False):
        _git(root, "fetch", "-q", "origin", default)
        pr = open_pull_request(root)
        if pr:
            _git(root, "fetch", "-q", "origin", pr["branch"])
        base = _git(root, "rev-parse", f"origin/{pr['branch'] if pr else default}")
    else:
        target, note = _local_start(root, default)
        base = _git(root, "rev-parse", target)
    if not _converted(root, base):
        raise Refused(f"{STORE} on {target} is not converted to entries yet. Run once, on {target}:\n"
                      f"  python -I {os.path.join(HERE, 'convert.py')} {os.path.join(root, STORE)}\n"
                      "then commit and push it.")
    return root, default, base, pr, target, note


def read_state(store):
    path = os.path.join(store, STATE)
    if not os.path.isfile(path):
        return {"watermark": "", "passes": []}
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def _dream_dir(root):
    """Where this repository's record of proposed sessions lives: inside .git, written by scripts only."""
    return os.path.join(_git(root, "rev-parse", "--path-format=absolute", "--git-common-dir"), "dream")


def _work_root(root):
    """Where a pass's work folders go: outside the repository, because Claude Code refuses every agent
    write under `.git/` and the analysts and the orchestrator write their findings and decisions there
    (the first headless pass, Foreman-Proving-Ground 2026-11-16, could not save either)."""
    import dream_org  # noqa: E402  (imports this module)
    return os.path.join(os.path.dirname(dream_org.config_path()), "dream", os.path.basename(root))


def _drop_stale_trees(root, work_root):
    """Worktrees an earlier pass left when it never landed: removed, so a branch is never held twice."""
    prefix = os.path.normcase(os.path.abspath(work_root))
    for line in _git(root, "worktree", "list", "--porcelain", check=False).splitlines():
        if line.startswith("worktree "):
            path = line[len("worktree "):].strip()
            if os.path.normcase(os.path.abspath(path)).startswith(prefix):
                _drop_tree(root, path)


def proposed(root):
    """The newest session this machine already put in a pull request, merged, open or closed."""
    path = os.path.join(_dream_dir(root), PROPOSED)
    if not os.path.isfile(path):
        return ""
    with open(path, encoding="utf-8") as handle:
        return json.load(handle).get("watermark", "")


def _remember(root, watermark):
    if not watermark or watermark <= proposed(root):
        return
    os.makedirs(_dream_dir(root), exist_ok=True)
    with open(os.path.join(_dream_dir(root), PROPOSED), "w", encoding="utf-8", newline="\n") as handle:
        json.dump({"watermark": watermark}, handle)
        handle.write("\n")


def _last_pass(tree):
    """When the last pass landed, for a store dreamed before dreaming.json existed (a pass by hand):
    the commit time of the newest report, in UTC. Empty when there is none."""
    epoch = _git(tree, "log", "-1", "--format=%ct", "--", STORE.replace(os.sep, "/") + "/dreaming",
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


def _branch_name(root, pr):
    if pr:
        return pr["branch"]
    name = BRANCH_PREFIX + _now().strftime("%Y-%m-%d")
    taken = _git(root, "rev-parse", "--verify", "-q", name, check=False) or \
        (_git(root, "remote", check=False) and _git(root, "ls-remote", "--heads", "origin", name, check=False))
    return name + "-" + _now().strftime("%H%M%S") if taken else name


def _drop_tree(root, tree):
    _git(root, "worktree", "remove", "--force", tree, check=False)
    if os.path.isdir(tree):
        shutil.rmtree(tree, ignore_errors=True)
    _git(root, "worktree", "prune", check=False)


def prepare(repo, limit=20, days=7, projects=None):
    root, default, base, pr, target, note = guard(repo)
    stamp = _now().strftime("%Y%m%dT%H%M%S-%fZ")
    _drop_stale_trees(root, _work_root(root))
    workdir = os.path.join(_work_root(root), stamp)
    tree = os.path.join(workdir, "tree")
    os.makedirs(workdir)
    _git(root, "worktree", "add", "-q", "--detach", tree, base)
    store = os.path.join(tree, STORE)
    state = read_state(store)
    since = max(state.get("watermark") or "", proposed(root)) or _last_pass(tree) or \
        (_now() - datetime.timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%S")
    digest_dir = os.path.join(workdir, "digests")
    index = digest.run(root, digest_dir, since, limit, projects)
    digests = confidence.load_digests(digest_dir)
    rate = metrics.first_attempt_rate(digests)
    scored = confidence.score(store, digests)
    with open(os.path.join(workdir, "confidence.json"), "w", encoding="utf-8", newline="\n") as handle:
        json.dump(scored, handle, indent=1)
    import dream_org  # noqa: E402  (imports this module)
    dream_org.register(root)
    plan = {
        "repo": root.replace("\\", "/"), "repository": os.path.basename(root), "default_branch": default,
        "base": base, "branch": _branch_name(root, pr), "open_pr": pr, "language": language(),
        "merge_into": target, "note": note,
        "code_ref": _git(root, "rev-parse", "HEAD"),
        "code_branch": _git(root, "branch", "--show-current", check=False) or default,
        "workdir": workdir.replace("\\", "/"), "tree": tree.replace("\\", "/"),
        "store": store.replace("\\", "/"), "since": since, "watermark": index["watermark"],
        "sessions": index["digested"], "available": index["available"],
        "steering": os.path.join(KNOWLEDGE, "DREAMING.md").replace("\\", "/"),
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


def _before(writes):
    """{path: (meta, body)} on the base branch of every entry the pass changes or retires."""
    return {path: entry.load(path) for path, _, _, action in writes
            if action in ("updated", "retired") and os.path.isfile(path)}


def _publish(plan, root, tree, title, body_path, push):
    """Push the pass's commit and open (or add to) the pull request. Returns the request's link, or a
    line saying what to do by hand; the branch stays pushed either way."""
    branch, pr = plan["branch"], plan.get("open_pr")
    if not (push and _git(root, "remote", check=False)):
        _git(root, "branch", "-f", branch, _git(tree, "rev-parse", "HEAD"))
        return None
    _git(tree, "push", "-q", "origin", f"HEAD:refs/heads/{branch}")
    if pr:
        out, error = _gh(tree, "pr", "comment", str(pr["number"]), "--body-file", body_path)
        return pr["url"] if out is not None else f"{pr['url']} (pushed; the comment failed: {error})"
    out, error = _gh(tree, "pr", "create", "--base", plan["default_branch"], "--head", branch,
                     "--title", title, "--body-file", body_path)
    if out:
        return out.split()[-1]
    return (f"(branch {branch} pushed; `gh pr create` failed: {error}. Open it with: gh pr create "
            f"--base {plan['default_branch']} --head {branch} --body-file {body_path})")


def _merge_by_hand(plan):
    return (f"No remote, so no pull request. To accept the pass, merge {plan['branch']} into {plan['merge_into']}:\n"
            f'  git -C "{plan["repo"]}" checkout {plan["merge_into"]}\n'
            f'  git -C "{plan["repo"]}" merge {plan["branch"]}')


def land(workdir, push=True):
    with open(os.path.join(workdir, "plan.json"), encoding="utf-8") as handle:
        plan = json.load(handle)
    root, tree, store = plan["repo"], plan["tree"], plan["store"]
    if not os.path.isdir(tree):
        raise Refused(f"the pass's worktree {tree} is gone; run `prepare` again.")
    if _git(tree, "rev-parse", "HEAD") != plan["base"] or _git(tree, "status", "--porcelain"):
        raise Refused(f"the pass's worktree {tree} was changed by hand; run `prepare` again.")
    decisions_path = os.path.join(workdir, "decisions.json")
    decisions = {}
    if os.path.isfile(decisions_path):
        with open(decisions_path, encoding="utf-8") as handle:
            decisions = json.load(handle)
    elif plan["sessions"]:
        raise Refused(f"no decisions.json in {workdir}: the orchestrator has not judged this pass yet.")
    try:
        writes = applier.plan(store, decisions)
    except entry.EntryError as error:
        raise Refused(f"apply.py refused the decisions, nothing was written:\n{error}")
    rate = _rate_line(plan["metrics"])
    if not writes:
        _remember(root, plan["watermark"])
        _drop_tree(root, tree)
        return {"commit": None, "pr": None, "subject": "nothing to propose", "rate": rate,
                "report": f"Read {plan['sessions']} session(s); nothing to change. They will not be read again."}
    before = _before(writes)
    decisions.setdefault("report", {})["first_attempt"] = plan["metrics"]
    report = applier.apply(store, decisions, plan["repository"])
    state = read_state(store)
    state["watermark"] = max(plan["watermark"] or "", state.get("watermark", ""))
    state.setdefault("passes", []).append({
        "date": _now().strftime("%Y-%m-%d"), "since": plan["since"], "watermark": state["watermark"],
        "sessions": plan["sessions"], "written": len(decisions.get("write", [])),
        "retired": len(decisions.get("retire", [])), "first_attempt": plan["metrics"].get("rate"),
        "tasks": plan["metrics"].get("tasks"), "from": plan["code_branch"]})
    with open(os.path.join(store, STATE), "w", encoding="utf-8", newline="\n") as handle:
        json.dump(state, handle, indent=1)
        handle.write("\n")
    written = len(decisions.get("write", []))
    subject = (f"chore(dream): learn from {plan['sessions']} session(s), "
               f"{written} entr{'y' if written == 1 else 'ies'} written")
    message_path = os.path.join(workdir, "commit-message.txt")
    with open(message_path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(subject + "\n\n" + rate + "\n\n" + report.strip() + "\n")
    _git(tree, "add", "--", STORE.replace(os.sep, "/"))
    _git(tree, "commit", "-q", "-F", message_path)
    sha = _git(tree, "rev-parse", "--short", "HEAD")
    title = pr_body.title(plan, writes, plan.get("language", "en"))
    body_path = os.path.join(workdir, "pull-request.md")
    with open(body_path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(pr_body.render(plan, decisions, writes, before, plan.get("language", "en")))
    try:
        pr = _publish(plan, root, tree, title, body_path, push)
    finally:
        _drop_tree(root, tree)
    _remember(root, plan["watermark"])
    return {"commit": sha, "branch": plan["branch"], "pr": pr, "title": title, "subject": subject,
            "merge": "" if _git(root, "remote", check=False) else _merge_by_hand(plan),
            "body": body_path.replace("\\", "/"), "report": report, "rate": rate}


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
            if result["commit"]:
                print(f"{result['commit']} {result['subject']} on {result['branch']}")
            if result.get("pr"):
                print(f"Pull request: {result['pr']}")
            if result.get("merge"):
                print(result["merge"])
            print(result["rate"])
            print(result["report"])
    except Refused as reason:
        print(f"Refused: {reason}")
        return 1
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv))
