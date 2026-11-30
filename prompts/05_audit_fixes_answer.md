# 05 — Audit fixes (answer)

Prompt: `prompts/05_audit_fixes.md`. Session: Claude Code on the development machine
(12 logical CPUs, Python 3.14.7, pytest 9.2.0, ruff in `.venv`), 2026-11-30. Starting
point: HEAD `2932499`; `ruff check .` was clean before any change ("All checks passed!").
Nothing was committed. `solve` was not run on `assignment/02-OPGAVE-playfair.txt`; no key,
keyword or plaintext of Opgave 2 was read from a result folder or written anywhere.

---

## (1) Items

| Item | Result | Files changed |
|---|---|---|
| A1 (AUD-1) | done; D13 restored; 15/15 entries match `8934a12:ASSUMPTIONS.md` §D (§3) | `dev_notes/TRAPCASES.md` |
| A2 (AUD-9) | done; A5, B3, B4 Decision lines restored verbatim, empty Analysis lines removed | `dev_notes/ASSUMPTIONS.md` |
| A3 (AUD-10) | done; D13/D14 headings, preamble sentence, D03 and D01 Change lines; references to the amendments updated (§5, point 2) | `dev_notes/DECISIONS.md`, `docs/SPEC.md` (§5.8, §11.7), `tests/common/test_langdata.py`, `tests/playfair/test_square.py` |
| A4 (AUD-11) | done; CLAUDE.md paths and sources list, SPEC header and Q18 note, README, docstring and test references; grep result in §5, point 3 | `CLAUDE.md`, `docs/SPEC.md`, `README.md`, `src/playfair/square.py`, `src/playfair/cipher.py`, `src/playfair/prepare.py`, `tests/playfair/test_cli.py`, `tests/playfair/test_prepare.py` |
| B1 (AUD-8) | done; SPEC §6.1, LD11 and §13 D03 follow `MASS_TOLERANCE`; dated note in D03 | `docs/SPEC.md`, `dev_notes/DECISIONS.md` |
| B2 (AUD-20) | done; §8.4 now uses the §3.9 definition | `docs/SPEC.md` |
| B3 (AUD-32) | done; "of max 60"; the example stays consistent (12 runs = 2 rounds of 6, stop round 1, `planned` 60) | `docs/SPEC.md` |
| B4 (AUD-5, AUD-23) | done; Status block, "Result of Opgave 2" section, §1 install note; `check` exit code 0 (§3) | `README.md` |
| B5 (AUD-7, AUD-31) | done; benchmark and `pytest -m slow` run once; README §6, SPEC §12.3, Q17 note, S04 note (§4) | `README.md`, `docs/SPEC.md`, `dev_notes/DECISIONS.md` |
| C1 (AUD-3) | done; `fake_choose_language` returns a fixed order given by the test; module docstring true for every fake (§5, point 6) | `tests/fakes.py`, `tests/playfair/test_solve_infra.py` |
| C2 (AUD-12, infra) | done; UsageError naming `--t0`/`--t-step` and their values; test `test_empty_schedule_is_exit_2` | `src/playfair/solve.py`, `tests/playfair/test_solve_infra.py` |
| C3 (AUD-15, infra) | done; no empty `: `; test `test_check_rejected_plaintext_message` | `src/playfair/cli.py`, `tests/fakes.py`, `tests/playfair/test_cli.py` |
| C4 (AUD-14) | done; both "What changed (02b)" paragraphs deleted; `tests/test_guard.py` passes | `src/playfair/prepare.py` |
| C5 (AUD-16) | done; real lower bound `terminated >= 1`; 20 repetitions green (§3) | `tests/common/test_orchestration.py` |
| C6 (AUD-18) | done; workers ignore SIGINT (wrapped initializer), `BrokenProcessPool` after SIGINT → `RunInterrupted`; SPEC §8.3/§8.4; three tests plus a manual check (§3) | `src/common/orchestration.py`, `tests/fakes.py`, `tests/common/test_orchestration.py`, `docs/SPEC.md` |
| C7 (AUD-17) | done; (a) `test_keyboard_interrupt_inline_keeps_completed_results`, `test_interrupted_solve_writes_outputs`; (b) `test_check_result_of_a_fake_solve`; (c) `test_verbose_prints_step_lines` | `tests/fakes.py`, `tests/common/test_orchestration.py`, `tests/playfair/test_solve_infra.py` |
| C8 (AUD-19) | done; `[speculative · round r]` label, run number and "best so far" over sequence runs only; key.json/runs.csv unchanged; SPEC §3.9, §8.6; tests `test_progress_line_labels_speculative_runs`, `test_on_result_reports_the_run_sequence` | `src/common/orchestration.py`, `src/playfair/solve.py`, `tests/…`, `docs/SPEC.md` |
| C9 (AUD-21) | done; failed language listed after the ranked ones (config order), not passed to K10; SPEC §8.6, §10.2.1, §10.2.5; test `test_failed_language_is_listed_after_ranked` | `src/playfair/solve.py`, `src/playfair/output.py`, `tests/fakes.py`, `tests/playfair/test_solve_infra.py`, `docs/SPEC.md` |
| C10 (AUD-22) | done; only a DIR created by this call, and only if empty; SPEC §10.2; test `test_out_dir_created_by_failed_solve_is_removed` (both cases) | `src/playfair/cli.py`, `tests/playfair/test_solve_infra.py`, `docs/SPEC.md` |
| D1 (AUD-2) | done | `AI_USAGE.md` |
| D2 (AUD-2) | done; row inserted verbatim directly after the prompt-03 row | `AI_USAGE.md` |
| D3 | done; two rows added; the prompt-04 row names `prompts/04_audit.md` (checked) | `AI_USAGE.md` |

No item was stopped.

Changed test setups (C1): `test_solve_writes_the_four_files` now asserts the full language
order `fakes.FAKE_LANGUAGE_ORDER` (en, de, es, fr, it, nl) in key.json and the new
`status` field, instead of only "en first, six entries"; `test_exhaustive_stops_solved_language`
and `test_d15_solve_lists_alternatives` only state their order in the docstring (default
order; en only); new `test_language_order_comes_from_k10` gives the fake K10 the order
(de, en) although en scores higher and checks that `solve` follows K10. All other users of
`fake_kernels()` (`test_solve_independent_of_workers`, `test_filler_validated_in_config`,
`test_solve_filler_in_outputs`, `test_not_solved_is_exit_1`, the CLI tests in
`test_cli.py`) use the default order unchanged and need no language-order statement.

---

## (2) Edits of CLAUDE.md, SPEC.md and DECISIONS.md (place → old → new)

### CLAUDE.md

| Place | Old | New |
|---|---|---|
| Division of work, kernel test sources | "the trap cases of `ASSUMPTIONS.md` §D (expected values supplied by the student; each such test cites `[S D#]` in its docstring)" | "the trap cases of `dev_notes/TRAPCASES.md` (moved from ASSUMPTIONS.md §D, same IDs; expected values supplied by the student; each such test cites `[S D#]` in its docstring)" |
| same bullet | "unless ASSUMPTIONS.md (C5)" | "unless `dev_notes/ASSUMPTIONS.md` (C5)" |
| Conventions | "unless ASSUMPTIONS.md (C1) allows numpy" | "unless `dev_notes/ASSUMPTIONS.md` (C1) allows numpy" |
| Sources of truth | "2. `ASSUMPTIONS.md` (student decisions) … 4. `SPEC.md`." | "2. `dev_notes/ASSUMPTIONS.md` and `dev_notes/TRAPCASES.md` (student decisions and trap cases) … 4. `docs/SPEC.md`." |
| Bookkeeping | "go to `DECISIONS.md` (D01, D02, …)" | "go to `dev_notes/DECISIONS.md` (D01, D02, …)" |

### docs/SPEC.md (every place marked "(change 05)")

| Place | Old | New |
|---|---|---|
| Status line | "…places tagged "(change 02b)")." | adds "; audit fixes of `prompts/05_audit_fixes.md`, places tagged "(change 05)")" |
| Header, sources | "[S] `ASSUMPTIONS.md`" | "[S] `dev_notes/ASSUMPTIONS.md` and `dev_notes/TRAPCASES.md` (student decisions and trap cases; change 05)" |
| §3.9 `run_rounds` signature | `on_result: Callable[[Task[P], R], None]` | `on_result: Callable[[Task[P], R, frozenset[int]], None]` (comment `# (change 05)`), plus the existing `on_error` parameter; one paragraph on the `sequence` argument |
| §5.8 | "`KeywordGuess.verdict` (answer Q05):" | "`KeywordGuess.verdict` (answer Q05; DECISIONS D14, change 05):" |
| §6.1 table, row 5 | "Σ exp ∈ [0.99, 1.01] (D03)" | "Σ exp ∈ [0.99, 1.01] for n = 1–4, ∈ [0.99, 1.15] for n = 5 (D03; `MASS_TOLERANCE`) (change 05)" |
| §6.2 LD11 | "`… outside [0.99, 1.01]`" | "`… outside [<low>, <high>]`, the range of D03 for this n (`[0.99, 1.01]` or `[0.99, 1.15]`) (change 05)" |
| §8.3 | — | new paragraph: wrapped initializer, workers ignore SIGINT |
| §8.4 `terminated` | "counts speculative tasks that were already running when the sequence was complete" | "counts, as in §3.9, every submitted task that is not in the run sequence: cancelled before it started, terminated while running, or completed and discarded (change 05)" |
| §8.4 Ctrl-C | "Ctrl-C: terminate workers, write the outputs of completed runs with `"interrupted": true`, exit 130." | same sentence, plus "Mechanism (change 05): …" (workers ignore SIGINT; KeyboardInterrupt → RunInterrupted; BrokenProcessPool after a recorded SIGINT = the same interrupt, otherwise exit 10; no files if no run completed) |
| §8.6 selection | — | new sentence: failed languages after the ranked ones, config order, not passed to K10 |
| §8.6 progress | — | new sentences: run number and "best so far" over the run sequence; `[speculative · round <r>]` label; key.json/runs.csv unchanged |
| §10.2 directory | — | new sentence: a directory created by this call is removed again if still empty after an early error; a pre-existing `--out` never |
| §10.2.1 example | languages entry without `status` | entry with `"status": "done"`; text on failed entries (`status` "failed", nulls) |
| §10.2.5 example | "Runs: 12 of max 80" | "Runs: 12 of max 60"; one example line `it    failed          2     0       (all runs failed)`; text on the failed line |
| §11.7 | "4-gram minimum ∈ [−23.2, −18.5]." | adds "(rounded to one decimal; the test uses [−23.25, −18.45], DECISIONS D13) (change 05)" |
| §12.3 | — (S04 paragraph kept) | new paragraph and table "Measured again (change 05)" with the values and folders of §4 below; §12.2 unchanged |
| §13 D03 row | "CT2 mass tolerance [0.99, 1.01] \| observed 1.000–1.003 [D §1.1]; …" | "CT2 mass tolerance [0.99, 1.01] for n = 1–4, [0.99, 1.15] for n = 5 (amended 2026-11-16, see DECISIONS.md D03) (change 05) \| observed 1.000–1.003 for n ≤ 4 [D §1.1], 1.0006–1.1053 for the CT2 5-gram files; …" |
| §15 Q17 | student answer unchanged | dated note: the 238 s measurement is superseded; 104.6–111.9 s per run, 626–640 s for 60 runs; see §12.3 |
| §15 Q18 | student answer unchanged | dated note: trap cases moved to `dev_notes/TRAPCASES.md` (same IDs, `[S D#]`); CLAUDE.md lists it as source [S] |

### dev_notes/DECISIONS.md

| Place | Old | New |
|---|---|---|
| Preamble | — | "D13–D14 are amendments decided by the student during prompt 02." |
| D01 Change | "flat package `codetheorie/` at the repository root" | "flat package at the repository root: `codetheorie/` until 2026-11-29, then `src/`" (modification paragraph kept) |
| D03 Change | "…**[0.99, 1.15] for n = 5** (amended 2026-11-16, see below)" | "…**[0.99, 1.15] for n = 5**" |
| D03 | — | "Note (2026-11-30, prompt 05): SPEC §6.1, the LD11 message of §6.2 and the D03 row of §13 have been updated to the per-n range; the student confirmed D03 on 2026-11-30 (places marked "(change 05)" in SPEC)." |
| heading | "## 4-gram minimum in the tests (SPEC §11.7)" | "## D13 — 4-gram minimum in the tests (SPEC §11.7)" |
| heading | "## Keyword verdicts (answer Q05)" | "## D14 — Keyword verdicts (answer Q05)" |
| S04 | — (Analysis kept) | dated factual note: measurement of 2026-11-17 (commit `5564775`) before `8934a12`; folder gone; new values and folders; decision unchanged |

---

## (3) Checks

**Kernel bodies (done_when 2).** Throw-away script outside the repository
(`/tmp/claude-1000/…/scratchpad/cmp_kernels.py`): for every function whose `def` line is
preceded by `# STUDENT KERNEL`, it takes the source lines after the docstring with `ast`,
in `git show HEAD:<file>` and in the working tree, and compares the bytes.

```
IDENTICAL src/common/annealing.py::accept            IDENTICAL src/playfair/cipher.py::encrypt_digraph
IDENTICAL src/common/annealing.py::linear_schedule   IDENTICAL src/playfair/cipher.py::decrypt_digraph
IDENTICAL src/common/annealing.py::anneal            IDENTICAL src/playfair/cipher.py::encrypt_prepared
IDENTICAL src/common/scoring.py::ngram_score         IDENTICAL src/playfair/cipher.py::decrypt_text
IDENTICAL src/common/scoring.py::average_ngram_score IDENTICAL src/playfair/mutations.py::swap_letters
IDENTICAL src/common/scoring.py::choose_language     IDENTICAL src/playfair/mutations.py::swap_rows
IDENTICAL src/common/scoring.py::rank_languages      IDENTICAL src/playfair/mutations.py::swap_columns
IDENTICAL src/playfair/attack.py::search_one         IDENTICAL src/playfair/mutations.py::mutate_key
IDENTICAL src/playfair/prepare.py::prepare_plaintext IDENTICAL src/playfair/square.py::square_from_keyword
IDENTICAL src/playfair/prepare.py::clean_plaintext   IDENTICAL src/playfair/square.py::letter_positions
20/20 kernel bodies byte-identical to HEAD
```

(Re-run after the last edit of this prompt: again 20/20 identical.)

**Trap cases (done_when 3).** Throw-away script (`…/scratchpad/cmp_trap.py`): for each
n = 1…15, `In/Precondition + " → " + Out/Postcondition` of `dev_notes/TRAPCASES.md`
against item n of `git show 8934a12:ASSUMPTIONS.md` §D, whitespace-normalised.
Result: **D1–D15 MATCH, 15/15** (before the A1 repair D13 differed).

**ruff, pytest, check (done_when 4).**

| Command | Result |
|---|---|
| `ruff check .` | All checks passed! |
| `pytest -m "not slow"` | **284 passed, 7 deselected** in 25.4 s (before this prompt: 269 passed) |
| `pytest -m slow` | **7 passed** in 378.0 s (wall 378.2 s, 6.3 min): the six `test_synthetic_solve_per_language` 41.3–45.7 s each, `test_cli_solve_synthetic_english` 116.5 s |
| `python -m src.playfair check assignment/02-OPGAVE-playfair.txt --result results/playfair-solve-Q-20240228` | exit code **0**, last line `re-encryption: OK` (output: the ciphertext facts and this line; 8 lines; the key and plaintext are not printed) |

**C5 repetition.** The timing-dependent tests of `tests/common/test_orchestration.py`
(`test_terminated_counts_discarded_speculative_tasks`, `test_on_result_reports_the_run_sequence`,
`test_keyboard_interrupt_inline_keeps_completed_results`,
`test_workers_ignore_sigint_and_run_the_initializer`,
`test_ctrl_c_with_workers_gives_run_interrupted[interrupt]`, `[interrupt-die]`,
`test_dead_worker_without_interrupt_is_an_error`) were run 20 times in separate pytest
processes: **20/20 green** (7 passed each time; 130 s in total). The first version of the
C5 test failed once (`terminated == 0`): with the success in task 0, round 1 is OUT at
once and nothing is speculative. The success was moved to the slow task 2.

**C6 manual check.** A real `solve` (student kernels, `--iterations-per-step 300`) on a
synthetic ciphertext (the first 3 000 characters of `tests/fixtures/text_en.txt`,
encrypted with `encrypt --keyword SYNTHETICKEY`; not the Opgave 2 file) was started in its
own process group with SIGINT at its default disposition, and SIGINT was sent to the whole
group (`kill -INT -- -PGID`), as a terminal Ctrl-C does:

| Workers | SIGINT after | Exit | Outputs | Processes left |
|---|---|---|---|---|
| 4 | 9 s | 130 | four files, `interrupted` true, 4 runs | 0 |
| 12 | 0.3, 0.8, 1.5, 3, 5.5, 12 s | 130 each | none: no run had completed yet (`Error: interrupted`; the created `--out` was removed, C10) | 0 |
| 12 | 20 s, 26 s | 130 each | four files, `interrupted` true, 12 and 13 runs; 5 and 4 `[speculative …]` progress lines | 0 |

(A first attempt with a plain `setsid … &` had no effect at all: a background job of a
non-interactive shell starts with SIGINT ignored, and Python keeps that. This is a
property of the test launcher, not of the program.)

---

## (4) Runtimes used in B5

All measured on the development machine (12 logical CPUs, Intel i5-11400H, Python 3.14.7).
`results/` and `src/benchmarks/results/` are git-ignored, so none of these files is in the
repository.

| Value | Where it comes from |
|---|---|
| one run, one process: 44.6 s (300 000 iterations, en) | `python -m src.benchmarks.bench_playfair --workers 12`, run once on 2026-11-30 (wall 64.0 s); `src/benchmarks/results/bench-20261130-145102.json` |
| benchmark: 6 970 iterations/s; parallel slowdown 2.48× (12 × 30 000 iterations); projected best 110 s, worst 552 s → PASS | same benchmark run |
| one run under full load, 12 workers: mean 104.6–111.9 s per folder | `timing.mean_run_seconds` of the six key.json files of 2026-11-29: solve-Q 104.819, solve-X 105.95, solve-Q-20240228 107.759, solve-X-20240228 104.62, exhaustive 110.488, exhaustive-20240228 111.921 |
| single runs 55.3–121.8 s | `seconds` column of the six runs.csv files (min 55.3 in `playfair-exhaustive`, max 121.8 in `playfair-exhaustive-20240228`; the low values are runs of the last, partial rounds) |
| best case (6 runs, solved in round 0): 108.5 s, 109.9 s | `timing.wall_seconds` of `results/playfair-solve-Q/` (runs 6, stop_round 0) and `results/playfair-solve-X/` (6, 0) |
| 12 runs, solved in round 1: 113.8 s, 108.5 s | `timing.wall_seconds` of `results/playfair-solve-Q-20240228/` (the Opgave 2 result; runs 12, stop_round 1) and `results/playfair-solve-X-20240228/` |
| worst case = 60 runs: 639.8 s, 625.6 s | `timing.wall_seconds` of `results/playfair-exhaustive/` and `results/playfair-exhaustive-20240228/` (runs 60, stop_round null) |
| `pytest -m "not slow"`: 25.4 s (284 tests) | this session, after all changes |
| `pytest -m slow`: 378 s ≈ 6.3 min; one run per language 41.3–45.7 s in one process; the 6-language CLI solve with all CPUs 116.5 s | this session, run once after all code changes (later edits were documentation only) |
| S04 (superseded): ≈ 238 s per run | DECISIONS S04, measured 2026-11-17 (commit `5564775`), folder no longer present |

---

## (5) Interpretations

1. **CLAUDE.md trap-case pointer (A4).** The prompt's parenthesis "(moved from ASSUMPTIONS.md
   §D, same IDs, cited `[S D#]`)" and the existing rule "each such test cites `[S D#]` in its
   docstring" would say the same thing twice; I kept the existing rule and dropped "cited
   `[S D#]`" from the parenthesis. Path changes only; no rule changed. The mention
   "SPEC.md section" in the docstring rule was left as a mention by file name.
2. **References to the amendments D13/D14 (A3).** Places that referred to them: the comment
   in `tests/common/test_langdata.py::test_real_masses` ("user decision" → "DECISIONS D13"),
   the docstring of `tests/playfair/test_square.py` (keyword verdicts, + "DECISIONS D14"),
   SPEC §11.7 (4-gram minimum, + D13) and SPEC §5.8 (verdicts, + D14). The comments in
   `src/playfair/config.py` cite "answer Q05", the student's answer itself, and were left.
3. **Stale-path grep (A4).** Remaining hits of `ASSUMPTIONS.md`, `SPEC.md`, `DECISIONS.md`,
   `PLAN.md` outside `prompts/`, `results/`, `data/`, `.git/` are citations by file name with
   a section (e.g. "SPEC.md §4.1" in docstrings, "DECISIONS.md D03", `.gitignore` comment,
   `tests/test_guard.py` checks that a kernel docstring names "SPEC.md"); they were kept.
   Wrong pointers fixed besides the listed ones: the K03 reference line in
   `src/playfair/prepare.py` ("ASSUMPTIONS.md A2, D1-D4, D6" → "ASSUMPTIONS.md A2;
   TRAPCASES.md D1-D4, D6"). `codetheorie/` occurs only in history and decision text
   (DECISIONS D01, SPEC §2/§13, ASSUMPTIONS C4). Not changed: `docs/LANGUAGE_DATA.md:71`
   (fixed input document), `AI_USAGE.md` row of prompt 02 ("ASSUMPTIONS.md D", history),
   the TRAPCASES preamble (it states the move).
4. **B4 language.** "the language from key.json" = `en` (field `language`). Nothing else was
   read from that key.json except `seed` and `parameters` (to confirm the command) and
   `runs`/`timing` (B5).
5. **B5 README §6.** The rows `pytest -m "not kernel"` and `pytest -m "kernel and not slow"`
   (never measured) were replaced by the requested `pytest -m "not slow"` row; one sentence
   explains why the 12-run Opgave 2 solve takes about one round.
6. **C1 fakes.** Default `FAKE_LANGUAGE_ORDER` = (en, de, es, fr, it, nl), the order the old
   fake produced for the fake scores, so existing expectations keep their meaning.
   `fake_choose_language` raises ValueError if it is given a language that is not in its
   order (a misconfigured test fails loudly instead of losing a language). The bundle uses
   `functools.partial` so it stays picklable for workers > 1. Other fakes checked against
   the rule: `fake_square_from_keyword` (constant), `fake_letter_positions` (empty map),
   `fake_prepare_plaintext`/`filler_echo_prepare` (echo), `fake_encrypt_prepared` (puts back
   25 fixed letters; not Playfair), `fake_decrypt_text` (echoes the key), the scores (table
   lookup; the sum is the lookup times the n-gram count, now stated in the docstring),
   `fake_search_one` (fixed key per first letter of the start key, plus one fixed step
   report for `-v`), `fake_clean_plaintext` (lower-case echo). None implements a kernel.
7. **C2 message.** `--t0 0.2 and --t-step 0.46 give round(t0 / t_step) = 0 temperature
   steps; at least 1 is needed` (exit 2).
8. **C6 mechanism.** The main-process SIGINT recorder is installed only while the pool runs,
   only in the main thread, and only if SIGINT has Python's default handler (otherwise the
   flag stays False and behaviour is as before). It raises KeyboardInterrupt exactly like
   the default handler. A solve interrupted before any run completed still exits 130
   without files (unchanged behaviour, now written in SPEC §8.4). The Ctrl-C tests send
   SIGINT from a fake worker to the pytest main process; the "die" variant also exercises
   `BrokenProcessPool` after the interrupt, but which of the two paths the main process
   takes first depends on timing, so the test asserts the promised outcome
   (`RunInterrupted` with the completed runs), and a separate test asserts that a dead
   worker without SIGINT is still exit 10.
9. **C8 API.** `run_rounds(on_result=…)` now receives a third argument `sequence` (indices of
   the completed tasks in the run sequence at that moment). Only `solve` used `on_result`.
   A speculative line has no run number; a run that later joins the sequence is counted in
   the next line's number.
10. **C9 key.json.** To mark a failed language in `languages`, every entry got a `status`
    field (`done` | `failed`, the same values as runs.csv); failed entries have `best_avg`,
    `best_key_canonical`, `preview` = null. The schema name `codetheorie.playfair.solve/1`
    was kept (additive field). The screen line is `<lang> failed <runs> 0 (all runs failed)`.
    A language with no run at all (only possible after an interrupt) is still not listed.
11. **C10.** "Created by this call" = the timestamped default or an `--out DIR` that did not
    exist before. Only DIR itself is removed; parent directories created with it are left.
12. **D3 row.** Following S-h, the row for this prompt lists code, tests and README;
    the documentation edits (CLAUDE.md, docs/SPEC.md, dev_notes/*) are referred to this
    answer instead of being listed as files.
13. **SPEC status line** now also names "(change 05)", so the tag is defined in the file.
    Inside the JSON and screen examples of §10.2.1/§10.2.5 a marker cannot be written; the
    sentence directly after each changed example carries "(change 05)".
14. **README §6 and SPEC §12.3** keep the S04 / prototype values as history (§12.2 and the S04
    paragraph of §12.3 unchanged) and add the new values next to them.

---

## (6) Findings left to the student

Line numbers refer to the working tree of 2026-11-30.

- **AUD-12 (K17 part)** — `src/common/annealing.py:119-125` (`linear_schedule`): with
  `round(t0 / t_step) = 0` the kernel returns an empty schedule, and the contract's
  "all > 0" then holds only vacuously; the ValueError message at line 120 ("strictly
  decreasing temperatures") does not describe the failed condition (non-positive `t0`,
  `t_step` or `iterations_per_step`). `solve` now rejects K < 1 before the kernel is
  reached (C2), but the kernel itself still accepts it. (The B020 loop-variable remark of
  the audit is already fixed: the loop now uses `i`.)
- **AUD-13** — `src/common/scoring.py:71` (`ngram_score`): letters are converted with
  `ord(c) - 65` without a check, so a digit gives a negative index and a plausible but
  wrong score, and lower case gives IndexError. Every Playfair caller passes A–Z text; the
  risk is reuse in Opgaven 1/3/4 (ADFGVX texts contain digits).
- **AUD-15 (K06 part)** — `src/playfair/cipher.py:188-195` (`encrypt_prepared`): the two
  `raise ValueError` statements (odd length or J; equal letters in a pair) have no message; `check` now prints the
  mismatch line without the empty reason (C3), but does not say why.
- **AUD-28** — kernel remarks without wrong results: K16 `src/common/annealing.py:77` uses
  `rng.uniform(0,1)` where SPEC §7.3 says `rng.random()` (same value and stream); K19
  `src/playfair/attack.py:91` builds `make_square(key)` for every candidate (correct; the
  remaining cost of §12.2); K06 as above; K20 `src/playfair/prepare.py:160-163` raises
  IndexError on odd-length input (outside its contract); the kernel bodies have few
  comments of their own.
- **AUD-6 (report)** — there is no report (verslag) in the repository; due Tuesday
  1 December 2026 (max. 2 pages, references, where AI generated code).
- **AUD-24 (report)** — the git history is consistent with the division of work but cannot
  prove who typed the kernel bodies (all commits carry the student's identity; `89e5ac8`
  mixes agent and student work in `prepare.py`); to be stated honestly in the AI-usage part.
- **AUD-25 (report)** — the agent wrote contracts, pseudocode and hints for every kernel,
  and several bodies follow the pseudocode closely; the report should say so (PLAN §2 says
  "No kernel code comes from AI").
- **AUD-27 (report)** — with the correct key scored in the wrong language, fr/de/it reach
  −11.918 / −12.220 / −12.644 (exhaustive runs.csv), only ≈ 0.42 nats per 4-gram below the
  −11.5 threshold; "solved" means "readable in some language", the language is decided by
  K10.
- **AUD-30 (report)** — `docs/PLAYFAIR_MODEL.md` §9 questions 2 (doubled X / odd X) and 4
  (form of the reported plaintext) were never put to the teacher; SPEC §15.1 has only T1
  and T2 (T1 from memory, S01). Ask them, or state in the report that the Q filler is
  inferred from the data (S02).
