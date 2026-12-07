"""Confidence and forgetting, counted by a script (plan G; ADR-050).

For each accepted entry of a store, over one pass's digests:

- **used** +1 for a session whose Worker Brief recalled the entry, that opened the entry's file, or
  that wrote a file its `when.paths`
  matches (a Worker working where the entry applies: its Constraint or its recall line was in the
  Brief — Foreman ADR-052 refuses a Brief without them).
- **helped** +1 when used and the session shows none of the entry's own failures: no error containing
  one of its `when.errors` texts, and no check violation tagged `[entry-id]`.
- **retire candidate** when, counting what the entry already had, used >= 5 and helped < 30%. An
  entry is never retired for being unused.

The orchestrator copies `confidence` into its decisions and judges each retire candidate (the
failure may be a new problem at the same code, not the entry being wrong).

    python -I confidence.py <knowledge_dir> <digest_dir> [--date 2026-11-16]
"""
import argparse
import datetime
import glob
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import entry  # noqa: E402
import match  # noqa: E402

RETIRE_USED, RETIRE_HELPED = 5, 0.30


def _session_text(digest):
    """Every error text of a session, folded, for the `when.errors` search."""
    parts = []
    for cluster in digest.get("errors", []):
        parts += [cluster.get("key") or "", cluster.get("sample") or ""]
    return match._fold("\n".join(parts))


def _used(meta, file_name, digest):
    if any(meta["id"] in (agent.get("recalled") or []) for agent in digest.get("subagents", [])):
        return True  # a Worker's Brief carried it
    read = any(path.replace("\\", "/").endswith("/" + file_name) for path in digest.get("knowledge_read", []))
    if read:
        return True
    written = [p for p in digest.get("files_written", []) if not p.replace("\\", "/").startswith(".harness/")]
    return bool(match.matches(dict(meta, when={"paths": (meta.get("when") or {}).get("paths") or []}),
                              written, ""))


def _failed(meta, digest):
    text = _session_text(digest)
    if f"[{meta['id']}]" in text:
        return True
    return any(match._fold(error) in text for error in (meta.get("when") or {}).get("errors") or []
               if error.strip())


def score(knowledge_dir, digests, date=None):
    """{'confidence': [{folder, id, used, helped, date}], 'retire_candidates': [...]}"""
    date = date or datetime.date.today().isoformat()
    updates, candidates = [], []
    for rel, meta, _ in entry.store_entries(knowledge_dir):
        # A topic has no triggers of its own: its cases are scored, each by its own `when` (ADR-062).
        if meta.get("status") != "accepted" or meta["kind"] == "topic":
            continue
        folder, name = os.path.dirname(rel), os.path.basename(rel)
        used = helped = 0
        for digest in digests:
            if _used(meta, name, digest):
                used += 1
                helped += 0 if _failed(meta, digest) else 1
        if not used:
            continue
        updates.append({"folder": folder, "id": meta["id"], "used": used, "helped": helped, "date": date})
        before = meta.get("confidence") or {}
        total_used = before.get("used", 0) + used
        total_helped = before.get("helped", 0) + helped
        if total_used >= RETIRE_USED and total_helped / total_used < RETIRE_HELPED:
            # The evidence goes with it: a rule that is right but keeps being broken looks the same as a
            # wrong one by these two numbers alone, and wants a check, not a retirement (ADR-062).
            candidates.append({"folder": folder, "id": meta["id"], "used": total_used,
                               "helped": total_helped, "evidence": meta.get("evidence") or {},
                               "why": f"used {total_used} times, helped {total_helped} "
                                      f"({total_helped / total_used:.0%} < {RETIRE_HELPED:.0%})"})
    return {"confidence": updates, "retire_candidates": candidates}


def load_digests(digest_dir):
    found = []
    for path in sorted(glob.glob(os.path.join(digest_dir, "*.json"))):
        if os.path.basename(path) in ("index.json", "metrics.json"):
            continue
        with open(path, encoding="utf-8") as handle:
            found.append(json.load(handle))
    return found


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("knowledge_dir")
    parser.add_argument("digest_dir")
    parser.add_argument("--date")
    args = parser.parse_args(argv[1:])
    print(json.dumps(score(args.knowledge_dir, load_digests(args.digest_dir), args.date), indent=1))
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv))
