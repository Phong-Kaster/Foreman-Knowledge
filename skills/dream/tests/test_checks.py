"""checks.py and `knowledge.py check`: a learned rule fails in the lines a Worker added, and only there."""
import os
import subprocess

import checks
import entry
import knowledge

KEYPAD = """package x

/**
 * The keypad.
 * @author Phong-Kaster
 */
@Composable
fun CalculatorKeypad(onKey: (Key) -> Unit) {
    Row(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
        Key(onClick = { onKey(Key.One) }, content = { Text(text = "1") })
    }
    Column(modifier = Modifier, content = {
        val total = keys.sumOf { it.width }
    })
    if (ready) {
        when (state) {
            else -> {}
        }
    }
    val handler = { key: Key -> onKey(key) }
}

fun helper(): Int {
    return 1
}
"""


def test_trailing_lambda_finds_the_real_shapes_and_not_the_lookalikes():
    lines = [line for line, _ in checks.trailing_lambda("K.kt", KEYPAD)]
    # Row(...) { and keys.sumOf { are trailing lambdas; fun, if, when, '-> {}', '= {' and 'content = {' are not.
    assert lines == [9, 13]


# Shapes from real code: the two the music run's Workers handed in unseen (MusicFragment.kt:178,
# MusicTrackRow.kt:60, Foreman-Proving-Ground 8bab310), and the lookalikes Kanso and androidx hold.
MULTILINE = """@Composable
private fun MusicTopBar(
    onBack: () -> Unit = {},
) {
    Box(
        modifier = Modifier
            .fillMaxWidth()
            .padding(16.dp)
    ) {
        Icon()
    }
}
class HomeViewModel(
    private val repository: Repository,
) : ViewModel() {
}
public actual class Properties(
    val secure: Boolean = true,
) {
}
internal class Element(
    val color: Color,
) :
    BaseElement<Node>(
        color = color,
    ) {
}
fun size() = cached
    ?: withContext(dispatcher) { compute() }
fun label(
    onBack: () -> Unit, /* a ) here and a ( here */
) {
}
"""


def test_trailing_lambda_follows_a_call_across_lines_and_skips_declarations():
    found = checks.trailing_lambda("M.kt", MULTILINE)
    assert [line for line, _ in found] == [9, 29]
    assert "after `Box`" in found[0][1] and "after `withContext`" in found[1][1]


COMMENTED = '''package x

/**
 * The keypad.
 */
fun keypad() {
    val site = "https://example.com" // the site
    val deep = "${map["a//b"]} // text"
    val quote = '"'
    /* outer /* inner */ still */ val done = 1
    val raw = """ // raw ${one("//")} /* text */ """"
    val last = 2
}
'''


def test_no_comment_finds_every_kotlin_comment_and_nothing_inside_a_string():
    assert [line for line, _ in checks.no_comment("app/K.kt", COMMENTED)] == [4, 7, 10]
    assert checks.no_comment("docs/guide.md", "// not code") == []


def test_no_comment_reads_java_groovy_and_xml():
    java = 'class A {\n    String a = "${";\n    int b = 1; // one\n    /* x /* y */ int c = 2;\n}\n'
    assert [line for line, _ in checks.no_comment("A.java", java)] == [3, 4]
    groovy = "def url = 'https://x'\ndef two = 2 // two\n"
    assert [line for line, _ in checks.no_comment("build.gradle", groovy)] == [2]
    xml = '<a>\n    <!-- note\n         more -->\n    <b x="//"/>\n</a>\n'
    assert [line for line, _ in checks.no_comment("res/values/a.xml", xml)] == [2, 3]


def _store_with_no_comment(tmp_path):
    org = tmp_path / "repo" / ".harness" / "org" / "entries"
    entry.write(str(org / "code-style" / "no-comment.md"),
                {"id": "no-comment", "kind": "lesson", "tier": "organisation", "status": "accepted",
                 "summary": "No comment", "when": {"paths": ["**/*.kt"]}, "author": "human",
                 "check": "no_comment"}, "**Never** a comment.")
    return org


def test_no_comment_leaves_old_comments_alone_even_edited_around_or_moved(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    (repo / ".gitignore").write_text(".harness/\n", encoding="utf-8")
    (repo / "Old.kt").write_text("/** Old words. */\nfun old() {\n    val a = 1 // px\n}\n", encoding="utf-8")
    (repo / "Moved.kt").write_text("/** Kept. */\nfun moved() = 1\n", encoding="utf-8")
    _git(repo, "init", "-q")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", "base")
    org = _store_with_no_comment(tmp_path)
    (repo / "Old.kt").write_text("/** Old words. */\nfun old() {\n    val a = 2 // px\n}\n", encoding="utf-8")
    (repo / "Moved.kt").unlink()
    (repo / "Home.kt").write_text("/** Kept. */\nfun moved() = 1\n", encoding="utf-8")
    assert knowledge.check(str(tmp_path / "k"), str(org), str(repo)) == []
    (repo / "Old.kt").write_text("/** New words. */\nfun old() {\n    val a = 2 // px\n}\n", encoding="utf-8")
    assert [(p, n) for p, n, _, _ in knowledge.check(str(tmp_path / "k"), str(org), str(repo))] == [("Old.kt", 1)]


def test_no_comment_is_silent_only_in_files_the_owner_listed(tmp_path):
    repo = tmp_path / "repo"
    (repo / "api").mkdir(parents=True)
    _git(repo, "init", "-q")
    (repo / ".gitignore").write_text(".harness/\n", encoding="utf-8")
    org = _store_with_no_comment(tmp_path)
    for name in ("api/Public.kt", "Private.kt"):
        (repo / name).write_text("/** Words. */\nfun f() = 1\n", encoding="utf-8")
    (repo / ".harness" / "org" / "COMMENTS_ALLOWED").write_text("api/**/*.kt\n", encoding="utf-8")
    assert [p for p, _, _, _ in knowledge.check(str(tmp_path / "k"), str(org), str(repo))] == ["Private.kt"]


def test_an_entry_that_still_names_the_retired_kdoc_check_is_valid_and_reports_nothing():
    meta = {"id": "x", "kind": "lesson", "tier": "repository", "status": "accepted", "summary": "x",
            "when": {"paths": ["**/*.kt"]}, "author": "human", "check": "kdoc_author"}
    assert not any("'check'" in p for p in entry.validate(meta, "b"))
    assert checks.CHECKS["kdoc_author"]("K.kt", KEYPAD) == []


def _git(repo, *args):
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *args], cwd=repo, check=True,
                   capture_output=True)


def test_check_reports_only_added_lines_and_only_rules_with_a_check(tmp_path):
    repo = tmp_path / "repo"
    (repo / "src").mkdir(parents=True)
    old = "fun legacy() {\n    run {\n        go()\n    }\n}\n"
    (repo / "src" / "Old.kt").write_text(old, encoding="utf-8")
    _git(repo, "init", "-q")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", "base")
    (repo / "src" / "Old.kt").write_text(old + "fun added() {\n    apply {\n    }\n}\n", encoding="utf-8")
    (repo / "src" / "New.kt").write_text("fun fresh() {\n    also {\n    }\n}\n", encoding="utf-8")
    org = tmp_path / "org"
    entry.write(str(org / "code-style" / "no-trailing.md"),
                {"id": "no-trailing", "kind": "lesson", "tier": "organisation", "status": "accepted",
                 "summary": "No trailing lambda", "when": {"paths": ["**/*.kt"]}, "author": "human",
                 "check": "trailing_lambda"}, "**Never** a trailing lambda.")
    found = knowledge.check(str(tmp_path / "k"), str(org), str(repo))
    assert [(path, line) for path, line, _, _ in found] == [("src/New.kt", 2), ("src/Old.kt", 7)]
    assert knowledge.main(["knowledge.py", "check", str(tmp_path / "k"), "--org", str(org), "--repo", str(repo)]) == 1


def test_an_unknown_check_is_refused():
    meta = {"id": "x", "kind": "lesson", "tier": "repository", "status": "accepted", "summary": "x",
            "when": {"paths": ["**/*.kt"]}, "author": "human", "check": "nonsense"}
    assert any("'check'" in p for p in entry.validate(meta, "b"))


# The music run's T-001 lines verbatim (Foreman-Proving-Ground b9fc680, MusicFragment.kt:134, 178), and
# what must stay silent: a preview's sample text, an animation's label, a file-level sample, a test tag.
MUSIC_UI = '''@Composable
fun MusicScreen(playback: Playback) {
    val playLabel = if (playback.isPlaying) "Pause" else "Play"
    Row(content = {
        MusicControlButton(glyph = "|<", description = "Previous", onClick = {})
        Text(text = stringResource(R.string.next))
        Box(modifier = Modifier.testTag("music_next"))
        val scale by animateFloatAsState(targetValue = 1f, label = "buttonScale")
        Text("${playback.position} / ${playback.duration}")
    })
}

private val sampleTrack = Track(title = "Morning tone")

@PreviewLightDark
@Composable
private fun MusicScreenPreview() {
    Text("Sample title")
}

fun notComposable() = Track(title = "Plain data")
'''


def test_hardcoded_ui_string_finds_the_music_runs_labels_and_nothing_else():
    found = checks.hardcoded_ui_string("app/src/main/java/x/MusicFragment.kt", MUSIC_UI)
    assert [line for line, _ in found] == [3, 5]
    assert '"Pause"' in found[0][1] and '"Previous"' in found[1][1]
    assert checks.hardcoded_ui_string("app/src/test/java/x/MusicFragmentTest.kt", MUSIC_UI) == []


def test_string_in_every_locale_names_the_locale_that_lacks_a_new_string(tmp_path):
    res = tmp_path / "app" / "src" / "main" / "res"
    for folder, body in (("values", '<string name="play">Play</string>\n<string name="next">Next</string>\n'
                                     '<string name="app_id" translatable="false">x</string>'),
                         ("values-de", '<string name="play">Abspielen</string>'),
                         ("values-night", ""), ("values-v21", "")):
        (res / folder).mkdir(parents=True)
        (res / folder / "strings.xml").write_text(f"<resources>\n{body}\n</resources>\n", encoding="utf-8")
    path = "app/src/main/res/values/strings.xml"
    found = checks.string_in_every_locale(path, (res / "values" / "strings.xml").read_text(encoding="utf-8"),
                                          str(tmp_path))
    assert found == [(3, 'string "next" has no translation in values-de/strings.xml: add it there in the same change')]
    assert checks.string_in_every_locale(path, "<string name=\"x\">X</string>") == []  # no repository: silent


def test_check_skips_a_rule_outside_the_repository_scopes(tmp_path):
    repo = tmp_path / "repo"
    (repo / "src").mkdir(parents=True)
    _git(repo, "init", "-q")
    (repo / "src" / "New.kt").write_text("fun fresh() {\n    also {\n    }\n}\n", encoding="utf-8")
    org = tmp_path / "org" / "entries"
    entry.write(str(org / "code-style" / "no-trailing.md"),
                {"id": "no-trailing", "kind": "lesson", "tier": "organisation", "status": "accepted",
                 "summary": "No trailing lambda", "when": {"paths": ["**/*.kt"]}, "author": "human",
                 "check": "trailing_lambda", "scope": ["ads"]}, "**Never** a trailing lambda.")
    assert knowledge.check(str(tmp_path / "k"), str(org), str(repo)) == []
    assert knowledge.main(["knowledge.py", "check", str(tmp_path / "k"), "--org", str(org),
                           "--repo", str(repo)]) == 0
    assert [p for p, _, _, _ in knowledge.check(str(tmp_path / "k"), str(org), str(repo), {"ads"})] == ["src/New.kt"]
    assert knowledge.main(["knowledge.py", "check", str(tmp_path / "k"), "--org", str(org),
                           "--scopes", "ads", "--repo", str(repo)]) == 1
