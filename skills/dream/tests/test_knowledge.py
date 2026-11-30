"""knowledge.py: the three commands Foreman relies on keep their meaning (Foreman ADR-051)."""
import os

import entry
import knowledge

HAND_WRITTEN = "# PROJECT KNOWLEDGE\n\n## Constraints\n\n- **Never** one.\n- **Never** two.\n\n## Reference index\n"
DRAFT = """---
{"id": "enum-when", "kind": "lesson", "tier": "repository", "status": "accepted",
 "summary": "Adding an enum value breaks every when", "when": {"errors": ["must be exhaustive"]},
 "author": "engine"}
---
**Never** add an enum value without its `when` branches.
"""


def test_constraints_of_an_unconverted_repository_come_from_project_md(tmp_path):
    (tmp_path / "PROJECT.md").write_text(HAND_WRITTEN, encoding="utf-8")
    assert knowledge.constraints(str(tmp_path)) == ["**Never** one.", "**Never** two."]


def test_constraints_of_a_converted_repository_come_from_lessons_in_order(tmp_path):
    for order, ident in ((2, "b"), (1, "a")):
        entry.write(str(tmp_path / "lessons" / f"{ident}.md"),
                    {"id": ident, "kind": "lesson", "tier": "repository", "status": "accepted",
                     "summary": ident, "constraint": True, "order": order, "author": "engine"},
                    f"**Never** {ident}.")
    assert knowledge.constraints(str(tmp_path)) == ["**Never** a.", "**Never** b."]


def test_add_files_a_draft_and_regenerates_project_md(tmp_path):
    draft = tmp_path / "draft.md"
    draft.write_text(DRAFT, encoding="utf-8")
    store = tmp_path / "k"
    assert knowledge.main(["knowledge.py", "add", str(store), str(draft)]) == 0
    assert (store / "lessons" / "enum-when.md").exists()
    assert "lessons/enum-when.md" in (store / "PROJECT.md").read_text(encoding="utf-8")


def test_add_refuses_an_invalid_draft_and_writes_nothing(tmp_path, capsys):
    draft = tmp_path / "draft.md"
    draft.write_text(DRAFT.replace('"when": {"errors": ["must be exhaustive"]},', ""), encoding="utf-8")
    store = tmp_path / "k"
    assert knowledge.main(["knowledge.py", "add", str(store), str(draft)]) == 1
    assert "REFUSED" in capsys.readouterr().out
    assert not store.exists()


def test_add_refuses_organisation_knowledge(tmp_path):
    draft = tmp_path / "draft.md"
    draft.write_text(DRAFT.replace('"tier": "repository"', '"tier": "organisation"'), encoding="utf-8")
    assert knowledge.main(["knowledge.py", "add", str(tmp_path / "k"), str(draft)]) == 1


def test_a_new_constraint_goes_last(tmp_path):
    store = tmp_path / "k"
    entry.write(str(store / "lessons" / "first.md"),
                {"id": "first", "kind": "lesson", "tier": "repository", "status": "accepted",
                 "summary": "first", "constraint": True, "order": 7, "author": "engine"}, "**Never** first.")
    draft = tmp_path / "draft.md"
    draft.write_text(DRAFT.replace('"author": "engine"', '"author": "engine", "constraint": true'),
                     encoding="utf-8")
    knowledge.add(str(store), str(draft))
    assert knowledge.constraints(str(store)) == ["**Never** first.",
                                                 "**Never** add an enum value without its `when` branches."]


def test_recall_and_usage_errors(tmp_path, capsys):
    assert knowledge.main(["knowledge.py", "recall", str(tmp_path), "--paths", "a.kt"]) == 0
    assert "no entry matches" in capsys.readouterr().out
    assert knowledge.main(["knowledge.py", "nonsense"]) == 2


def test_add_refuses_a_hand_written_project_md_and_leaves_it_alone(tmp_path):
    (tmp_path / "PROJECT.md").write_text(HAND_WRITTEN, encoding="utf-8")
    draft = tmp_path / "draft.md"
    draft.write_text(DRAFT, encoding="utf-8")
    assert knowledge.main(["knowledge.py", "add", str(tmp_path), str(draft)]) == 1
    assert (tmp_path / "PROJECT.md").read_text(encoding="utf-8") == HAND_WRITTEN
    assert not (tmp_path / "lessons").exists()


def test_a_windows_1252_project_md_is_read_not_crashed_on(tmp_path):
    # Foreman-Proving-Ground's PROJECT.md, 2026-11-13: an em dash written as byte 0x97 by PowerShell 5.1.
    (tmp_path / "PROJECT.md").write_bytes(b"## Constraints\n\n- **Never** do X \x97 because Y.\n")
    assert knowledge.constraints(str(tmp_path)) == ["**Never** do X \u2014 because Y."]


def test_a_mixed_file_keeps_its_utf8_and_reads_only_the_stray_byte_as_windows_1252(tmp_path):
    # The real shape: UTF-8 em dashes, plus one byte 0x97 that PowerShell 5.1 wrote.
    (tmp_path / "PROJECT.md").write_bytes(
        "## Constraints\n\n- **Never** A \u2014 one.\n".encode("utf-8") + b"- **Never** B \x97 two.\n")
    assert knowledge.constraints(str(tmp_path)) == ["**Never** A \u2014 one.", "**Never** B \u2014 two."]


def test_mojibake_already_written_is_repaired_line_by_line():
    import entry as _entry
    assert _entry.repair_mojibake("A \u00e2\u20ac\u201d one\nplain \u2014 kept") == "A \u2014 one\nplain \u2014 kept"


def test_recall_honours_the_scopes_file_and_the_flag(tmp_path, capsys):
    org = tmp_path / "org" / "entries"
    entry.write(str(org / "ui" / "ad-badge.md"),
                {"id": "ad-badge", "kind": "lesson", "tier": "organisation", "status": "accepted",
                 "summary": "Rewarded-locked content wears an Ad badge", "when": {"paths": ["**/*Reward*.kt"]},
                 "author": "human", "scope": ["ads"]}, "**Always** the badge.")
    args = ["knowledge.py", "recall", str(tmp_path / "k"), "--org", str(org), "--paths", "a/RewardGate.kt"]
    assert knowledge.main(args) == 0
    assert "no entry matches" in capsys.readouterr().out
    (tmp_path / "org" / "SCOPES").write_text("ads\n", encoding="utf-8")
    assert knowledge.main(args) == 0
    assert "ad-badge" in capsys.readouterr().out
    assert knowledge.main(args + ["--scopes", ""]) == 0
    assert "no entry matches" in capsys.readouterr().out
