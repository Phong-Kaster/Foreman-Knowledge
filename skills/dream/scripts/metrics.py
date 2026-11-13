"""The one metric: first-attempt rate, from a folder of digests (ADR-050, plan H).

A task is a Foreman task id (T-001 …) on one Loop Branch in one transcript folder. It counts as
accepted on its first attempt when no Worker dispatched for it was a second try — no Worker whose
task says fix(es), retry, repair or attempt 2+. (Not "redo": Kanso has a Redo
feature, and "T-003 Redo pill button" is a first attempt.) Slices of one task ("T-001 slice 3")
are parts of one attempt, not retries.

This is an approximation read from the Worker task names the engine writes; it is computed the same
way before and after Dreaming, which is what a comparison needs.

    python -I metrics.py <digest_dir>          # prints the rate; writes <digest_dir>/metrics.json
"""
import collections
import glob
import json
import os
import re
import sys

TASK = re.compile(r"\bT-\d{3,}\b")
RETRY = re.compile(r"(?i)\b(fix(es|ed)?|retry|repair|attempt\s*[2-9]|second attempt)\b")


def first_attempt_rate(digests):
    """{'rate', 'tasks', 'first_attempt', 'retried': [...]} over every Worker in the digests."""
    workers = collections.defaultdict(list)
    for digest in digests:
        if digest.get("kind") != "engine":
            continue
        branch = (digest.get("branches") or ["?"])[0]
        for agent in digest.get("subagents", []):
            if agent.get("role") != "loop-worker" or not agent.get("task"):
                continue
            match = TASK.search(agent["task"])
            if match:
                workers[(digest.get("folder"), branch, match.group(0))].append(agent["task"])
    retried = sorted(f"{folder}:{branch}:{task}" for (folder, branch, task), tasks in workers.items()
                     if any(RETRY.search(name) for name in tasks))
    total = len(workers)
    first = total - len(retried)
    return {"rate": round(first / total, 3) if total else None, "tasks": total,
            "first_attempt": first, "retried": retried}


def load(digest_dir):
    digests = []
    for path in sorted(glob.glob(os.path.join(digest_dir, "*.json"))):
        if os.path.basename(path) in ("index.json", "metrics.json"):
            continue
        with open(path, encoding="utf-8") as handle:
            digests.append(json.load(handle))
    return digests


def main(argv):
    if len(argv) != 2:
        print(__doc__)
        return 2
    result = first_attempt_rate(load(argv[1]))
    with open(os.path.join(argv[1], "metrics.json"), "w", encoding="utf-8", newline="\n") as handle:
        json.dump(result, handle, indent=1)
    rate = "n/a" if result["rate"] is None else f"{result['rate']:.1%}"
    print(f"first-attempt rate {rate}: {result['first_attempt']} of {result['tasks']} tasks")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv))
