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


def test_kdoc_author_flags_a_function_without_it():
    assert [line for line, _ in checks.kdoc_author("K.kt", KEYPAD)] == [23]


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
