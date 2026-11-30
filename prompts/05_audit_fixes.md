<task>
Fix the accepted findings of the repository audit (prompts/04_audit_answer.md) that
belong to the agent: documentation, infrastructure and tests. Do not change the body
of any student kernel. Do not commit; the student reviews the diff and commits.
</task>

<context>
CodeTheorie 2026 programming assignment, Opgave 2 (Playfair). Read CLAUDE.md and
prompts/04_audit_answer.md first; the AUD numbers below refer to the audit. The audit
was made at commit 1003af6 ("WDD-A1 Template"). Since then the student has fixed the 8
ruff findings inside the kernel modules (AUD-4) and committed them, so `ruff check .`
should be clean before you start. Check that first and report it if it is not.

Layout: package `src/` (import name `src`, run with `python -m src.playfair …` from
the repository root), `src/scripts/`, `src/benchmarks/`, `docs/SPEC.md`, `dev_notes/`
(ASSUMPTIONS, TRAPCASES, DECISIONS, PLAN, OPENQ, ACTIVEQUEUE). The WDD-A1
restructuring (commit 1003af6) was done by Claude in a claude.ai chat at the student's
request, without a prompt file; the student applied and committed it as a patch. That
chat made three errors that you now repair: AUD-1, AUD-9 and AUD-10. The texts before
the restructuring are `git show 8934a12:ASSUMPTIONS.md` and
`git show 8934a12:DECISIONS.md`; restore wording from there verbatim and do not
reformulate the student's decisions.

Not yours (student only; do not touch and do not "help"): the bodies of the functions
marked `# STUDENT KERNEL` and the kernel findings AUD-4, AUD-12 (K17 part), AUD-13,
AUD-15 (K06 part) and AUD-28; the report (AUD-6) and its contents (AUD-24, AUD-25,
AUD-27, AUD-30); running `solve` on the real ciphertext. You may edit kernel
docstrings (stub territory) and module-level lines outside kernel bodies.

Student decisions for this prompt (2026-11-30):
- S-a: The result of Opgave 2 is `results/playfair-solve-Q-20240228/` (seed 20240228,
  `--filler Q`, default mode). `results/` stays git-ignored; do not commit result
  folders and do not change .gitignore for them.
- S-b: The README names the result by pointer only: folder, command, seed, language.
  Do not read or copy the key, keyword or plaintext from any result folder; from
  key.json use only `seed`, `parameters`, `language`, `runs`, `timing`,
  `reencrypt_ok`.
- S-c: The two amendment entries without an ID in dev_notes/DECISIONS.md get the IDs
  D13 ("4-gram minimum in the tests") and D14 ("Keyword verdicts"). The prefix
  distinguishes them from the trap cases `[S D13]`/`[S D14]`.
- S-d: The 60-run cap and the 20-minute target are the student's own targets and stay
  unchanged. Only the measurement of S04 is superseded; S04 gets a dated factual note.
- S-e: The top-level package keeps the name `src`; the README states honestly what
  `pip install -e .` does.
- S-f: D03 (per-n mass tolerance) is confirmed; SPEC follows DECISIONS and the code.
- S-g: dev_notes/TRAPCASES.md is source [S], with the same rank as
  dev_notes/ASSUMPTIONS.md (it was its §D). You may update CLAUDE.md and docs/SPEC.md
  as listed below; the student reviews the diff.
- S-h: AI_USAGE.md records the code-related agent work only. Do not add rows for the
  planning documents (CLAUDE.md, PLAN.md, docs/*) or for the prompt texts.

You run in Claude Code on the student's development machine (12 logical CPUs).
</context>

<sources>
CLAUDE.md, prompts/04_audit_answer.md (the findings, with file:line evidence),
dev_notes/*, docs/SPEC.md, README.md, AI_USAGE.md, the code and the tests, the
fields of results/*/key.json named in S-b and the `seconds` column of runs.csv, and
the git history. Line numbers in the audit refer to commit 1003af6; locate by
content. docs/PLAYFAIR_MODEL.md and docs/LANGUAGE_DATA.md are fixed input documents:
do not edit them. If a fix needs a decision that none of these sources states, stop
and ask; do not decide.
</sources>

<rules>
- Student kernels: the body of every `# STUDENT KERNEL` function (everything after its
  docstring) stays byte-identical to HEAD. Prove it at the end with a small throw-away
  script outside the repository that compares the 20 bodies between HEAD and the
  working tree.
- Never run `solve` on assignment/02-OPGAVE-playfair.txt. `check` on it is allowed.
- Student text stays as written: the answers in SPEC §15 and the decision texts in
  ASSUMPTIONS, TRAPCASES and DECISIONS. Where such text is outdated, add a dated note
  next to it ("Note (2026-11-30, prompt 05): …") instead of rewriting it. The only
  exceptions are the repairs A1–A3 below, which restore the student's original text.
- prompts/01–04 and every *_answer.md are history: do not edit them. Keep the
  historical rows of AI_USAGE.md as they are, except D1 below.
- Mark every changed place in docs/SPEC.md with "(change 05)".
- English; type hints; `ruff check .` clean; `pytest -m "not slow"` green.
- Infrastructure changes come with tests. Tests follow CLAUDE.md: no second
  implementation of a kernel anywhere in tests or fakes; no new kernel tests.
</rules>

<work>
A. Repairs of the WDD-A1 restructuring

A1 (AUD-1) dev_notes/TRAPCASES.md, D13 must read
   "In/Precondition: Decrypt `MTTBBNESWHTLMPTCUSGNBRPSOX` with the `PALMERSTON` square
   shifted one row down (an equivalent square)." and
   "Out/Postcondition: `LORDGRANVILXLESDINNERPARTY`".
   Then compare all 15 entries programmatically: for each n, In + " → " + Out must
   equal item n of `8934a12:ASSUMPTIONS.md` §D, whitespace-normalised. Report the
   result.
A2 (AUD-9) dev_notes/ASSUMPTIONS.md A5, B3, B4: move the clause that is now under
   "Analysis" back into "Decision", verbatim:
   "Decision: (a). Final language determination = display options, the user will
   check them themselves." (A5), "Decision: (a). The scoring during the search uses
   only first 600 letters." (B3), "Decision: (c). A seed is set via a command-line
   flag and applies to the entire program." (B4). Remove the then empty Analysis
   lines. No other change to ASSUMPTIONS.
A3 (AUD-10) dev_notes/DECISIONS.md:
   - headings "## D13 — 4-gram minimum in the tests (SPEC §11.7)" and
     "## D14 — Keyword verdicts (answer Q05)" (S-c). Add one sentence to the
     preamble: D13–D14 are amendments decided by the student during prompt 02.
     Update every place in the repository (except prompts/) that refers to these
     two amendments.
   - D03 "Change:": drop "(amended 2026-11-16, see below)"; the amendment is in the
     same entry.
   - D01 "Change:": the first line becomes "flat package at the repository root:
     `codetheorie/` until 2026-11-29, then `src/`"; keep the modification paragraph.
A4 (AUD-11) Stale paths and references:
   - CLAUDE.md: the paths `dev_notes/ASSUMPTIONS.md`, `docs/SPEC.md`,
     `dev_notes/DECISIONS.md`; the trap-case pointer becomes `dev_notes/TRAPCASES.md`
     (moved from ASSUMPTIONS.md §D, same IDs, cited `[S D#]`); "Sources of truth"
     item 2 becomes "`dev_notes/ASSUMPTIONS.md` and `dev_notes/TRAPCASES.md` (student
     decisions and trap cases)". No other change to the rules.
   - docs/SPEC.md header: [S] defined the same way. Q18 (student answer): a dated
     note, no rewrite.
   - README.md lines that cite "ASSUMPTIONS D…" or "`[S D#]` of ASSUMPTIONS.md" point
     to dev_notes/TRAPCASES.md. The reference lines in the docstrings of
     src/playfair/square.py (K01) and src/playfair/cipher.py (D13), and in the
     docstrings of tests/playfair/test_cli.py and tests/playfair/test_prepare.py,
     name TRAPCASES.
   - Then grep the repository (except prompts/, results/, data/ and .git/) for
     root-level paths `ASSUMPTIONS.md`, `SPEC.md`, `DECISIONS.md`, `PLAN.md` and
     `codetheorie/`, and fix the ones that are wrong paths, not history or a mention
     by file name. Keep these identifiers: schema `codetheorie.playfair.solve/1`,
     program name `codetheorie <version>`, seed material `codetheorie|`,
     `CodetheorieError`.

B. SPEC, DECISIONS and README

B1 (AUD-8, S-f) SPEC §6.1, the LD11 message of §6.2 and the §13 D03 row match
   `MASS_TOLERANCE` in src/common/langdata.py and the LD11 message the code prints.
   Add a dated note to DECISIONS D03 that SPEC has been updated.
B2 (AUD-20) SPEC §8.4 defines `terminated` as §3.9 does (every submitted task that
   is not in the run sequence: cancelled, terminated, or completed and discarded),
   consistent with src/common/orchestration.py.
B3 (AUD-32) SPEC §10.2.5 example: "of max 80" → "of max 60"; keep the example
   self-consistent.
B4 (AUD-5, S-a, S-b, S-e) README.md:
   - Replace the "Status" block with the current state: all 20 student kernels are
     written by the student (list in SPEC §1); the program works; AI-generated code is
     recorded in AI_USAGE.md.
   - Add a short "Result of Opgave 2" section: folder
     `results/playfair-solve-Q-20240228/` (git-ignored, kept on the development
     machine); the command that produces it, reconstructed from its key.json
     (`python -m src.playfair solve assignment/02-OPGAVE-playfair.txt --seed 20240228
     --filler Q --out results/playfair-solve-Q-20240228`); seed 20240228; the language
     from key.json; how to verify it with `python -m src.playfair check
     assignment/02-OPGAVE-playfair.txt --result results/playfair-solve-Q-20240228`.
     Run that `check` yourself and report its exit code. Nothing else from the result.
   - §1: one or two sentences: `pip install -e .` installs a top-level package named
     `src` (this project's import name), so use a dedicated virtual environment;
     normal use is `python -m src.playfair` from the repository root.
B5 (AUD-7, AUD-31, S-d) Runtimes:
   - Run `python -m src.benchmarks.bench_playfair --workers 12` once (it uses a
     synthetic ciphertext) and `pytest -m slow` once; record wall times.
   - Collect `timing` and `runs` from the key.json files of the six result folders
     (12 workers each, 2026-11-29).
   - Update README §6 (one run in one process; one run under load with 12 workers;
     best case; worst case = 60 runs; `pytest -m "not slow"`; `pytest -m slow`),
     SPEC §12.3 (measured values and their source folders; keep §12.2 as the
     prototype reference) and the Q17 note in SPEC §15 (a dated note). Cite them as
     measured on the development machine; say that results/ is not committed.
   - DECISIONS S04: a dated factual note: S04's measurement (≈ 238 s per run) was
     made before commit 8934a12 (rolling 4-gram index in K08); its folder
     results/playfair-20261117-211140/ no longer exists; the new measurements with
     their folders; the decision (60 runs, 20-minute target) is unchanged. Do not
     claim a cause for the speed-up beyond what the history shows.

C. Infrastructure and tests (no change to kernel bodies)

C1 (AUD-3) tests/fakes.py `fake_choose_language` must no longer compute the K10
   result from the scores. It returns a fixed language order supplied by the test (for
   example a parameter of `fake_kernels()` or a table such as `FAKE_LANGUAGE_ORDER`),
   filtered to the keys it is given. The fake-based tests keep their meaning (D14,
   D15, language order); each states the order it expects. Report every test whose
   setup changed. Make the module docstring true for every fake, and check the other
   fakes against the same rule.
C2 (AUD-12, infrastructure part) `validate_params` in src/playfair/solve.py rejects
   parameters with `round(t0 / t_step) < 1` with a UsageError (exit 2) that names
   `--t0` and `--t-step` and their values. One test.
C3 (AUD-15, infrastructure part) src/playfair/cli.py `check`: when the ValueError of
   `encrypt_prepared` has an empty message, the mismatch line omits the empty ": ".
   One test.
C4 (AUD-14) Delete the two obsolete "What changed (02b)" paragraphs from the K03 and
   K20 docstrings (src/playfair/prepare.py). The rest of the docstrings stays, and
   tests/test_guard.py passes.
C5 (AUD-16) `test_terminated_counts_discarded_speculative_tasks` asserts a real lower
   bound (for example sleeping fake workers, `workers=3`, `terminated >= 1`) or the
   exact discarded set. It must not be flaky: run it 20 times and report.
C6 (AUD-18) Ctrl-C with workers > 1: the pool workers ignore SIGINT (a worker
   initializer, composed with the existing `initializer` argument), so that only the
   main process handles the interrupt; a `BrokenProcessPool` that follows an
   interrupt becomes `RunInterrupted`. Result: exit 130 with the outputs of the
   completed runs and `"interrupted": true` (SPEC §8.4). Update SPEC §8.3/§8.4 where
   the mechanism is described. Test with a fake worker if it can be made reliable;
   otherwise describe the manual check you did.
C7 (AUD-17) Tests with fakes, no real search: (a) KeyboardInterrupt with
   `workers=1` → `RunInterrupted` with the completed results; `cmd_solve` writes the
   four files with `"interrupted": true` and returns 130; (b) `check --result DIR`
   on a directory written by a fake solve; (c) `-v` prints the per-step lines
   (`workers=1`).
C8 (AUD-19) Progress lines of speculative completions that are not (yet) part of the
   run sequence are labelled as such, and "best so far" counts only runs of the
   sequence. No change to key.json or runs.csv. Update SPEC §8.6 if it describes the
   progress line. One test.
C9 (AUD-21) A language whose runs all failed appears in the screen summary and in
   key.json `languages` as failed: no score, not passed to K10, placed after the
   ranked languages in configuration order. Update SPEC §8.6 and §10.2.5. One test.
C10 (AUD-22) `solve --out DIR`: if this call created DIR and an error occurs before
   any output is written, remove DIR again (only if it is empty). A DIR that existed
   before the call is never removed. Test both cases.

D. AI_USAGE.md (AUD-2, S-h)

D1 Prompt-03 row: the prompt column becomes `prompts/03_verification.md`.
D2 Add this row for the WDD-A1 restructuring, verbatim (one table row; the line
   breaks here are for readability only), directly after the prompt-03 row:
   | `src/**` (package renamed from `codetheorie/`; `benchmarks/` and `scripts/` moved
   into `src/`), `tests/**/*.py`, `tests/fixtures/SOURCES.md`, `pyproject.toml`,
   `.gitignore`, `README.md`, `docs/SPEC.md`, `dev_notes/*.md`, `src/README.md`,
   `tests/README.md`, `AI_USAGE.md` (File column) | Claude chat session (claude.ai) at
   the student's request; no prompt file | 2026-11-29 | WDD-A1 repository template,
   applied as a patch and committed by the student (commit 1003af6): `git mv` of
   files; import and path edits in code and tests (no kernel body changed); path
   edits in README and SPEC (§2 layout, D01 row); ASSUMPTIONS and DECISIONS
   reformatted into template entries; trap cases moved to dev_notes/TRAPCASES.md;
   template files added (OPENQ, ACTIVEQUEUE, src/README, tests/README, PLAN header).
   Three errors corrected by prompt 05 (AUD-1, AUD-9, AUD-10) |
D3 Add one row for the changes of this prompt (files, `prompts/05_audit_fixes.md`,
   date, short note) and one for prompts/05_audit_fixes_answer.md. Check that the row
   the audit added for prompts/04_audit_answer.md names `prompts/04_audit.md`.
</work>

<done_when>
1) Every item of <work> is done, or stopped with a question that names the missing
   decision.
2) The 20 kernel bodies are byte-identical to HEAD (script result in the answer).
3) The 15 trap cases match `8934a12:ASSUMPTIONS.md` §D (script result in the answer).
4) `ruff check .` clean; `pytest -m "not slow"` green; `pytest -m slow` green (wall
   time recorded); `python -m src.playfair check assignment/02-OPGAVE-playfair.txt
   --result results/playfair-solve-Q-20240228` exits 0.
5) No key, keyword or plaintext of Opgave 2 in any file you wrote or changed.
6) Nothing committed.
</done_when>

<output_format>
Write prompts/05_audit_fixes_answer.md (English):
(1) one line per item of <work>: done / stopped and why, files changed;
(2) the CLAUDE.md, SPEC.md and DECISIONS.md edits (place → old → new);
(3) the results of the checks of <done_when> 2–4, and the C5 repetition;
(4) the runtimes used in B5 and where each one comes from;
(5) every point where you had to interpret;
(6) the findings left to the student, with file:line and what each one says, without
    code: AUD-12 (K17 part), AUD-13, AUD-15 (K06 part), AUD-28, and for the report
    AUD-6, AUD-24, AUD-25, AUD-27, AUD-30.
In your reply: a short summary and every item that was stopped.
</output_format>
