"""convert.py + project.py: a hand-written PROJECT.md becomes entries, and the regenerated file
carries exactly the same Constraints in the same order (plan P1's acceptance check)."""
import os

import convert
import entry
import project

# The shape of Kanso's PROJECT.md on 2026-11-13: Constraints split in two sections, a Repository
# class, a Reference index between them, multi-clause bullets with backticks and bold.
HAND_WRITTEN = """# PROJECT KNOWLEDGE

## Constraints

- **Never** add INTERNET or ACCESS_NETWORK_STATE to the app or leave one merged in, because the PRD says the app has no network; use `tools:node="remove"` — evidence: DoD 23.
- **Never** use `androidx.compose.material.` (Material 2) in `app`.

- **Never** drop `ndkVersion = "27.0.12077973"` from `app/build.gradle.kts` and `opencv/build.gradle`: AGP 9.4.1's default NDK is 28.2.13676358.

## Repository class

Product (real users rely on it; one initial skeleton long gone).

## Reference index

One line per topic under `.harness/knowledge/reference/`; open a topic only when your task touches it.

- `reference/run7-facts.md` — Run 7 facts: bootstrap, where photos live — read when touching: Run 7 work (tabs, tool screens).
- `reference/api-digest-1.md` — API digest part 1 (sections Opt, A, B, C) — read when a task calls those Material3 APIs.

## Constraints (continued)

- **Never** put a `horizontalScroll` Row, un-weighted, beside another control in one Row: it takes all the width (Curves' Reset vanished, D-004). Give it `weight(1f)` or its own row.
"""


def make(tmp_path):
    knowledge = os.path.join(tmp_path, "knowledge")
    os.makedirs(os.path.join(knowledge, "reference"))
    with open(os.path.join(knowledge, "PROJECT.md"), "w", encoding="utf-8") as handle:
        handle.write(HAND_WRITTEN)
    for name in ("run7-facts.md", "api-digest-1.md"):
        with open(os.path.join(knowledge, "reference", name), "w", encoding="utf-8") as handle:
            handle.write("# Facts\n\nbody\n")
    return knowledge


def test_constraints_are_read_across_both_sections_in_order():
    bullets = project.constraints_in(HAND_WRITTEN)
    assert len(bullets) == 4
    assert bullets[0].startswith("**Never** add INTERNET")
    assert bullets[3].startswith("**Never** put a `horizontalScroll`")


def test_conversion_keeps_every_constraint_verbatim_and_in_order(tmp_path):
    knowledge = make(tmp_path)
    lessons, topics = convert.convert(knowledge)
    assert (lessons, topics) == (4, 2)
    with open(os.path.join(knowledge, "PROJECT.md"), encoding="utf-8") as handle:
        regenerated = handle.read()
    assert project.compare(HAND_WRITTEN, regenerated) == []


def test_every_converted_lesson_is_a_valid_constraint(tmp_path):
    knowledge = make(tmp_path)
    convert.convert(knowledge)
    loaded = entry.load_all(os.path.join(knowledge, "lessons"))
    assert [meta["order"] for _, meta, _ in sorted(loaded, key=lambda x: x[1]["order"])] == [1, 2, 3, 4]
    assert all(meta["constraint"] and meta["kind"] == "lesson" for _, meta, _ in loaded)


def test_the_reference_index_and_repository_class_survive_word_for_word(tmp_path):
    knowledge = make(tmp_path)
    convert.convert(knowledge)
    with open(os.path.join(knowledge, "PROJECT.md"), encoding="utf-8") as handle:
        regenerated = handle.read()
    assert "- `reference/run7-facts.md` — Run 7 facts: bootstrap, where photos live — read when " \
           "touching: Run 7 work (tabs, tool screens)." in regenerated
    assert "- `reference/api-digest-1.md` — API digest part 1 (sections Opt, A, B, C) — read when " \
           "a task calls those Material3 APIs." in regenerated
    assert "Product (real users rely on it; one initial skeleton long gone)." in regenerated


def test_a_changed_constraint_is_reported(tmp_path):
    changed = HAND_WRITTEN.replace("(Material 2)", "(Material Two)")
    assert project.compare(HAND_WRITTEN, changed) and project.compare(HAND_WRITTEN, changed)[0].startswith(
        "constraint 2 differs")


def test_only_accepted_entries_reach_project_md(tmp_path):
    knowledge = os.path.join(tmp_path, "knowledge")
    base = {"kind": "lesson", "tier": "repository", "summary": "s", "author": "dreaming",
            "when": {"tasks": ["add an editing tool"]}}
    entry.write(os.path.join(knowledge, "lessons", "kept.md"), dict(base, id="kept", status="accepted"), "b")
    entry.write(os.path.join(knowledge, "lessons", "gone.md"),
                dict(base, id="gone", status="retired", retired_because="cited file deleted"), "b")
    text = project.render(knowledge)
    assert "lessons/kept.md" in text
    assert "lessons/gone.md" not in text
    assert "when tasks: add an editing tool" in text


def test_conversion_keeps_every_other_section_word_for_word(tmp_path):
    knowledge = make(tmp_path)
    text = HAND_WRITTEN.replace("## Reference index", "## Toolchain\n\n- Build: `./gradlew assembleDebug` (verified)\n\n## Reference index")
    with open(os.path.join(knowledge, "PROJECT.md"), "w", encoding="utf-8") as handle:
        handle.write(text)
    convert.convert(knowledge)
    with open(os.path.join(knowledge, "PROJECT.md"), encoding="utf-8") as handle:
        regenerated = handle.read()
    assert "## Toolchain\n\n- Build: `./gradlew assembleDebug` (verified)" in regenerated
    assert "## Repository class\n\nProduct (real users rely on it; one initial skeleton long gone)." in regenerated


def test_a_reference_index_written_as_a_table_is_read_too(tmp_path):
    knowledge = make(tmp_path)
    table = ("## Reference index\n\n| Topic | Covers | Read when |\n|---|---|---|\n"
             "| `reference/run7-facts.md` | screens and navigation | a task adds a screen |\n")
    text = HAND_WRITTEN.replace(HAND_WRITTEN[HAND_WRITTEN.index("## Reference index"):
                                             HAND_WRITTEN.index("## Constraints (continued)")], table + "\n")
    with open(os.path.join(knowledge, "PROJECT.md"), "w", encoding="utf-8") as handle:
        handle.write(text)
    _, topics = convert.convert(knowledge)
    assert topics == 1
    with open(os.path.join(knowledge, "PROJECT.md"), encoding="utf-8") as handle:
        assert "- `reference/run7-facts.md` — screens and navigation — read when a task adds a screen" in handle.read()


# A dream pass rebuilt PROJECT.md from the entries and undid a person's edit to it, twice: the owner's
# "Galaxy A14 only" device ruling, written into the Photo-Edit-Toolbox store's PROJECT.md on 2026-12-03,
# came back as the old A13 line after P9's pass 2 and P6's pass 1, because its source entry still said A13.
def converted(tmp_path):
    knowledge = make(tmp_path)
    convert.convert(knowledge)
    return knowledge


def project_text(knowledge):
    with open(os.path.join(knowledge, "PROJECT.md"), encoding="utf-8") as handle:
        return handle.read()


def write_project(knowledge, text, newline="\n"):
    with open(os.path.join(knowledge, "PROJECT.md"), "w", encoding="utf-8", newline=newline) as handle:
        handle.write(text)


def test_a_generated_file_ends_in_its_fingerprint_and_regenerates_freely(tmp_path):
    knowledge = converted(tmp_path)
    first = project_text(knowledge)
    assert project.FINGERPRINT.search(first)
    assert project.hand_edits(knowledge) == []
    project.generate(knowledge)
    assert project_text(knowledge) == first


def test_a_hand_edited_constraint_stops_the_regeneration_and_names_its_entry(tmp_path):
    knowledge = converted(tmp_path)
    edited = project_text(knowledge).replace("in `app`.", "in `app` or `core`.")
    write_project(knowledge, edited)
    changes = project.hand_edits(knowledge)
    assert len(changes) == 1
    assert changes[0].startswith("constraint 2 reads")
    assert "lessons/" in changes[0] and changes[0].endswith(".md`")
    try:
        project.generate(knowledge)
        raise AssertionError("generate overwrote a hand edit")
    except project.HandEdited as error:
        assert "Write each change into its source" in str(error)
    assert project_text(knowledge) == edited  # nothing written


def test_discarding_hand_edits_is_explicit(tmp_path):
    knowledge = converted(tmp_path)
    write_project(knowledge, project_text(knowledge).replace("in `app`.", "in `app` or `core`."))
    project.generate(knowledge, discard_hand_edits=True)
    assert project.hand_edits(knowledge) == []
    assert "or `core`" not in project_text(knowledge)


def test_line_endings_changed_by_git_are_not_a_hand_edit(tmp_path):
    knowledge = converted(tmp_path)
    write_project(knowledge, project_text(knowledge), newline="\r\n")
    assert project.hand_edits(knowledge) == []


# Photo-Edit-Toolbox's store, 2026-12-04: the dream pass worked in a fresh checkout, where core.autocrlf=true
# gave repository.md CRLF line endings. render() pasted it with its 14 carriage returns, the fingerprint was taken
# over them, git stored the file as LF, and every later add or apply read the unchanged file as a hand edit.
def test_a_repository_md_with_crlf_line_endings_is_not_a_hand_edit_once_git_stores_it(tmp_path):
    knowledge = converted(tmp_path)
    repository = os.path.join(knowledge, "repository.md")
    with open(repository, encoding="utf-8") as handle:
        text = handle.read()
    with open(repository, "w", encoding="utf-8", newline="\r\n") as handle:
        handle.write(text)
    project.generate(knowledge)
    assert "\r" not in project.render(knowledge)
    write_project(knowledge, project_text(knowledge).replace("\r\n", "\n"))  # as git commits it
    assert project.hand_edits(knowledge) == []


def test_a_wrong_fingerprint_over_text_regeneration_would_not_change_is_not_a_hand_edit(tmp_path):
    knowledge = converted(tmp_path)
    write_project(knowledge, project.FINGERPRINT.sub(f"\n<!-- fingerprint sha256:{'0' * 64} -->\n",
                                                     project_text(knowledge)))
    assert project.hand_edits(knowledge) == []


# The R1 regroup of that store, 2026-12-07: apply passed its up-front check (the text was what regenerating
# writes), wrote 107 entries, then generate() checked again, found the old wrong fingerprint over text that no
# longer matched the new entries, and stopped with the entries written and PROJECT.md stale. add did the same.
def wrong_fingerprint(knowledge):
    write_project(knowledge, project.FINGERPRINT.sub(f"\n<!-- fingerprint sha256:{'0' * 64} -->\n",
                                                     project_text(knowledge)))


def a_draft(knowledge, tmp_path, identifier):
    lessons = sorted(os.listdir(os.path.join(knowledge, "lessons")))
    meta, body = entry.load(os.path.join(knowledge, "lessons", lessons[0]))
    meta = dict(meta, id=identifier, constraint=False, summary="a new lesson", when={"paths": ["app/**"]})
    meta.pop("order", None)
    return meta, body


def test_apply_on_a_store_with_a_wrong_fingerprint_writes_and_regenerates(tmp_path):
    import apply
    knowledge = converted(tmp_path)
    wrong_fingerprint(knowledge)
    meta, body = a_draft(knowledge, tmp_path, "a-new-lesson")
    apply.apply(knowledge, {"write": [{"folder": "lessons", "meta": meta, "body": body}]}, date="2026-12-07")
    assert "lessons/a-new-lesson.md" in project_text(knowledge)
    assert project.hand_edits(knowledge) == []


def test_add_on_a_store_with_a_wrong_fingerprint_writes_and_regenerates(tmp_path):
    import knowledge as port
    knowledge = converted(tmp_path)
    wrong_fingerprint(knowledge)
    meta, body = a_draft(knowledge, tmp_path, "a-new-lesson")
    draft = os.path.join(tmp_path, "a-new-lesson.md")
    entry.write(draft, meta, body)
    port.add(knowledge, draft)
    assert "lessons/a-new-lesson.md" in project_text(knowledge)
    assert project.hand_edits(knowledge) == []


def test_a_file_without_a_fingerprint_regenerates(tmp_path):
    knowledge = converted(tmp_path)
    write_project(knowledge, project.FINGERPRINT.sub("\n", project_text(knowledge)).replace("in `app`.", "anywhere."))
    assert project.hand_edits(knowledge) == []
    project.generate(knowledge)
    assert project.FINGERPRINT.search(project_text(knowledge))


def test_an_edit_outside_the_constraints_is_still_caught(tmp_path):
    knowledge = converted(tmp_path)
    write_project(knowledge, project_text(knowledge).replace("Product (real users", "Product (many users"))
    changes = project.hand_edits(knowledge)
    assert changes == ["a section outside the Constraints was changed (repository.md or a reference topic is its source)"]


def test_filing_a_draft_never_undoes_a_hand_edit(tmp_path):
    import knowledge as port
    knowledge = converted(tmp_path)
    edited = project_text(knowledge).replace("in `app`.", "in `app` or `core`.")
    write_project(knowledge, edited)
    draft = os.path.join(tmp_path, "a-new-lesson.md")
    lessons = sorted(os.listdir(os.path.join(knowledge, "lessons")))
    meta, body = entry.load(os.path.join(knowledge, "lessons", lessons[0]))
    meta = dict(meta, id="a-new-lesson", constraint=False, summary="a new lesson", when={"paths": ["app/**"]})
    meta.pop("order", None)
    entry.write(draft, meta, body)
    try:
        port.add(knowledge, draft)
        raise AssertionError("add overwrote a hand edit")
    except project.HandEdited:
        pass
    assert not os.path.exists(os.path.join(knowledge, "lessons", "a-new-lesson.md"))
    assert project_text(knowledge) == edited
