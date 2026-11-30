"""entry.py: an invalid entry is refused before it is written; a valid one round-trips."""
import os

import pytest

import entry

VALID = {"id": "tool-enum-when", "kind": "lesson", "tier": "repository", "status": "accepted",
         "summary": "Adding an enum value breaks every `when` over it",
         "when": {"errors": ["'when' expression must be exhaustive"]}, "author": "dreaming"}
BODY = "**Never** add an enum value without its `when` branches, because the build stops."


def test_a_valid_entry_round_trips(tmp_path):
    path = os.path.join(tmp_path, "lessons", "tool-enum-when.md")
    entry.write(path, dict(VALID), BODY)
    meta, body = entry.load(path)
    assert meta == VALID
    assert body == BODY


def test_the_frontmatter_is_json_between_fences(tmp_path):
    text = entry.dump(VALID, BODY)
    assert text.startswith("---\n{\n")
    assert entry.parse(text) == (VALID, BODY)


@pytest.mark.parametrize("change, problem", [
    ({"kind": "rule"}, "'kind'"),
    ({"id": "Not Kebab"}, "kebab-case"),
    ({"summary": "two\nlines"}, "'summary'"),
    ({"when": {}}, "at least one non-empty trigger"),
    ({"when": {"files": ["x"]}}, "only errors, paths, tasks"),
    ({"status": "retired"}, "retired_because"),
    ({"kind": "solution"}, "'commits'"),
    ({"constraint": True}, "integer 'order'"),
    ({"scope": ["ads"]}, "only an organisation entry has a 'scope'"),
    ({"tier": "organisation", "scope": []}, "non-empty list of kebab-case"),
    ({"tier": "organisation", "scope": "ads"}, "non-empty list of kebab-case"),
    ({"tier": "organisation", "scope": ["Rewarded Ads"]}, "non-empty list of kebab-case"),
])
def test_a_broken_entry_names_what_is_wrong(change, problem):
    meta = dict(VALID, **change)
    assert any(problem in item for item in entry.validate(meta, BODY))


def test_an_entry_without_when_is_refused_unless_it_is_a_constraint():
    meta = {key: value for key, value in VALID.items() if key != "when"}
    assert any("missing 'when'" in item for item in entry.validate(meta, BODY))
    assert entry.validate(dict(meta, constraint=True, order=1), BODY) == []


def test_a_constraint_must_be_a_lesson():
    meta = dict(VALID, kind="episode", constraint=True, order=1)
    assert any("only a lesson" in item for item in entry.validate(meta, BODY))


def test_write_refuses_and_writes_nothing(tmp_path):
    path = os.path.join(tmp_path, "tool-enum-when.md")
    with pytest.raises(entry.EntryError):
        entry.write(path, dict(VALID, kind="rule"), BODY)
    assert not os.path.exists(path)


def test_the_id_must_match_the_file_name(tmp_path):
    with pytest.raises(entry.EntryError, match="does not match the file name"):
        entry.write(os.path.join(tmp_path, "other-name.md"), dict(VALID), BODY)


def test_a_body_over_the_limit_is_refused():
    assert any("split it" in item for item in entry.validate(VALID, "x" * (entry.BODY_MAX + 1)))


def test_the_seed_entries_are_valid():
    root = os.path.join(os.path.dirname(__file__), "..", "..", "..", "entries")
    loaded = entry.load_all(root)
    assert len(loaded) >= 5
    assert all(meta["tier"] == "organisation" for _, meta, _ in loaded)


def test_an_organisation_entry_may_name_its_scopes():
    meta = dict(VALID, tier="organisation", when={"paths": ["**/*Reward*.kt"]}, scope=["ads", "media3"])
    assert entry.validate(meta, BODY) == []
