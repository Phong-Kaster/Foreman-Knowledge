"""The pull request a repository Dreaming Pass opens, written for the person who reviews it.

The reviewer may not have followed the run. They read the request top to bottom and decide, change by
change, whether every future Worker of this repository should be briefed with it: what it says, why
Dreaming proposes it, when a Worker will be reminded of it, and what it changes against today. The
entries themselves stay in English (every Worker Brief is); only this page follows `language`.

Everything here is rendered from what the pass actually writes (apply.plan) and from the
orchestrator's plain-language `why` for each change; nothing is summarised twice.
"""
import difflib
import os

TEXT = {
    "en": {
        "title": "Dreaming: {new} new, {changed} changed, {retired} retired, from {source}",
        "title_scores": "Dreaming: confidence updates only, from {source}",
        "intro": ("Dreaming read **{sessions} Claude Code session(s)** of `{repository}` ({span}), "
                  "the work behind `{source}`. It proposes the changes below to `.harness/knowledge/`, the "
                  "notebook every Foreman Worker of this repository is briefed from. **No code of the app "
                  "changes here.**"),
        "glance": "At a glance", "count": "Count",
        "row_new": "New entries", "row_changed": "Changed entries", "row_retired": "Retired entries",
        "row_scored": "Confidence updates (counted, not judged)",
        "rate": "**First-attempt rate:** {rate} ({first} of {tasks} tasks right on the first try).",
        "rate_none": "**First-attempt rate:** no Foreman task in these sessions.",
        "owner": "⚠ Changes to rules you wrote",
        "owner_note": ("These entries were written by a person (`author: human`). Dreaming never edits "
                       "them silently: read the difference, and remove the file from this pull request if "
                       "you disagree."),
        "new": "New", "changed": "Changed", "retired": "Retired",
        "why": "Why", "rule": "What the Worker will read", "reminded": "When a Worker is reminded",
        "check": "Checked automatically at compile time (`{check}`): the Worker cannot hand in code that breaks it.",
        "no_check": "Not checked by a script: the Worker is told, and the reviewer catches what slips.",
        "evidence": "Seen {errors} error(s) in {sessions} session(s), {dates}.", "or": " or ",
        "file": "File", "diff": "What changed in the text",
        "constraint": "in **every** Worker Brief (a Constraint)",
        "on_error": "when an error contains “{text}”", "on_path": "when a Worker changes `{text}`",
        "on_task": "for a task about “{text}”",
        "kind": {"lesson": "Lesson: a rule to follow",
                 "episode": "Episode: what happened once, to look up next time",
                 "solution": "Solution: a way of doing it that worked"},
        "retries": "Why tasks needed another attempt",
        "retry_head": "| Task | Cause | Entry | What happened |",
        "cause": {"missing": "no entry covered it yet",
                  "not_delivered": "an entry covered it, but the Worker's Brief did not carry it",
                  "ignored": "the Brief carried the entry and the Worker did not follow it",
                  "new": "a mistake nobody had met before"},
        "scores": "Confidence updates", "scores_head": "| Entry | Used | Helped |",
        "org": "Proposed later for every repository (`/dream org`)",
        "foreman": "Suggestions about Foreman itself", "dropped": "Considered and left out",
        "review": "How to review this",
        "review_items": [
            "**Merge** to brief every future Worker of this repository with these changes.",
            "**Disagree with one change?** Delete or edit its file on this branch, then merge the rest.",
            "**Close** to refuse all of it. Dreaming does not propose these sessions again.",
            "Merge the run's own pull request first: some entries describe code it adds.",
        ],
        "glossary": "Words used here",
        "glossary_items": [
            "**Worker Brief**: the instructions a Foreman Worker gets for one task. It recalls at most 8 "
            "entries that match the task's files or error, plus every Constraint.",
            "**Used / Helped**: a Brief carried the entry (used), and the mistake it warns about did not "
            "happen (helped). An entry used 5 times that helped less than 30% is proposed for retirement.",
            "**First-attempt rate**: tasks finished without a second attempt. It is the number Dreaming "
            "exists to raise.",
        ],
    },
    "vi": {
        "title": "Dreaming: {new} mục mới, {changed} sửa, {retired} bỏ, từ {source}",
        "title_scores": "Dreaming: chỉ cập nhật độ tin cậy, từ {source}",
        "intro": ("Dreaming đã đọc **{sessions} phiên Claude Code** của `{repository}` ({span}), "
                  "tức phần việc của `{source}`. Nó đề xuất các thay đổi dưới đây cho `.harness/knowledge/`, "
                  "cuốn sổ mà mọi Worker của Foreman trong repo này được nhắc lại khi làm việc. **PR này "
                  "không đổi một dòng code nào của app.**"),
        "glance": "Tóm tắt", "count": "Số lượng",
        "row_new": "Mục mới", "row_changed": "Mục được sửa", "row_retired": "Mục bị bỏ",
        "row_scored": "Cập nhật độ tin cậy (đếm bằng script, không phán đoán)",
        "rate": "**Tỉ lệ đúng ngay lần đầu:** {rate} ({first}/{tasks} task xong ngay lần đầu).",
        "rate_none": "**Tỉ lệ đúng ngay lần đầu:** các phiên này không có task nào của Foreman.",
        "owner": "⚠ Thay đổi luật do bạn viết",
        "owner_note": ("Các mục này do người viết (`author: human`). Dreaming không bao giờ sửa lặng lẽ: "
                       "hãy đọc phần khác biệt, và xoá file khỏi PR này nếu bạn không đồng ý."),
        "new": "Mục mới", "changed": "Mục được sửa", "retired": "Mục bị bỏ",
        "why": "Vì sao", "rule": "Worker sẽ đọc", "reminded": "Khi nào Worker được nhắc",
        "check": "Có script kiểm tra tự động khi compile (`{check}`): Worker không thể nộp code vi phạm.",
        "no_check": "Không có script kiểm tra: Worker được nhắc, còn lỗi lọt qua thì reviewer bắt.",
        "evidence": "Đã gặp {errors} lỗi trong {sessions} phiên, {dates}.", "or": " hoặc ",
        "file": "File", "diff": "Nội dung đã thay đổi",
        "constraint": "trong **mọi** Worker Brief (một Constraint)",
        "on_error": "khi gặp lỗi chứa “{text}”", "on_path": "khi Worker sửa file khớp `{text}`",
        "on_task": "khi làm task về “{text}”",
        "kind": {"lesson": "Bài học: một quy tắc phải theo",
                 "episode": "Sự cố: chuyện đã xảy ra một lần, để tra lại lần sau",
                 "solution": "Giải pháp: một cách làm đã hiệu quả"},
        "retries": "Vì sao có task phải làm lại",
        "retry_head": "| Task | Nguyên nhân | Mục liên quan | Chuyện gì đã xảy ra |",
        "cause": {"missing": "chưa có mục nào nói tới",
                  "not_delivered": "đã có mục, nhưng Brief của Worker không mang theo",
                  "ignored": "Brief có mang mục đó, nhưng Worker không làm theo",
                  "new": "lỗi mới, chưa ai gặp"},
        "scores": "Cập nhật độ tin cậy", "scores_head": "| Mục | Được dùng | Có ích |",
        "org": "Sẽ đề xuất cho mọi repo sau (`/dream org`)",
        "foreman": "Góp ý cho chính Foreman", "dropped": "Đã xem xét nhưng không đưa vào",
        "review": "Cách duyệt PR này",
        "review_items": [
            "**Merge**: từ run sau, mọi Worker của repo này được nhắc theo các thay đổi này.",
            "**Không đồng ý một mục?** Xoá hoặc sửa file của mục đó trên nhánh này, rồi merge phần còn lại.",
            "**Close**: từ chối toàn bộ. Dreaming sẽ không đề xuất lại các phiên này.",
            "Nên merge PR code của run trước: có mục mô tả code mà PR đó thêm vào.",
        ],
        "glossary": "Thuật ngữ",
        "glossary_items": [
            "**Worker Brief**: bản hướng dẫn một Worker nhận cho một task. Nó gọi lại tối đa 8 mục khớp "
            "với file hoặc lỗi của task, cộng với mọi Constraint.",
            "**Được dùng / Có ích**: Brief đã mang mục đó (được dùng), và lỗi mà mục đó cảnh báo đã không "
            "xảy ra (có ích). Mục được dùng 5 lần mà có ích dưới 30% sẽ được đề xuất bỏ.",
            "**Tỉ lệ đúng ngay lần đầu**: số task xong mà không phải làm lại. Đây là con số Dreaming "
            "sinh ra để nâng lên.",
        ],
    },
}


def text_for(language):
    return TEXT.get(language) or TEXT["en"]


def counts(writes):
    found = {"added": 0, "updated": 0, "retired": 0, "scored": 0}
    for _, _, _, action in writes:
        found[action] = found.get(action, 0) + 1
    return found


def title(plan, writes, language="en"):
    t, n = text_for(language), counts(writes)
    source = plan.get("code_branch") or plan["repository"]
    if not (n["added"] or n["updated"] or n["retired"]):
        return t["title_scores"].format(source=source)
    return t["title"].format(new=n["added"], changed=n["updated"], retired=n["retired"], source=source)


def _day(stamp):
    return (stamp or "?")[:10]


def _span(first, last):
    return first if first == last else f"{first} → {last}"


def _reminded(meta, t):
    """One clause per kind of trigger, its values joined: "when a Worker changes `a` or `b`"."""
    if meta.get("constraint"):
        return [t["constraint"]]
    when = meta.get("when") or {}
    clauses = []
    for key, template, mark in (("errors", "on_error", "“{}”"), ("paths", "on_path", "`{}`"),
                                ("tasks", "on_task", "“{}”")):
        values = when.get(key) or []
        if values:
            joined = t["or"].join(mark.format(v) for v in values)
            clauses.append(template_fill(t[template], joined, mark))
    return clauses


def template_fill(template, joined, mark):
    """The template's own quotes around one value wrap the joined values instead."""
    bare = template.replace("“{text}”", "{text}").replace("`{text}`", "{text}")
    return bare.format(text=joined)


def _quote(body):
    return "\n".join("> " + line if line.strip() else ">" for line in body.strip().split("\n"))


def _relative(path, store):
    rel = os.path.relpath(path, store).replace("\\", "/")
    return f".harness/knowledge/{rel}"


def _why(decisions, ident, key="write"):
    for item in decisions.get(key, []):
        meta = item.get("meta") or {}
        if (meta.get("id") or item.get("id")) == ident:
            return (item.get("why") or item.get("because") or "").strip()
    return ""


def _card(number, path, meta, body, store, decisions, t, before=None):
    lines = [f"### {number}. {meta['summary']}", "", f"*{t['kind'].get(meta['kind'], meta['kind'])}*", ""]
    why = _why(decisions, meta["id"])
    if why:
        lines += [f"**{t['why']}:** {why}", ""]
    lines += [f"**{t['rule']}:**", "", _quote(body), ""]
    reminded = _reminded(meta, t)
    if reminded:
        lines += [f"**{t['reminded']}:** " + "; ".join(reminded) + ".", ""]
    lines += [(t["check"].format(check=meta["check"]) if meta.get("check") else t["no_check"]), ""]
    evidence = meta.get("evidence") or {}
    if evidence.get("errors") or evidence.get("sessions"):
        lines += [t["evidence"].format(errors=evidence.get("errors", 0), sessions=evidence.get("sessions", 0),
                                       dates=_span(evidence.get("first", "?"), evidence.get("last", "?"))), ""]
    if before is not None:
        old_meta, old_body = before
        diff = list(difflib.unified_diff(
            (old_meta.get("summary", "") + "\n\n" + old_body.strip()).split("\n"),
            (meta.get("summary", "") + "\n\n" + body.strip()).split("\n"), "before", "after", lineterm="", n=1))
        if diff:
            lines += ["<details><summary>" + t["diff"] + "</summary>", "", "```diff"] + diff[2:] + \
                     ["```", "", "</details>", ""]
    lines += [f"<sub>{t['file']}: `{_relative(path, store)}`</sub>", ""]
    return lines


def _item_text(item):
    if isinstance(item, str):
        return item
    return item.get("summary") or item.get("what") or f"{item.get('entry')}: {item.get('why')}"


def render(plan, decisions, writes, before, language="en"):
    """The pull request's body, in Markdown.

    `writes` is apply.plan()'s [(path, meta, body, action)]; `before` maps the path of every entry this
    pass changes or retires to its (meta, body) on the base branch."""
    t, n = text_for(language), counts(writes)
    store = plan["store"]
    report = decisions.get("report") or {}
    lines = [t["intro"].format(sessions=plan["sessions"], repository=plan["repository"],
                               span=_span(_day(plan.get("since")), _day(plan.get("watermark"))),
                               source=plan.get("code_branch") or plan["repository"]), ""]
    if report.get("summary"):
        lines += [report["summary"].strip(), ""]
    lines += [f"## {t['glance']}", "", f"| | {t['count']} |", "|---|---|",
              f"| {t['row_new']} | {n['added']} |", f"| {t['row_changed']} | {n['updated']} |",
              f"| {t['row_retired']} | {n['retired']} |", f"| {t['row_scored']} | {n['scored']} |", ""]
    rate = plan.get("metrics") or {}
    lines += [(t["rate"].format(rate=f"{rate['rate']:.0%}", first=rate["first_attempt"], tasks=rate["tasks"])
               if rate.get("rate") is not None else t["rate_none"]), ""]

    owned = [(p, m, b, a) for p, m, b, a in writes
             if a in ("updated", "retired") and (before.get(p, ({}, ""))[0].get("author") == "human")]
    if owned:
        lines += [f"## {t['owner']}", "", t["owner_note"], ""]
        for i, (path, meta, body, action) in enumerate(owned, 1):
            lines += _card(i, path, meta, body, store, decisions, t, before.get(path))

    for action, heading in (("added", t["new"]), ("updated", t["changed"])):
        chosen = [w for w in writes if w[3] == action and w not in owned]
        if chosen:
            lines += [f"## {heading} ({len(chosen)})", ""]
            for i, (path, meta, body, _) in enumerate(chosen, 1):
                lines += _card(i, path, meta, body, store, decisions, t,
                               before.get(path) if action == "updated" else None)

    retired = [w for w in writes if w[3] == "retired" and w not in owned]
    if retired:
        lines += [f"## {t['retired']} ({len(retired)})", ""]
        for path, meta, _, _ in retired:
            why = _why(decisions, meta["id"], "retire") or meta.get("retired_because", "")
            lines += [f"- **{meta['summary']}** (`{_relative(path, store)}`): {why}"]
        lines.append("")

    if report.get("retry_causes"):
        lines += [f"## {t['retries']}", "", t["retry_head"], "|---|---|---|---|"]
        for item in report["retry_causes"]:
            if isinstance(item, str):
                lines.append(f"| | | | {item} |")
                continue
            cause = t["cause"].get(item.get("cause"), item.get("cause", ""))
            entry_id = f"`{item['entry']}`" if item.get("entry") else ""
            lines.append(f"| {item.get('task', '')} | {cause} | {entry_id} | "
                         f"{(item.get('why') or '').replace('|', '/')} |")
        lines.append("")

    scored = [(p, m) for p, m, _, a in writes if a == "scored"]
    if scored:
        lines += [f"<details><summary>{t['scores']} ({len(scored)})</summary>", "", t["scores_head"], "|---|---|---|"]
        for _, meta in scored:
            score = meta.get("confidence") or {}
            lines.append(f"| `{meta['id']}` | {score.get('used', 0)} | {score.get('helped', 0)} |")
        lines += ["", "</details>", ""]
    for key, heading in (("organisation_candidates", t["org"]), ("foreman_suggestions", t["foreman"]),
                         ("dropped", t["dropped"])):
        if report.get(key):
            lines += [f"<details><summary>{heading} ({len(report[key])})</summary>", ""]
            lines += [f"- {_item_text(item)}" for item in report[key]]
            lines += ["", "</details>", ""]

    lines += [f"## {t['review']}", ""] + [f"{i}. {item}" for i, item in enumerate(t["review_items"], 1)] + [""]
    lines += [f"<details><summary>{t['glossary']}</summary>", ""] + [f"- {x}" for x in t["glossary_items"]]
    lines += ["", "</details>", ""]
    return "\n".join(lines).rstrip() + "\n"
