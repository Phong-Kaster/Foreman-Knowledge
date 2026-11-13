"""The two tiers stay apart: an organisation entry cannot carry one repository's specifics, and a
repository pass keeps its report in the repository, in parts that cannot be confused."""
import os

import pytest

import apply
import entry

ORG = {"id": "regression-test-fails-first", "kind": "lesson", "tier": "organisation",
       "status": "accepted", "summary": "A regression test must fail on the original bug first",
       "when": {"paths": ["**/src/test/**"], "tasks": ["fix a bug"]}, "author": "dreaming"}
BODY = "**Never** call a bug fixed by a test that never failed on the bug; instead run it red first."


def test_a_generic_organisation_entry_is_valid():
    assert entry.validate(ORG, BODY) == []


@pytest.mark.parametrize("change, body, problem", [
    ({"cites": ["app/src/main/java/com/phongkaster/kanso/data/edit/edit/ToneCurve.kt:143"]}, BODY, "file:line"),
    ({"commits": ["06ceef3"]}, BODY, "commits"),
    ({"when": {"paths": ["app/src/test/java/**"]}}, BODY, "one repository's path"),
    ({}, BODY + " As in app/src/main/java/com/phongkaster/kanso/ui/tool/CurvesPanel.kt.", "source path"),
])
def test_an_organisation_entry_with_one_repository_in_it_is_refused(change, body, problem):
    assert any(problem in item for item in entry.validate(dict(ORG, **change), body))


def test_a_library_name_is_not_mistaken_for_a_repository():
    body = "Import `com.google.android.material.button.MaterialButton`, not the AppCompat one."
    assert entry.validate(ORG, body) == []


def test_an_organisation_solution_needs_no_commits():
    assert entry.validate(dict(ORG, kind="solution"), "1. Write the failing test.") == []


def test_the_repository_report_lives_in_the_repository_in_three_parts(tmp_path):
    lesson = dict(ORG, tier="repository", id="kanso-lesson", when={"tasks": ["add a Curves channel"]})
    decisions = {"write": [{"folder": "lessons", "meta": lesson, "body": BODY}],
                 "report": {"organisation_candidates": ["A regression test must fail on the bug first"],
                            "foreman_suggestions": ["The read guard refuses test-edits.md"]}}
    text = apply.apply(str(tmp_path), decisions, "Kanso", date="2026-11-13")
    with open(os.path.join(tmp_path, "dreaming", "2026-11-13.md"), encoding="utf-8") as handle:
        assert handle.read() == text
    written = text.index("## Written to Kanso (true only here)")
    organisation = text.index("## For the organisation")
    foreman = text.index("## For Foreman")
    assert written < text.index("kanso-lesson") < organisation < foreman


def test_the_report_names_why_each_task_needed_a_second_attempt(tmp_path):
    decisions = {"report": {"retry_causes": [
        {"task": "T-002", "cause": "not_delivered", "entry": "kdoc-author-tag-on-every-function",
         "why": "Reviewer blocked on missing @author"}]}}
    text = apply.apply(str(tmp_path), decisions, "Proving Ground", date="2026-11-13")
    assert "## Why tasks needed a second attempt" in text
    assert "- T-002: not_delivered (kdoc-author-tag-on-every-function) — Reviewer blocked on missing @author" in text
