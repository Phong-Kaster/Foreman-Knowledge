# Kanso, first Dreaming Pass by hand (plan P4, 2026-11-13)

Run into a **scratch copy** of Kanso's `.harness/knowledge/`, never the live one: Foreman still edits
`PROJECT.md` by hand until its P5 lands, so a regenerated file would overwrite the engine's edits.

| | |
|---|---|
| Window | the last 7 days: 20 sessions (Kanso and its worktree folders), first-attempt rate 77.8% (7 of 9 tasks) |
| Analysts | 4 Sonnet subagents, one per batch of digests (≤ 55 KB each); ~420 k tokens in all — above the 250-300 k estimate |
| Orchestrator | Opus (the session that ran the pass), judging 21 findings and 16 Foreman suggestions |
| Writes | through `apply.py` only; afterwards 65 lessons (62 converted + 3 new), 5 episodes, 3 solutions, all valid |
| Defects found | one analyst returned invalid JSON (an unescaped `\(` from a `gh --jq` command); one noticed the digester kept a 20 k-character file dump as an error sample — now cut at 600 characters |

Every Solution's commits were checked: all ten are on Kanso's `main`. Every citation kept points at a
file that exists at HEAD.

What the pass did **not** do: merge or retire any of the 62 converted Constraints, or rename the
run-named reference topics. The analysts read sessions, not the store; consolidating the store needs
its own step in the orchestrator (an open point for P6).

Dreaming Pass
-------------

Added (11):
- lesson docs-and-kdoc-follow-behaviour-changes: Changing what a control does means fixing every README row, docs/features page, KDoc and comment that described it
- lesson enum-value-needs-every-when-branch: Adding a value to an enum (an editing tool, a Curves channel) breaks every `when` over it outside the slice
- lesson compose-test-imports-from-a-compiling-test: In a Compose/Robolectric test, copy imports from a test that already compiles; never guess them
- episode coercein-empty-range-in-curve-drag: Curves point drag crashed with IllegalArgumentException because coerceIn got lo > hi by one float ulp.
- episode neutral-curve-judged-by-table-not-point-list: isNeutral compared the point list, so an extra point on the diagonal counted as a change; a first fix was reverted.
- episode layout-test-must-fail-on-the-original-bug: T-006 (chips on one line, Reset visible) took three Worker attempts; its test was red for its own bad assertions, never for the bug.
- episode removed-symbol-breaks-compile-across-slices: Removing or moving a symbol in main code broke other files' compile until every slice landed
- episode colour-group-review-n8-n9-open-defects: Run 13 review findings N8 and N9 were recorded, not fixed, to keep Beautify pixels unchanged
- solution add-a-curves-channel: How a Curves feature phase was landed: model, panel, tests, README and docs, pictures.
- solution group-tools-in-the-edit-row: How the Edit row got a Colour group (RGB, HSL, Curves) with shared Back entry and slide, Beautify unchanged
- solution remove-a-curves-channel: How the Curves Lightness channel was removed cleanly (commit a9539a2)

Scored (1):
- lesson finish-phase-adds-edits-renames-removes: Never finish a Phase that adds, edits, renames or removes a test without appending each change, with its reason, to `.harness/run/evidence/test-edits.md`

Organisation candidates (for /dream org) (5):
- Never use lazy(LazyThreadSafetyMode.NONE) on a value read from both the UI thread and a render dispatcher (1 review finding)
- Never copy a production colour rule into its contrast test; call the real function (1 review finding)
- A regression test must fail on the original bug before the fix (T-006 took three attempts)
- Compose test APIs: copy imports from a compiling test (3 Workers, Kanso)
- gh release create failed with HTTP 422 'target_commitish is invalid' when publishing Kanso v0.3.0; the APK was not visible until it was fixed (1 interactive session)

Foreman suggestions (not Knowledge) (16):
- Workers repeatedly run chained or non-foreman-compile shell commands and are refused by the subagent shell guard (ADR-044); 12 refusals across 4 sessions. Consider putting the one allowed command in the Worker Brief verbatim.
- A Worker invoked foreman-compile.ps1 with a Git-Bash-mangled path (backslashes dropped, exit 127), four times in one agent.
- Read guard refuses whole-file reads of build logs, PROJECT.md (32 KB) and ISSUES.md (51 KB); agents hit it 7 times. Consider a PROJECT.md under the limit or a pointer in the Brief.
- Worker is denied reading .harness/run/evidence/test-edits.md (ADR-040) while the Constraint requires appending to it; likely root of the repeated missing-entry review blocks.
- Build log showed 'Output file write error --- out of disk space?' in test worker threads during testDebugUnitTest; evidence was inferred from BUILD SUCCESSFUL.
- Workers tried chained shell commands and were refused by the subagent shell guard (only foreman-compile.ps1 allowed); five Workers hit it in one run. Put the one-command rule in the Worker Brief.
- Read guard refuses whole-file reads of constraints-verbatim.md, ISSUES.md, PROJECT.md, EditToolRowTest.kt and diff patches; five agents hit it on constraints-verbatim.md alone. Brief the size or pre-split the file.
- Orchestrator Bash heredocs (python, cat >>) writing ISSUES.md and run13-facts.md were permission-denied; an analyst was denied reading .harness and a scratchpad path.
- Bash fork failure (Resource temporarily unavailable, exit 0xC000026B) in an Opus session on Windows.
- Workers hit the read guard on constraints-verbatim.md (75 lines, 28 KB) 11 times across 3 sessions, and reviewers on phaseN.diff 3 times; each refusal costs a call. Put the Constraints that apply to the task in the Brief, or give the guard message the Grep command to use.
- The subagent shell guard (ADR-044) refused Workers 12 times across 3 sessions: they chained commands or ran git/test. State in the Worker brief that only the compile wrapper, alone, is allowed.
- A Constraint tells Workers to append every test change to .harness/run/evidence/test-edits.md, but the read guard (ADR-040) refuses Workers reading it (2 times) and reviewers found the log incomplete in Phases 1 and 3. Have the Iteration write the log from the Workers' reported test changes, or let Workers read it.
- All three Phase reviewers could not tell whether a Worker or the Iteration edited docs/adr/*, baseline PNGs and strings (Constraints 29 and 32 reserve them for the Iteration), and reviewers cannot read .harness/run/TASKS. Give the reviewer the per-task file list, or mark in the diff which task made each edit.
- Two Bash commands failed with 'unexpected EOF while looking for matching quote' (quoting) and one subagent called the disabled Monitor tool.
- Android guard (ADR-048) refused two verifier commands in one session: a bare `adb ...` that is not devices/shell input, and `adb` inside a command substitution. The Verifier burned calls re-trying; the refusal text could name the exact allowed replacement (foreman-device.ps1 / android) per refused verb.
- Digest error clustering swallowed a whole assistant/file dump (a 'Exit code 1' sample carrying DECISIONS.md, ASSUMPTIONS.md, ISSUES.md and the full PROJECT.md text, ~20k chars); the cluster is noise, not an error. The digester should cap or drop samples that are file contents.

Dropped (1):
- edit-kdoc-by-reading-the-live-file: about how an agent uses its Edit tool, not about the code
