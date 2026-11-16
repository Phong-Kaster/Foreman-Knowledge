"""Digest one repository's Claude Code transcripts into one small JSON file per session (plan P3).

Read-only, no model, no network. A model never reads a raw transcript (Kanso's largest is 90 MB);
it reads these digests, each at most 30 KB, shaped for scripts and models rather than people.

    python -I digest.py <repo_root> <out_dir> [--days N | --since ISO] [--limit N] [--projects DIR]

  <repo_root>   the consumer repository, e.g. D:/Valve/Personal/Kanso
  --days N      only sessions active in the last N days (the first pass uses 7)
  --since ISO   only sessions whose last record is after this timestamp (the watermark)
  --limit N     at most N sessions, oldest first, so the watermark only moves forward (default 20)
  --projects    Claude Code's transcript root (default ~/.claude/projects)

Writes <out_dir>/<session>.json for each session and <out_dir>/index.json (the folders read, the
sessions digested, and the watermark to store after the pass).
"""
import argparse
import collections
import datetime
import json
import os
import re
import subprocess
import sys

SCHEMA = 1
MAX_BYTES = 30_000
SAMPLE_MAX = 600
PATH = re.compile(r"[A-Za-z]:[\\/][^\s\]'\"`]*")
NUM = re.compile(r"\d+")
WRITE_TOOLS = ("Edit", "Write", "MultiEdit", "NotebookEdit")
KNOWLEDGE = re.compile(r"\.harness[\\/](knowledge|org)[\\/]")
REFUSAL = re.compile(r"(?i)hook:|permission|denied|refus")
# The first line of a Worker Brief names its task and attempt: "# WORKER BRIEF - T-003 (attempt 2 of 3, …)".
# The Worker's own name may carry neither ("Fix TipScreenTest failures"), so the Brief is read first.
# The entries a Brief carried: the "## Recalled knowledge" lines name their files (Foreman ADR-052).
RECALLED = re.compile(r"^- `?\.harness/(?:knowledge|org/entries)/(?:[\w-]+/)*([a-z0-9][a-z0-9-]*)\.md", re.M)
BRIEF = re.compile(r"WORKER BRIEF\s*[-–—:]\s*(T-\d{3,})(?:\s*\(attempt\s+(\d+))?")
SKIP_HUMAN = ("<local-command", "<system-reminder", "<command-stdout", "Caveat:")


def encode(path):
    """Claude Code's folder name for a working directory: every non-alphanumeric becomes '-'."""
    return re.sub(r"[^A-Za-z0-9]", "-", os.path.normpath(path))


def norm(path):
    return os.path.normcase(os.path.normpath(path)) if path else ""


def key_of(text):
    """Cluster key for an error: whitespace folded, paths and numbers masked, first 90 characters.

    A hook refusal carries the hook command first; the message after ']: ' is what matters.
    """
    text = re.sub(r"\s+", " ", text)
    if "hook error:" in text and "]: " in text:
        text = text.split("hook error:")[0] + "hook: " + text.split("]: ", 1)[1]
    return NUM.sub("N", PATH.sub("<path>", text))[:90]


def _git_common_dir(path):
    try:
        out = subprocess.run(["git", "-C", path, "rev-parse", "--path-format=absolute",
                              "--git-common-dir"], capture_output=True, text=True, timeout=20)
    except (OSError, subprocess.SubprocessError):
        return ""
    return norm(out.stdout.strip()) if out.returncode == 0 else ""


def _first_cwd(folder):
    for name in sorted(os.listdir(folder)):
        if not name.endswith(".jsonl"):
            continue
        with open(os.path.join(folder, name), encoding="utf-8", errors="ignore") as handle:
            for line in handle:
                if '"cwd"' in line:
                    try:
                        cwd = json.loads(line).get("cwd")
                    except ValueError:
                        continue
                    if cwd:
                        return cwd
    return ""


def find_folders(repo_root, projects):
    """The transcript folders that belong to this repository, with why each was taken or refused.

    The folder of the repository itself, plus each worktree's: a folder whose name extends the
    repository's ('Kanso' -> 'Kanso-ab-p9-a') counts when its sessions ran in a worktree of the same
    repository, or — when that worktree has been deleted — in a sibling directory named after the
    repository. A folder whose directory still exists as another repository ('Foreman' ->
    'Foreman-Proving-Ground') is refused.
    """
    root = os.path.normpath(repo_root)
    base, common = encode(root), _git_common_dir(root)
    taken, refused = [], []
    for name in sorted(os.listdir(projects)):
        folder = os.path.join(projects, name)
        if not os.path.isdir(folder) or not (name == base or name.startswith(base + "-")):
            continue
        if name == base:
            taken.append((folder, "the repository"))
            continue
        cwd = _first_cwd(folder)
        if cwd and os.path.isdir(cwd):
            if common and _git_common_dir(cwd) == common:
                taken.append((folder, f"worktree {cwd}"))
            else:
                refused.append((folder, f"{cwd} is another repository"))
        elif cwd and norm(os.path.dirname(cwd)) == norm(os.path.dirname(root)) \
                and os.path.basename(cwd).lower().startswith(os.path.basename(root).lower() + "-"):
            taken.append((folder, f"deleted worktree {cwd}"))
        else:
            refused.append((folder, f"cannot tell where {cwd or 'its sessions'} ran"))
    return taken, refused


def _records(path):
    with open(path, encoding="utf-8", errors="ignore") as handle:
        for line in handle:
            if not line.startswith("{"):
                continue
            try:
                yield json.loads(line)
            except ValueError:
                continue


def _blocks(record):
    content = (record.get("message") or {}).get("content")
    if isinstance(content, str):
        return [{"type": "text", "text": content}]
    return [block for block in content or [] if isinstance(block, dict)]


def _text_of(content):
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(part.get("text", "") for part in content if isinstance(part, dict))
    return json.dumps(content, ensure_ascii=False)


def _relative(path, root):
    if not path:
        return path
    normalized = os.path.normpath(path)
    try:
        if norm(normalized).startswith(norm(root) + os.sep):
            return os.path.relpath(normalized, root).replace("\\", "/")
    except ValueError:
        pass
    return normalized.replace("\\", "/")


class _Scan:
    """Everything collected from one transcript file (the session or one of its subagents)."""

    def __init__(self):
        self.errors = []          # (key, text, uuid)
        self.written, self.knowledge = [], []
        self.human = []
        self.models, self.branches = collections.Counter(), collections.Counter()
        self.first = self.last = ""
        self.tool_calls = 0
        self.entrypoint = ""
        self.last_text = ""
        self.prompt = ""          # the first message the agent received (a subagent's Brief)


def _scan(path, root):
    scan = _Scan()
    for record in _records(path):
        stamp = record.get("timestamp") or ""
        if stamp:
            scan.first = scan.first or stamp
            scan.last = max(scan.last, stamp)
        if record.get("gitBranch"):
            scan.branches[record["gitBranch"]] += 1
        if record.get("entrypoint") and not scan.entrypoint:
            scan.entrypoint = record["entrypoint"]
        kind = record.get("type")
        if kind == "assistant":
            model = (record.get("message") or {}).get("model")
            if model and not model.startswith("<"):
                scan.models[model] += 1
            for block in _blocks(record):
                if block.get("type") == "text" and block.get("text", "").strip():
                    scan.last_text = block["text"]
                if block.get("type") != "tool_use":
                    continue
                scan.tool_calls += 1
                tool_input = block.get("input") or {}
                target = tool_input.get("file_path") or tool_input.get("notebook_path") or ""
                if block.get("name") in WRITE_TOOLS and target:
                    scan.written.append(_relative(target, root))
                looked = target if block.get("name") == "Read" else (
                    tool_input.get("path") or "" if block.get("name") in ("Grep", "Glob") else "")
                if looked and KNOWLEDGE.search(looked):
                    scan.knowledge.append(_relative(looked, root))
        elif kind == "user":
            if not scan.prompt:
                scan.prompt = "\n".join(block.get("text", "") for block in _blocks(record)
                                        if block.get("type") == "text")
            for block in _blocks(record):
                if block.get("type") == "tool_result":
                    text = _text_of(block.get("content"))
                    if block.get("is_error"):
                        scan.errors.append((key_of(text), text, record.get("uuid")))
                elif (block.get("type") == "text" and record.get("entrypoint") == "cli"
                      and not record.get("isMeta") and not record.get("isSidechain")):
                    text = block.get("text", "").strip()
                    if text and not text.startswith(SKIP_HUMAN):
                        scan.human.append({"uuid": record.get("uuid"), "at": stamp[:19], "text": text})
    return scan


def default_branch(root):
    """The remote's default branch (origin/HEAD), else the local main or master."""
    try:
        out = subprocess.run(["git", "-C", root, "symbolic-ref", "--short", "refs/remotes/origin/HEAD"],
                             capture_output=True, text=True, timeout=20)
        if out.returncode == 0 and out.stdout.strip():
            return out.stdout.strip()
        for name in ("main", "master"):
            if subprocess.run(["git", "-C", root, "rev-parse", "--verify", "-q", name],
                              capture_output=True, timeout=20).returncode == 0:
                return name
    except (OSError, subprocess.SubprocessError):
        pass
    return ""


def merged_commits(root, first, last, branch=None):
    """Commits on the default branch authored while the session ran: the session's work that the
    human merged. The engine commits with `git commit -q`, so a transcript holds no SHA; git does.
    A commit that never reached the default branch is absent, which is what a Solution needs (ADR-050).
    """
    branch = branch or default_branch(root)
    if not (branch and first and last):
        return []
    try:
        out = subprocess.run(["git", "-C", root, "log", branch, "--no-merges", f"--since={first}",
                              f"--until={last}", "--format=%h%x09%s"],
                             capture_output=True, text=True, encoding="utf-8", timeout=60)
    except (OSError, subprocess.SubprocessError):
        return []
    rows = [line.split("	", 1) for line in out.stdout.splitlines() if "	" in line]
    return [{"sha": sha, "subject": subject[:120]} for sha, subject in rows]


def _unique(items):
    return list(dict.fromkeys(items))


def _cluster(errors_by_agent):
    """errors_by_agent: [(agent or None, key, text, uuid)] -> clusters, most frequent first."""
    count, agents, sample = collections.Counter(), collections.defaultdict(set), {}
    for agent, key, text, uuid in errors_by_agent:
        count[key] += 1
        agents[key].add(agent or "main")
        # A failed command can print whole files; a sample longer than this is a dump, not an error.
        sample.setdefault(key, {"text": text[:SAMPLE_MAX], "uuid": uuid, "agent": agent})
    clusters = []
    for key, n in count.most_common():
        first = sample[key]
        clusters.append({"key": key, "count": n, "agents": len(agents[key]),
                         "refusal": bool(REFUSAL.search(key)), "sample": first["text"],
                         "uuid": first["uuid"], "agent": first["agent"]})
    return clusters


def digest_session(main_file, root, repo_name):
    """The digest of one session: its own transcript plus every subagent transcript under it."""
    session = os.path.splitext(os.path.basename(main_file))[0]
    scan = _scan(main_file, root)
    errors = [(None, key, text, uuid) for key, text, uuid in scan.errors]
    written, knowledge = list(scan.written), list(scan.knowledge)
    models = collections.Counter(scan.models)
    first, last = scan.first, scan.last
    subagents = []
    sub_dir = os.path.join(os.path.dirname(main_file), session, "subagents")
    if os.path.isdir(sub_dir):
        for name in sorted(os.listdir(sub_dir)):
            if not name.endswith(".jsonl"):
                continue
            agent = name[len("agent-"):-len(".jsonl")] if name.startswith("agent-") else name[:-6]
            meta = {}
            meta_path = os.path.join(sub_dir, name[:-6] + ".meta.json")
            if os.path.isfile(meta_path):
                try:
                    with open(meta_path, encoding="utf-8") as handle:
                        meta = json.load(handle)
                except ValueError:
                    meta = {}
            sub = _scan(os.path.join(sub_dir, name), root)
            errors += [(agent, key, text, uuid) for key, text, uuid in sub.errors]
            written += sub.written
            knowledge += sub.knowledge
            models.update(sub.models)
            if sub.first:
                first = min(first or sub.first, sub.first)
                last = max(last, sub.last)
            item = {"id": agent, "role": meta.get("agentType"), "task": meta.get("description"),
                    "model": meta.get("model") or (sub.models.most_common(1)[0][0] if sub.models else None),
                    "tool_calls": sub.tool_calls, "errors": len(sub.errors),
                    "knowledge_read": len(sub.knowledge)}
            brief = BRIEF.search(sub.prompt)
            if brief:
                section = sub.prompt.split("## Recalled knowledge", 1)
                recalled = RECALLED.findall(section[1].split("\n## ", 1)[0]) if len(section) == 2 else []
                item["recalled"] = recalled  # what the Brief carried, read or not (knowledge_read is reads)
                item["constraints_in_brief"] = "## Constraints" in sub.prompt
                item["brief_task"] = brief.group(1)
                if brief.group(2):  # "WORKER BRIEF - T-004" alone says nothing about the attempt
                    item["attempt"] = int(brief.group(2))
            if meta.get("agentType") == "loop-reviewer" and sub.last_text:
                item["verdict"] = sub.last_text
            subagents.append(item)

    return {
        "schema": SCHEMA, "repo": repo_name, "session": session,
        "folder": os.path.basename(os.path.dirname(main_file)),
        "kind": "engine" if scan.entrypoint == "sdk-cli" else "interactive",
        "branches": [branch for branch, _ in scan.branches.most_common()],
        "first": first, "last": last,
        "models": [model for model, _ in models.most_common()],
        "human_turns": scan.human,
        "errors": _cluster(errors),
        "files_written": _unique(written),
        "knowledge_read": _unique(knowledge),
        "merged_commits": merged_commits(root, first, last),
        "subagents": subagents,
        "truncated": False,
    }


# Each step makes the digest smaller; they run in order until it fits under MAX_BYTES.
def _shrink_steps():
    def clip(field, length):
        def step(d):
            for item in d[field]:
                for key in ("text", "sample", "verdict", "task"):
                    if isinstance(item.get(key), str) and len(item[key]) > length:
                        item[key] = item[key][:length] + "…"
        return step

    def cap(field, count):
        def step(d):
            if len(d[field]) > count:
                d[field] = d[field][:count] + ([f"… {len(d[field]) - count} more"]
                                               if field in ("files_written", "knowledge_read") else [])
        return step

    return [clip("human_turns", 600), clip("errors", 300), clip("subagents", 400),
            cap("errors", 25), cap("files_written", 60), cap("knowledge_read", 40),
            clip("human_turns", 300), clip("errors", 150), clip("subagents", 150),
            cap("human_turns", 40), cap("subagents", 60), cap("errors", 12),
            cap("files_written", 20), cap("merged_commits", 30),
            clip("human_turns", 120), clip("errors", 80), clip("subagents", 60),
            cap("human_turns", 15), cap("subagents", 25)]


def fit(digest):
    """Shrink the digest in place until its JSON is at most MAX_BYTES; return its size."""
    size = len(json.dumps(digest, ensure_ascii=False).encode("utf-8"))
    for step in _shrink_steps():
        if size <= MAX_BYTES:
            break
        step(digest)
        digest["truncated"] = True
        size = len(json.dumps(digest, ensure_ascii=False).encode("utf-8"))
    return size


def _last_stamp(path):
    last = ""
    with open(path, encoding="utf-8", errors="ignore") as handle:
        for line in handle:
            index = line.find('"timestamp":"')
            if index >= 0:
                last = max(last, line[index + 13:index + 37])
    return last


# A headless pass opens with `{"type":"queue-operation", …, "content":"/dream"}`; its first user record,
# `<command-name>/dream</command-name>`, comes about 28 KB in, after the account and tool records
# (Foreman-Proving-Ground, 2026-11-16: an 8 KB look saw neither and the next pass digested three passes).
DREAMING_SESSION = re.compile(r'"content":"/dream(?:\s[^"]*)?"|<command-name>/dream</command-name>')


def _is_dreaming(path):
    """A Dreaming Pass's own session: it ran in this repository (since ADR-054, at the end of every
    run), but it is about the notebook, not the code, and must not teach the next pass."""
    with open(path, encoding="utf-8", errors="ignore") as handle:
        return bool(DREAMING_SESSION.search(handle.read(65536)))


def select(folders, since="", limit=20):
    """Session files whose last record is after `since`, oldest first, at most `limit`."""
    candidates = []
    for folder, _ in folders:
        for name in os.listdir(folder):
            if name.endswith(".jsonl"):
                path = os.path.join(folder, name)
                stamp = _last_stamp(path)
                if stamp and stamp > since and not _is_dreaming(path):
                    candidates.append((stamp, path))
    candidates.sort()
    return candidates[:limit], len(candidates)


def run(repo_root, out_dir, since="", limit=20, projects=None):
    projects = projects or os.path.join(os.path.expanduser("~"), ".claude", "projects")
    root = os.path.normpath(repo_root)
    taken, refused = find_folders(root, projects)
    chosen, available = select(taken, since, limit)
    os.makedirs(out_dir, exist_ok=True)
    rows = []
    for stamp, path in chosen:
        digest = digest_session(path, root, os.path.basename(root))
        size = fit(digest)
        with open(os.path.join(out_dir, digest["session"] + ".json"), "w", encoding="utf-8",
                  newline="\n") as handle:
            json.dump(digest, handle, ensure_ascii=False, indent=1)
        rows.append({"session": digest["session"], "folder": digest["folder"], "kind": digest["kind"],
                     "branch": (digest["branches"] or [None])[0], "first": digest["first"],
                     "last": digest["last"], "bytes": size, "truncated": digest["truncated"],
                     "error_clusters": len(digest["errors"]),
                     "human_turns": len(digest["human_turns"]), "subagents": len(digest["subagents"])})
    index = {"schema": SCHEMA, "repo": os.path.basename(root), "repo_root": root.replace("\\", "/"),
             "since": since, "limit": limit, "available": available, "digested": len(rows),
             "watermark": chosen[-1][0] if chosen else since,
             "folders": [{"folder": os.path.basename(f), "why": why} for f, why in taken],
             "refused": [{"folder": os.path.basename(f), "why": why} for f, why in refused],
             "sessions": rows}
    with open(os.path.join(out_dir, "index.json"), "w", encoding="utf-8", newline="\n") as handle:
        json.dump(index, handle, ensure_ascii=False, indent=1)
    return index


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("repo_root")
    parser.add_argument("out_dir")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--days", type=int)
    group.add_argument("--since", default="")
    parser.add_argument("--limit", type=int, default=20)
    parser.add_argument("--projects")
    args = parser.parse_args(argv[1:])
    since = args.since
    if args.days is not None:
        since = (datetime.datetime.now(datetime.timezone.utc)
                 - datetime.timedelta(days=args.days)).strftime("%Y-%m-%dT%H:%M:%S")
    index = run(args.repo_root, args.out_dir, since, args.limit, args.projects)
    print(f"{index['digested']} of {index['available']} sessions digested from "
          f"{len(index['folders'])} folders ({len(index['refused'])} refused); "
          f"largest {max([r['bytes'] for r in index['sessions']] or [0])} bytes; "
          f"watermark {index['watermark'] or '-'}")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv))
