"""apply.py: all or nothing; retire and score keep the entry; PROJECT.md follows."""
import os

import pytest

import apply
import entry

LESSON = {"id": "tool-enum-when", "kind": "lesson", "tier": "repository", "status": "accepted",
          "summary": "Adding an enum value breaks every `when`", "author": "dreaming",
          "when": {"errors": ["'when' expression must be exhaustive"]}}


def test_one_invalid_entry_writes_nothing(tmp_path):
    decisions = {"write": [{"folder": "lessons", "meta": LESSON, "body": "b"},
                           {"folder": "lessons", "meta": dict(LESSON, id="bad", when={}), "body": "b"}]}
    with pytest.raises(entry.EntryError, match="nothing written"):
        apply.apply(str(tmp_path), decisions)
    assert not os.path.exists(tmp_path / "lessons")


def test_a_kind_in_the_wrong_folder_is_refused(tmp_path):
    with pytest.raises(entry.EntryError, match="cannot go in episodes"):
        apply.apply(str(tmp_path), {"write": [{"folder": "episodes", "meta": LESSON, "body": "b"}]})


def test_write_retire_and_score(tmp_path):
    store = str(tmp_path)
    apply.apply(store, {"write": [{"folder": "lessons", "meta": LESSON, "body": "b"}]})
    text = apply.apply(store, {"confidence": [{"folder": "lessons", "id": "tool-enum-when",
                                               "used": 1, "helped": 1, "date": "2026-11-13"}]})
    assert "Scored (1)" in text
    meta, _ = entry.load(os.path.join(store, "lessons", "tool-enum-when.md"))
    assert meta["confidence"] == {"used": 1, "helped": 1, "last_confirmed": "2026-11-13"}
    apply.apply(store, {"retire": [{"folder": "lessons", "id": "tool-enum-when", "because": "enum removed"}]})
    meta, _ = entry.load(os.path.join(store, "lessons", "tool-enum-when.md"))
    assert (meta["status"], meta["retired_because"]) == ("retired", "enum removed")
    with open(os.path.join(store, "PROJECT.md"), encoding="utf-8") as handle:
        assert "tool-enum-when" not in handle.read()


def test_an_entry_edited_and_scored_in_one_pass_keeps_the_edit(tmp_path):
    store = str(tmp_path)
    apply.apply(store, {"write": [{"folder": "lessons", "meta": LESSON, "body": "old"}]})
    apply.apply(store, {"write": [{"folder": "lessons", "meta": LESSON, "body": "new"}],
                        "confidence": [{"folder": "lessons", "id": "tool-enum-when", "used": 2, "helped": 0}]})
    meta, body = entry.load(os.path.join(store, "lessons", "tool-enum-when.md"))
    assert body == "new"
    assert meta["confidence"]["used"] == 2


def test_an_entry_the_owner_wrote_stays_the_owners_when_dreaming_edits_it(tmp_path):
    store = str(tmp_path)
    apply.apply(store, {"write": [{"folder": "lessons", "meta": dict(LESSON, author="human"), "body": "b"}]})
    apply.apply(store, {"write": [{"folder": "lessons", "meta": dict(LESSON, author="dreaming"), "body": "b2"}]})
    meta, body = entry.load(os.path.join(store, "lessons", "tool-enum-when.md"))
    assert (meta["author"], body.strip()) == ("human", "b2")
