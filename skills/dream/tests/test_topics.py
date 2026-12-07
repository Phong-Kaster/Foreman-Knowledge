"""A store kept by topic (Foreman ADR-062): what a topic and a case may hold, how recall delivers the rule,
how the dream writes and moves them, and that a flat store behaves exactly as before."""
import os

import pytest

import apply
import confidence
import digest
import entry
import knowledge
import match
import project

RULE = "**Rule.** Check the permission before posting; ask at most once per session.\n\n**Cases**\n- Android 13+"


def topic(ident="notification-permission", summary="Notifications: check before posting", body=RULE, **extra):
    return dict({"id": ident, "kind": "topic", "tier": "repository", "status": "accepted",
                 "summary": summary, "author": "dreaming"}, **extra), body


def case(ident, topic_id="notification-permission", when=None, body=None, **extra):
    meta = dict({"id": ident, "kind": "lesson", "topic": topic_id, "tier": "repository", "status": "accepted",
                 "summary": ident.replace("-", " "), "author": "dreaming",
                 "when": when or {"paths": ["**/notification/*.kt"]}}, **extra)
    return meta, body or "**Rule.** Never post before the check, because it throws; instead check first."


def write_topic(store, ident="notification-permission", **extra):
    meta, body = topic(ident, **extra)
    entry.write(os.path.join(store, "topics", ident + ".md"), meta, body)


def write_case(store, ident, topic_id="notification-permission", **extra):
    meta, body = case(ident, topic_id, **extra)
    entry.write(os.path.join(store, "topics", topic_id, ident + ".md"), meta, body)


def write_lesson(store, ident, when):
    meta = {"id": ident, "kind": "lesson", "tier": "repository", "status": "accepted",
            "summary": ident.replace("-", " "), "author": "dreaming", "when": when}
    entry.write(os.path.join(store, "lessons", ident + ".md"), meta, "Never do it.")


# What a topic and a case may hold

def test_a_topic_and_a_case_are_valid():
    assert entry.validate(*topic()) == []
    assert entry.validate(*case("post-after-check")) == []


def test_a_topic_rule_over_80_words_is_refused():
    long_rule = "**Rule.** " + " ".join(["word"] * 81) + "\n\n**Cases**\n- one"
    assert any("over 80" in p for p in entry.validate(*topic(body=long_rule)))
    # The cases list does not count against the rule.
    fine = "**Rule.** short rule\n\n**Cases**\n" + "\n".join(f"- case {n} " + "x " * 20 for n in range(10))
    assert entry.validate(*topic(body=fine)) == []


def test_a_topic_carries_no_trigger_constraint_or_check_and_needs_a_rule():
    meta, body = topic(when={"paths": ["**/*.kt"]})
    assert any("no 'when'" in p for p in entry.validate(meta, body))
    assert any("after '**Rule.**'" in p for p in entry.validate(*topic(body="Just text")))
    meta, body = topic(tier="organisation")
    assert any("repository entry" in p for p in entry.validate(meta, body))


def test_a_case_states_only_its_lesson():
    # 150 words cut real detail out of the toolbox regroup (a 526-word lesson to 145); the owner raised the
    # limit to 600 on 2026-12-07. A Brief prints a case's path, not its body, so the limit costs no Brief words.
    fits = "**Rule.** " + " ".join(["word"] * 590)
    assert not any("words, over" in p for p in entry.validate(*case("c", body=fits)))
    long_body = "**Rule.** " + " ".join(["word"] * 600)
    assert any("over 600" in p for p in entry.validate(*case("c", body=long_body)))
    with_task = "**Rule.** Never X. T-012's first attempt broke it."
    assert any("names task T-012" in p for p in entry.validate(*case("c", body=with_task)))
    assert any("after '**Rule.**'" in p for p in entry.validate(*case("c", body="Never X.")))
    meta, body = case("c", constraint=True, order=1)
    assert any("Constraint is not a case" in p for p in entry.validate(meta, body))
    # A flat lesson is not held to the case limits: existing stores keep validating.
    flat = {k: v for k, v in case("c")[0].items() if k != "topic"}
    assert entry.validate(flat, "P5 T-012 broke it again. " + "word " * 300) == []


def test_store_entries_refuses_a_misplaced_case_or_a_missing_topic(tmp_path):
    store = str(tmp_path)
    meta, body = case("orphan")
    entry.write(os.path.join(store, "topics", "notification-permission", "orphan.md"), meta, body)
    with pytest.raises(entry.EntryError, match="has no topics/notification-permission.md"):
        entry.store_entries(store)
    write_topic(store)
    assert [rel for rel, _, _ in entry.store_entries(store)] == [
        "topics/notification-permission.md", "topics/notification-permission/orphan.md"]
    entry.write(os.path.join(store, "lessons", "stray.md"), *case("stray"))
    with pytest.raises(entry.EntryError, match="belongs in topics/notification-permission/"):
        entry.store_entries(store)


# How recall delivers a topic

def notification_store(store):
    write_topic(store)
    write_case(store, "android-13-plus", when={"paths": ["**/notification/Permission.kt"],
                                               "errors": ["SecurityException: POST_NOTIFICATIONS"]})
    write_case(store, "below-android-13", when={"paths": ["**/legacy/*.kt"]})
    write_lesson(store, "flat-lesson", {"paths": ["**/notification/*.kt"]})


# Replayed over 597 recorded toolbox Briefs, 2026-12-07: printing each topic's summary, each matched case's
# summary and the unmatched cases made the section 3.9 times as long as the eight summary lines it replaced
# (295 -> 1150 words). The owner chose the rule and the paths only: the topic file lists its other cases.
def test_a_matched_case_brings_its_topic_rule_and_only_the_paths(tmp_path):
    store = str(tmp_path)
    notification_store(store)
    lines = match.render(match.recall_slots(store, paths=["app/notification/Permission.kt"]))
    assert lines[0] == ("- `.harness/knowledge/topics/notification-permission.md` — topic "
                        "(matched: path app/notification/Permission.kt)")
    assert lines[1] == "  Rule: Check the permission before posting; ask at most once per session."
    assert lines[2] == ("- `.harness/knowledge/topics/notification-permission/android-13-plus.md` — case "
                        "(matched: path app/notification/Permission.kt)")
    assert lines[3].startswith("- `.harness/knowledge/lessons/flat-lesson.md` — lesson — ")
    assert len(lines) == 4
    assert not any("below-android-13" in line for line in lines)  # an unmatched case is not printed


def test_a_topic_the_task_names_applies_whole_without_a_matching_file(tmp_path):
    store = str(tmp_path)
    notification_store(store)
    assert match.render(match.recall_slots(store, paths=["README.md"])) == [
        "(no entry matches this task's files or error)"]
    lines = match.render(match.recall_slots(store, paths=["README.md"], topics=["notification-permission"]))
    assert lines[0].endswith("— topic (matched: topic named by the task)")
    assert len(lines) == 2  # the topic and its rule; no case matched
    # An unknown topic name is ignored rather than failing the dispatch.
    assert match.recall_slots(store, paths=[], topics=["no-such-topic"]) == []


def test_an_error_match_comes_first_and_a_named_topic_before_a_path_match(tmp_path):
    store = str(tmp_path)
    notification_store(store)
    write_topic(store, "public-api-docs", summary="Docs follow a public API change")
    write_case(store, "doc-lists", "public-api-docs", when={"paths": ["docs/API.md"]})
    slots = match.recall_slots(store, paths=["app/notification/Other.kt"], topics=["public-api-docs"])
    assert [s[2]["id"] for s in slots] == ["public-api-docs", "flat-lesson"]
    slots = match.recall_slots(store, paths=["docs/API.md"], topics=["public-api-docs"],
                               error="java.lang.SecurityException: POST_NOTIFICATIONS denied")
    assert [s[2]["id"] for s in slots] == ["notification-permission", "public-api-docs"]


def test_topics_take_at_most_four_of_the_eight_slots(tmp_path):
    store = str(tmp_path)
    for n in range(6):
        write_topic(store, f"topic-{n}")
        write_case(store, f"case-{n}", f"topic-{n}", when={"paths": ["app/A.kt"]})
    for n in range(6):
        write_lesson(store, f"lesson-{n}", {"paths": ["app/A.kt"]})
    slots = match.recall_slots(store, paths=["app/A.kt"])
    assert len(slots) == match.RECALL_LIMIT
    assert sum(1 for s in slots if s[0] == "topic") == match.TOPIC_LIMIT


def test_the_digest_counts_the_topic_and_its_matched_cases_not_the_listed_ones(tmp_path):
    store = str(tmp_path)
    notification_store(store)
    section = "\n".join(match.render(match.recall_slots(store, paths=["app/notification/Permission.kt"])))
    assert digest.RECALLED.findall(section) == ["notification-permission", "android-13-plus", "flat-lesson"]


def test_a_flat_store_prints_exactly_what_it_printed_before(tmp_path):
    store = str(tmp_path)
    write_lesson(store, "a-lesson", {"paths": ["app/*.kt"]})
    found = match.recall(store, paths=["app/A.kt"])
    before = [f"- `{rel}` — {meta['kind']} — {meta['summary']} (matched: {'; '.join(reasons)})"
              for rel, meta, reasons in found]
    assert match.render(match.recall_slots(store, paths=["app/A.kt"])) == before


def test_the_port_takes_topics(tmp_path, capsys):
    store = str(tmp_path)
    notification_store(store)
    assert knowledge.main(["knowledge.py", "recall", store, "--paths", "README.md",
                           "--topics", "`notification-permission`, -"]) == 0
    assert "  Rule: Check the permission" in capsys.readouterr().out
    assert match.parse_topics("-") == []
    assert match.parse_topics("`a-b`, c d") == ["a-b", "c", "d"]


# PROJECT.md, the port's add, confidence

def test_project_md_lists_topics_and_leaves_their_cases_out_of_the_knowledge_index(tmp_path):
    store = str(tmp_path)
    notification_store(store)
    text = project.render(store)
    assert "## Topics" in text
    assert "- `notification-permission` — Notifications: check before posting — 2 case(s)" in text
    index = text.split("## Knowledge index", 1)[1]
    assert "flat-lesson" in index and "android-13-plus" not in index


def test_add_files_a_case_in_its_topic_folder_only_once_the_topic_exists(tmp_path):
    store = str(tmp_path)
    write_lesson(store, "flat-lesson", {"paths": ["x.kt"]})
    draft = tmp_path / "draft.md"
    draft.write_text(entry.dump(*case("android-13-plus")), encoding="utf-8")
    with pytest.raises(entry.EntryError, match="file the topic first"):
        knowledge.add(store, str(draft))
    write_topic(store)
    path, action = knowledge.add(store, str(draft))
    assert (os.path.relpath(path, store).replace("\\", "/"), action) == (
        "topics/notification-permission/android-13-plus.md", "added")


def test_confidence_scores_cases_by_their_folder_and_gives_a_retire_candidate_its_evidence(tmp_path):
    store = str(tmp_path)
    write_topic(store)
    write_case(store, "android-13-plus", when={"paths": ["app/notification/P.kt"], "errors": ["boom"]},
               confidence={"used": 4, "helped": 0}, evidence={"errors": 9, "sessions": 5})
    digests = [{"subagents": [{"recalled": ["android-13-plus", "notification-permission"]}],
                "errors": [{"key": "boom", "sample": "boom"}], "files_written": [], "knowledge_read": []}]
    scored = confidence.score(store, digests, date="2026-12-07")
    assert scored["confidence"] == [{"folder": "topics/notification-permission", "id": "android-13-plus",
                                     "used": 1, "helped": 0, "date": "2026-12-07"}]
    (candidate,) = scored["retire_candidates"]
    assert candidate["evidence"] == {"errors": 9, "sessions": 5}


# What the dream writes

def test_apply_writes_a_topic_and_its_case_in_one_pass(tmp_path):
    store = str(tmp_path)
    t_meta, t_body = topic()
    c_meta, c_body = case("android-13-plus")
    apply.apply(store, {"write": [{"folder": "topics/notification-permission", "meta": c_meta, "body": c_body},
                                  {"folder": "topics", "meta": t_meta, "body": t_body}]})
    assert [rel for rel, _, _ in entry.store_entries(store)] == [
        "topics/notification-permission.md", "topics/notification-permission/android-13-plus.md"]


def test_apply_refuses_a_case_without_its_topic_or_in_another_topics_folder(tmp_path):
    store = str(tmp_path)
    c_meta, c_body = case("android-13-plus")
    with pytest.raises(entry.EntryError, match="neither in the store nor in this pass"):
        apply.apply(store, {"write": [{"folder": "topics/notification-permission", "meta": c_meta,
                                       "body": c_body}]})
    with pytest.raises(entry.EntryError, match="cannot go in topics/other/"):
        apply.apply(store, {"write": [{"folder": "topics/other", "meta": c_meta, "body": c_body}]})
    assert not os.path.exists(os.path.join(store, "topics"))


def test_a_lesson_regrouped_into_a_topic_moves_with_its_history(tmp_path):
    store = str(tmp_path)
    old = {"id": "android-13-plus", "kind": "lesson", "tier": "repository", "status": "accepted",
           "summary": "old summary", "author": "human", "when": {"paths": ["**/notification/*.kt"]},
           "sources": [{"session": "s1"}], "confidence": {"used": 7, "helped": 6}}
    entry.write(os.path.join(store, "lessons", "android-13-plus.md"), old, "P4 again. " + "log " * 300)
    t_meta, t_body = topic()
    c_meta, c_body = case("android-13-plus", sources=old["sources"], confidence=old["confidence"])
    write = {"folder": "topics/notification-permission", "meta": c_meta, "body": c_body}
    with pytest.raises(entry.EntryError, match="needs 'moved_from'"):
        apply.apply(store, {"write": [write, {"folder": "topics", "meta": t_meta, "body": t_body}]})
    apply.apply(store, {"write": [dict(write, moved_from="lessons"),
                                  {"folder": "topics", "meta": t_meta, "body": t_body}]})
    assert not os.path.exists(os.path.join(store, "lessons", "android-13-plus.md"))
    meta, body = entry.load(os.path.join(store, "topics", "notification-permission", "android-13-plus.md"))
    assert (meta["author"], meta["confidence"], meta["sources"]) == ("human", {"used": 7, "helped": 6},
                                                                      [{"session": "s1"}])
    assert "P4 again" not in body


# Links between topics (owner, 2026-12-07, option A): a topic names, in "related", up to three topics a reader
# of it must also follow. One way, topic to topic. The Brief prints their ids after the rule, never their rules.

def links_store(store):
    notification_store(store)
    write_topic(store, "permission-sheet-once-per-session", summary="One permission sheet per session")
    write_topic(store, "notification-opens-a-cold-start", summary="A notification opens a cold start")


def test_a_topic_names_up_to_three_other_topics_and_a_case_names_none():
    assert entry.validate(*topic(related=["a-topic", "b-topic", "c-topic"])) == []
    assert any("over 3" in p for p in entry.validate(*topic(related=["a", "b", "c", "d"])))
    assert any("the topic itself" in p for p in entry.validate(*topic(related=["notification-permission"])))
    assert any("twice" in p for p in entry.validate(*topic(related=["a-topic", "a-topic"])))
    assert any("list of topic ids" in p for p in entry.validate(*topic(related="a-topic")))
    assert any("only a topic has 'related'" in p for p in entry.validate(*case("x-case", related=["a-topic"])))


def test_recall_prints_the_related_ids_after_the_rule_and_skips_a_topic_not_accepted(tmp_path):
    store = str(tmp_path)
    links_store(store)
    write_topic(store, "draft-topic", status="proposed")
    write_topic(store, related=["permission-sheet-once-per-session", "draft-topic",
                                "notification-opens-a-cold-start"])
    lines = match.render(match.recall_slots(store, paths=["app/notification/Permission.kt"]))
    assert lines[1].startswith("  Rule: ")
    assert lines[2] == "  Related: permission-sheet-once-per-session, notification-opens-a-cold-start"
    assert lines[3].startswith("- `.harness/knowledge/topics/notification-permission/android-13-plus.md`")
    # Names only: the related topics are not delivered, so the digest does not count them as used.
    assert not any(line.startswith("- `.harness/knowledge/topics/permission-sheet") for line in lines)


def test_project_md_shows_a_topics_links(tmp_path):
    store = str(tmp_path)
    links_store(store)
    write_topic(store, related=["permission-sheet-once-per-session"])
    assert ("- `notification-permission` — Notifications: check before posting — 2 case(s)"
            " · related: permission-sheet-once-per-session") in project.render(store)


def test_apply_refuses_a_link_to_no_live_topic_and_a_retire_that_leaves_one(tmp_path):
    store = str(tmp_path)
    links_store(store)
    t_meta, t_body = topic(related=["no-such-topic"])
    with pytest.raises(entry.EntryError, match="'no-such-topic' is not a live topic"):
        apply.apply(store, {"write": [{"folder": "topics", "meta": t_meta, "body": t_body}]})
    t_meta, t_body = topic(related=["permission-sheet-once-per-session"])
    apply.apply(store, {"write": [{"folder": "topics", "meta": t_meta, "body": t_body}]})
    retire = {"folder": "topics", "id": "permission-sheet-once-per-session", "because": "merged"}
    with pytest.raises(entry.EntryError, match="not a live topic"):
        apply.apply(store, {"retire": [retire]})
    # Retiring it and repointing the link in the same pass is fine.
    t_meta, t_body = topic(related=["notification-opens-a-cold-start"])
    apply.apply(store, {"retire": [retire], "write": [{"folder": "topics", "meta": t_meta, "body": t_body}]})


def test_add_refuses_a_topic_draft_whose_link_names_no_topic(tmp_path):
    store = str(tmp_path)
    links_store(store)
    draft = tmp_path / "draft.md"
    draft.write_text(entry.dump(*topic("new-topic", related=["missing-topic"])), encoding="utf-8")
    with pytest.raises(entry.EntryError, match="'missing-topic' is not a live topic"):
        knowledge.add(store, str(draft))
    draft.write_text(entry.dump(*topic("new-topic", related=["notification-permission"])), encoding="utf-8")
    assert knowledge.add(store, str(draft))[1] == "added"
