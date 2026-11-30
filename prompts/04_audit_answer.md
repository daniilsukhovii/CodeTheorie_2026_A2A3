# 04 — Repository audit (Opgave 2, Playfair)

Audit of the repository at commit `1003af6` ("WDD-A1 Template") plus the working tree
of 2026-11-29 (six git-ignored result folders, `data/ct2/`). Fresh session, no
conversation history. Prompt: `prompts/04_audit.md`. Only this file and one row of
`AI_USAGE.md` were written. Nothing was committed.

What was run (all from the repository root, Python 3.14.7, pytest 9.2.0 and ruff 0.17.6
in a throw-away virtual environment outside the repository):

| Command | Result |
|---|---|
| `pytest -m "not slow"` | **269 passed, 7 deselected** in 17.6 s |
| `pytest -m slow` | **7 passed** in 366 s (synthetic ciphertexts only; AUD-31) |
| `ruff check .` | **8 errors** (AUD-4) |
| `python -m src.playfair encrypt / decrypt / check` (README §3 commands, trap cases, `check --result` on all six result folders) | all as documented; `re-encryption: OK` for all six folders |
| read-only git commands (`log`, `show`, `diff`) | used for §5 and the restructuring comparison |

`solve` was **not** run on `assignment/02-OPGAVE-playfair.txt`. The recovered key and
plaintext are not repeated in this report: the result folders were compared through
equality and hashes only.

---

## Summary

| Severity | Count |
|---|---|
| critical | 0 |
| major | 6 |
| minor | 17 |
| info | 9 |
| **total** | **32** |

Major findings:

- **AUD-1**: the restructuring corrupted the expected value of trap case D13 in `dev_notes/TRAPCASES.md`, which is a source of truth.
- **AUD-2**: `AI_USAGE.md` has no entry for the agent's restructuring edits in commit `1003af6`, and its prompt-03 row is stale.
- **AUD-3**: `tests/fakes.py::fake_choose_language` is a working second implementation of kernel K10 (CLAUDE.md).
- **AUD-4**: `ruff check .` fails with 8 findings, all in student-kernel modules (CLAUDE.md requires ruff-clean; the README tells the reader to run it).
- **AUD-5**: the README "Status" block still says that the kernels are unimplemented stubs and that `encrypt`/`decrypt`/`solve` exit with code 5.
- **AUD-6**: there is no report (verslag) in the repository yet. It is a graded deliverable, due on 1 December 2026.

---

## Findings (ordered by severity)

### Major

**AUD-1 — TRAPCASES D13: expected output garbled by the restructuring**
- Severity: major. Area: documents / sources of truth (restructuring).
- Location: `dev_notes/TRAPCASES.md` (D13 entry, "In/Precondition" and "Out/Postcondition"); commit `1003af6`.
- Evidence: the entry reads ``In/Precondition: Decrypt `MTTBBNESWHTLMPTCUSGNBRPSOX` with the `PALMERSTON` square shifted one row down (an equivalent square). → `L`` and ``Out/Postcondition: RDGRANVILXLESDINNERPARTY` ``. Before the restructuring (`git show 8934a12:ASSUMPTIONS.md`, item 13) it was `→ LORDGRANVILXLESDINNERPARTY`. The split cut the value after `→ \`L`, and the letter `O` is missing. The stray backtick also breaks the Markdown. The tests (`tests/playfair/test_cli.py::test_equivalent_square`, `tests/playfair/test_cipher.py::test_shifted_square_decrypts_golden_vector`) and SPEC §11.5/§11.11 still expect `LORDGRANVILXLESDINNERPARTY`. So source [S] (rank 2) now disagrees with the tests and with SPEC (rank 4).
- Why it matters: TRAPCASES is the oracle that the `[S D#]` kernel tests cite (CLAUDE.md). A reader or grader who checks D13 against the tests finds a contradiction.
- Suggested fix: restore the D13 entry from `8934a12:ASSUMPTIONS.md`. In: decrypt `MTTBBNESWHTLMPTCUSGNBRPSOX` with the PALMERSTON square shifted one row down. Out: `LORDGRANVILXLESDINNERPARTY`. Then diff every D entry against the old list once more. D1–D12, D14 and D15 were checked in this audit and are unchanged in content.
- Owner: documentation.

**AUD-2 — AI_USAGE.md does not record the agent's part of the restructuring; one row is stale**
- Severity: major. Area: CLAUDE.md bookkeeping / report requirement.
- Location: `AI_USAGE.md` (whole table; line 27); commit `1003af6`.
- Evidence: the restructuring commit (67 files, +1203/−501) contains agent edits. These are import and path edits in all code and test files, path edits in SPEC §2/§6.2/§6.5/§8.7/§11/§12.4/§13, README and pyproject, and new or reformatted `dev_notes/*.md` files. AI_USAGE.md only had its *File* column rewritten. No row names this work, its date (2026-11-29) or a prompt, and there is no prompt file for it in `prompts/`. The new files `dev_notes/TRAPCASES.md`, `OPENQ.md`, `ACTIVEQUEUE.md`, `src/README.md` and `tests/README.md` and the template reformatting of `dev_notes/ASSUMPTIONS.md` and `DECISIONS.md` are not listed anywhere. Line 27 still says prompt 03 was "pasted in the session; not yet saved under `prompts/`", but `prompts/03_verification.md` has existed since commit `5b022c5`.
- Why it matters: CLAUDE.md requires every agent-generated file or substantial block to be listed with its prompt file and date. The report must say where AI generated code, and it will be built from this file.
- Suggested fix: add a row for 2026-11-29, WDD-A1 restructuring (agent, at the student's request). Name the renamed and edited files and what was edited (imports, paths, document layout), and save the prompt under `prompts/` (or state that none was saved). Say which of the new `dev_notes/` files and templates were written by the student and which by the agent. Change the prompt-03 row to `prompts/03_verification.md`.
- Owner: documentation.

**AUD-3 — `fake_choose_language` is a working implementation of kernel K10**
- Severity: major. Area: CLAUDE.md kernel boundary / tests.
- Location: `tests/fakes.py:122-123`; introduced in agent commit `f711602` (prompt 02), before the student wrote K10.
- Evidence: `return sorted(scores, key=lambda k: (-scores[k], k))` fulfils the whole contract of K10 `choose_language` (SPEC §3.7: score descending, ties by code, a permutation of the keys). It is used by every fake `solve` test through `fake_kernels()`. The module docstring claims that the fakes "return constants, echo their input, or look values up in fixed tables". This one does not.
- Why it matters: CLAUDE.md says "Never place a working implementation anywhere else (helpers, tests, conftest, …)" and "Tests must not contain a second implementation of a kernel". The language choice is explicitly a student kernel. The kernel is trivial, but the rule is stated as non-negotiable, and the oral discussion may ask about it.
- Suggested fix: replace it with a fake that cannot serve as K10. For example, return a fixed order from a table supplied by the test (`FAKE_LANGUAGE_ORDER`), filtered to the keys given. Then check that `test_solve_infra` still covers D15 and the language order. Record the change in AI_USAGE.md.
- Owner: agent infrastructure (tests).

**AUD-4 — `ruff check .` is not clean (8 findings, all in student-kernel modules)**
- Severity: major. Area: code quality / CLAUDE.md conventions / README §4.
- Location: `src/common/annealing.py:8` (F401 `from cmath import exp`), `:125` (B020 `for k in range(k)`); `src/common/scoring.py:10` (F401 `AZ`, unused since the rolling-index commit `8934a12`); `src/playfair/cipher.py:8` (F401 `from_indices`); `src/playfair/square.py:11` (I001 import order, F401 `AZ`); `src/playfair/mutations.py:423` (RUF059 `p_columns` unused); `src/playfair/prepare.py:100` (SIM114 identical branches). In the agent's stub versions (`git show f711602:codetheorie/…`) none of these imports existed. They were added together with the kernel bodies.
- Why it matters: CLAUDE.md requires the code to be ruff-clean. README §4 and SPEC §11.12 list `ruff check .` as a step, and it now exits with code 1. A grader running the README steps sees errors.
- Suggested fix: remove the unused imports; rename the loop variable in K17 (`for k in range(steps)`); write `_p_columns` or use the value; optionally merge the two K03 branches. Run `ruff check .` again. All of these are inside student-kernel modules: the student edits the bodies, and the agent may fix only the import lines if the student allows it.
- Owner: student kernel.

**AUD-5 — README "Status" block and kernel references are out of date**
- Severity: major. Area: README (graded deliverable).
- Location: `README.md:14-17`, `README.md:67`, `README.md:104`.
- Evidence: "The infrastructure, the tests and the stubs of the 20 student kernels exist. Until the student has written the kernels …, `encrypt`, `decrypt` and `solve` stop with exit code 5". All 20 kernels are implemented, and the commands work (run in this audit). Lines 67 and 104 cite "ASSUMPTIONS D5" and "`[S D#]` of ASSUMPTIONS.md", but the trap cases are now in `dev_notes/TRAPCASES.md`. The README has no "result" section, while the assignment asks for a README that tells how to use the code smoothly ("vlot").
- Why it matters: the README is the first file a grader reads. It currently says that the program does not work.
- Suggested fix: replace the Status block with the current state: all kernels written by the student; Opgave 2 solved with `--filler Q`; where the result folders and the report are. Change the D references to `dev_notes/TRAPCASES.md`.
- Owner: documentation.

**AUD-6 — No report yet**
- Severity: major. Area: readiness for submission.
- Location: repository (no `report*`/`verslag*` file in the tree or in `git ls-files`).
- Evidence: the assignment requires "Verslag: maximaal 2 pagina's per opdracht … referenties … waar je gebruik gemaakt hebt van AI voor het genereren van code". PLAN §5 scheduled the report for 24–26 November (P5). The deadline is Tuesday 1 December 2026.
- Why it matters: it is one of the two graded deliverables. The material is mostly available (see "Readiness for submission" below), but several facts it needs are stale or missing (AUD-2, AUD-7, AUD-27).
- Suggested fix: write the report from the outline of PLAN §11, using the checklist below.
- Owner: documentation (student).

### Minor

**AUD-7 — Runtime claims do not match the six result folders; the S04 evidence is gone**
- Severity: minor. Area: consistency of values / reproducibility.
- Location: `README.md:121-131` (§6); `docs/SPEC.md:1438-1443` (§12.3), `:1592-1593` (Q17 note); `dev_notes/DECISIONS.md` S04.
- Evidence: the documents say ≈ 238 s per run with 12 workers, worst case 5 × 238 s ≈ 20 min, best case ≈ 2–4 min, and cite `results/playfair-20261117-211140/` (no longer in the working tree). The six `key.json` files of 2026-11-29 (12 workers) give the following:

  | Folder | runs | `timing.wall_seconds` | `mean_run_seconds` | runs.csv seconds (min–max) |
  |---|---|---|---|---|
  | playfair-solve-Q | 6 | 108.5 | 104.8 | 104.1–105.2 |
  | playfair-solve-X | 6 | 109.9 | 106.0 | 105.3–106.5 |
  | playfair-solve-X-20240228 | 12 | 108.5 | 104.6 | 103.9–105.1 |
  | playfair-solve-Q-20240228 | 12 | 113.8 | 107.8 | 105.7–109.9 |
  | playfair-exhaustive | 60 | 639.8 | 110.5 | 55.3–118.0 |
  | playfair-exhaustive-20240228 | 60 | 625.6 | 111.9 | 62.8–121.8 |

  The worst case of `max_runs` = 60 is measured at 626–640 s ≈ 10.5 min, half of the documented 20 min. The best case is ≈ 1.8 min, below the documented "2–4 min". The per-run time under full load (≈ 105–112 s) is about the planning prototype's single-process 115 s, not 2 × 115 s. The latest kernel change (`8934a12`, rolling 4-gram index in K08) came after S04's measurement. The history fits the speed-up being caused by it, but cannot prove it (machine load is not recorded).
- Why it matters: the report must give runtimes (PLAN §11.3). S04 justifies 80 → 60 runs with a measurement that no longer represents the program, and whose evidence folder was deleted. 80 runs would now take ⌈80/12⌉ × ≈ 112 s ≈ 13 min.
- Suggested fix: run `python -m src.benchmarks.bench_playfair --workers 12` once, keep its JSON, and update README §6, SPEC §12.3 and the Q17 note with it and with the numbers above. Add a dated note to S04 (the decision may stay; its measurement is superseded). Cite one of the existing result folders instead of the deleted one.
- Owner: documentation.

**AUD-8 — SPEC still states a single CT2 mass range; code and DECISIONS D03 use a per-n range**
- Severity: minor. Area: consistency SPEC ↔ DECISIONS ↔ code.
- Location: `docs/SPEC.md:741` (§6.1 "Σ exp ∈ [0.99, 1.01] (D03)"), `:770` (LD11 message "outside [0.99, 1.01]"), `:1474` (§13 D03); `src/common/langdata.py:28-31, 186`; `dev_notes/DECISIONS.md` D03.
- Evidence: the code accepts [0.99, 1.15] for n = 5 and prints the range actually used in LD11. DECISIONS D03 (amended 2026-11-16) records this and says "SPEC.md §6.1/§6.2 still state the single range and should be updated by the student". SPEC was not updated. The two sources disagree. This audit does not decide which one is right.
- Why it matters: SPEC is cited as the specification of the loader. The LD11 test checks a message prefix only, so the disagreement is invisible in the tests.
- Suggested fix: the student confirms D03 and amends SPEC §6.1, §6.2 (LD11 text) and §13.
- Owner: documentation.

**AUD-9 — Restructuring of ASSUMPTIONS.md moved decision clauses into "Analysis"**
- Severity: minor. Area: restructuring / sources of truth.
- Location: `dev_notes/ASSUMPTIONS.md` A5, B3, B4 (compare `git show 8934a12:ASSUMPTIONS.md`).
- Evidence: in the old version these sentences were part of the decision text. A5: "Final language determination = display options, the user will check them themselves." B3: "The scoring during the search uses only first 600 letters." B4: "A seed is set via a command-line flag and applies to the entire program." In the template they are now under **Analysis**, and **Decision** says only "(a)" or "(c)". No words were lost; C2 keeps its value in Decision. But SPEC cites, for example, "[S B3]" for the 600 scored letters as a decision.
- Why it matters: under the template's own definitions, Analysis is optional reasoning, not the decision. A reader may take the 600-letter rule or the seed rule as non-binding.
- Suggested fix: move these clauses back into Decision (for example "Decision: (a); the search scores only the first 600 letters"), or state at the top of the file that Analysis lines of entries A1–C5 carry the original decision text.
- Owner: documentation.

**AUD-10 — Restructuring of DECISIONS.md: lost heading, entries without ID, dangling "see below"**
- Severity: minor. Area: restructuring.
- Location: `dev_notes/DECISIONS.md` (D01, D03, "4-gram minimum in the tests", "Keyword verdicts").
- Evidence: the old section "Amendments decided by the student during prompt 02" became two entries without an ID. Its heading survives only as a "Phase:" field, so they cannot be cited like D01/S01. D03's "Change:" still says "(amended 2026-11-16, see below)", but the amendment is now inside the same entry. D01's "Change:" still describes the old layout ("flat package `codetheorie/`"), and the new layout appears only in an extra paragraph. Content was otherwise preserved: every sentence of `8934a12:DECISIONS.md` was found in the new file.
- Why it matters: decisions are cited by ID from SPEC, prompts and the report.
- Suggested fix: give the two amendments IDs (e.g. D03a or S00a/S00b), remove "see below", and write D01's Change as "renamed to `src/` (2026-11-29)".
- Owner: documentation.

**AUD-11 — Stale paths and references after the restructuring (CLAUDE.md, docstrings, tests, AI_USAGE)**
- Severity: minor. Area: restructuring / stale paths.
- Location: `CLAUDE.md:31` ("`ASSUMPTIONS.md` §D"), `:55-56`, `:64` (root-level `ASSUMPTIONS.md`, `SPEC.md`, `DECISIONS.md`; TRAPCASES not in the sources-of-truth list); `src/playfair/square.py:82` and `src/playfair/cipher.py:237` ("ASSUMPTIONS.md D11, D12" / "D13"); `tests/playfair/test_cli.py:1-4`, `tests/playfair/test_prepare.py:30`; `AI_USAGE.md:18`; `docs/SPEC.md:8` ([S] = `ASSUMPTIONS.md` only), `:1596-1598` (Q18); `docs/LANGUAGE_DATA.md:71`.
- Evidence: the trap cases live in `dev_notes/TRAPCASES.md`, and ASSUMPTIONS/DECISIONS live in `dev_notes/`, SPEC in `docs/`. The prompt states that TRAPCASES stands where §D stood, but no rules file says so: CLAUDE.md, SPEC's header and README all still point to ASSUMPTIONS.md. (The prompt files 01–03 are history and are not counted here.)
- Why it matters: CLAUDE.md is the rules file for every future agent session (prompt 05). Its pointer to the trap-case oracle is wrong.
- Suggested fix: the student updates CLAUDE.md (paths, "[S] = dev_notes/ASSUMPTIONS.md + dev_notes/TRAPCASES.md") and SPEC's header. The agent updates the docstring and test references in prompt 05. In the kernel docstrings only the reference lines change, never bodies.
- Owner: documentation (CLAUDE.md, SPEC: student); agent infrastructure (docstrings, tests).

**AUD-12 — K17 can return an empty schedule that `solve` accepts**
- Severity: minor. Area: kernel K17 contract / parameter validation.
- Location: `src/common/annealing.py:120-127`; `src/playfair/solve.py:146-166` (`validate_params`).
- Evidence: `linear_schedule(0.2, 0.46, 10)` returns `[]` (K = round(0.43) = 0). `anneal` with an empty schedule then returns the initial random key with 0 iterations (checked in this audit). `validate_params` checks only t0 > 0 and t_step > 0, so `solve FILE --t0 0.2` would run 0-iteration "searches" without warning. The K17 contract ("K = round(t0 / t_step) steps") allows K = 0, and the stated invariant "all > 0" then holds only vacuously. Separately, the ValueError message "strictly decreasing temperatures" does not describe the failed condition, and `for k in range(k)` reuses the name (B020, AUD-4).
- Why it matters: it is a silent wrong result for a legal-looking CLI value. The defaults are not affected.
- Suggested fix: infrastructure: `validate_params` rejects `round(t0 / t_step) < 1` with a usage error. Student (optional): K17 raises ValueError when K < 1, with a message naming the parameters.
- Owner: agent infrastructure (validation); student kernel (K17 message and edge case).

**AUD-13 — K08 no longer rejects letters outside A–Z (silent wrong scores)**
- Severity: minor. Area: kernel K08 robustness.
- Location: `src/common/scoring.py:72`.
- Evidence: since `8934a12` the codes are `ord(c) - 65` without a check. `ngram_score("AB1D", table)` returns a finite score: `'1'` gives −16, a negative list index that Python accepts. `ngram_score("abcd", table)` raises IndexError. The previous body (`AZ.index(c)`) raised ValueError for both. The contract says "text ⊆ A–Z", and every caller passes validated text, so Opgave 2 is not affected.
- Why it matters: K08 is in the shared package meant for Opgaven 1, 3 and 4 (ADFGVX texts contain digits). There, a negative index gives a plausible-looking but wrong score instead of an error.
- Suggested fix: keep the fast path, but validate once per call (for example `if not text.isascii() or not text.isupper() or not text.isalpha(): raise ValueError`), or document in the docstring that the input is not checked.
- Owner: student kernel.

**AUD-14 — K03/K20 docstrings: "What changed (02b)" notes are obsolete**
- Severity: minor. Area: misleading docstrings.
- Location: `src/playfair/prepare.py:72-79` (K03), `:167-171` (K20).
- Evidence: the notes say "In the current body, the line that sets the inserted letter uses the literals 'Q' … 'X'" and "replace the literal 'X' in the rule-1 test …". The bodies were updated long ago (they use `filler`/`alternative`; the tests pass).
- Why it matters: a reader of the submitted code (or the oral examiner) is told that the body still contains literals it does not contain. The notes also describe the student's earlier body in detail inside an agent-written docstring.
- Suggested fix: delete both "What changed (02b)" paragraphs (stub territory, agent may do it in prompt 05).
- Owner: agent infrastructure (docstrings).

**AUD-15 — `check`: empty reason in the "not a prepared plaintext" message**
- Severity: minor. Area: messages.
- Location: `src/playfair/cli.py:199-203`; `src/playfair/cipher.py:188-195` (K06 raises a bare `ValueError`).
- Evidence: `check c.txt --key … --plaintext p.txt` with an odd-length plaintext prints `Error: re-encryption: MISMATCH (plaintext is not a prepared plaintext: )` (run in this audit). The `{exc}` is empty.
- Why it matters: cosmetic; the user does not learn why the plaintext was rejected.
- Suggested fix: infrastructure: drop `: {exc}` when the message is empty. Student (optional): give K06's ValueErrors a message ("odd length", "contains J", "equal pair at k").
- Owner: agent infrastructure; student kernel (optional).

**AUD-16 — Test does not check what its name claims (`terminated`)**
- Severity: minor. Area: tests.
- Location: `tests/common/test_orchestration.py:93-99`.
- Evidence: `test_terminated_counts_discarded_speculative_tasks` asserts `out.terminated >= 0`, which is always true for a count. Only the `workers=1` case (`== 0`) is a real check.
- Why it matters: `terminated` is written to key.json (`runs.terminated`). The test gives a false impression of coverage.
- Suggested fix: with sleeping fake workers and `workers=3`, assert `out.terminated >= 1`, or assert the exact set of discarded task indices through a recording `on_result`.
- Owner: agent infrastructure (tests).

**AUD-17 — Code paths without any test**
- Severity: minor. Area: tests.
- Location: `src/common/orchestration.py:206-207, 238-239, 245-246` (KeyboardInterrupt → `RunInterrupted`, `BrokenProcessPool`); `src/playfair/solve.py:408-418` (interrupted solve, all runs failed); `src/playfair/cli.py:164-165` (exit 130 with outputs written), `:181-190` (`check --result DIR`), `:379-384` in solve (`-v` per-step lines); `src/benchmarks/bench_playfair.py` (whole file); `src/common/fetch.py:285-294` (`default_runner`); `src/common/results.py:244-247` (timestamp suffix); `src/common/annealing.py:120-121` (K17 ValueError branch); summary of a failed run (`format_run_line` FAILED branch).
- Evidence: `grep` over `tests/` finds no reference to `RunInterrupted`, `BrokenProcessPool`, `--result`, `on_step`, or `bench_playfair`. `check --result` was exercised manually in this audit on all six folders (OK). Ctrl-C was not exercised.
- Why it matters: SPEC §8.4 promises "Ctrl-C: terminate workers, write the outputs of completed runs with `"interrupted": true`, exit 130". That promise is untested (see also AUD-18).
- Suggested fix: add infrastructure tests with fakes. (a) A fake worker raises KeyboardInterrupt after k results in `workers=1` → `RunInterrupted` with k results; `cmd_solve` writes files with `interrupted: true` and returns 130. (b) `check --result` on a directory written by the fake solve. (c) `-v` with `workers=1` prints the step lines. (d) `linear_schedule(0, 1, 1)` raises ValueError (kernel test, property).
- Owner: agent infrastructure (tests); student kernel test for K17 is a property test, allowed.

**AUD-18 — Ctrl-C with workers > 1 can end as exit 10 instead of 130 (plausible, untested)**
- Severity: minor. Area: worker termination / Ctrl-C.
- Location: `src/common/orchestration.py:236-246`.
- Evidence: on Ctrl-C the terminal sends SIGINT to the whole process group, including the pool workers. If a worker dies before the main process handles its own KeyboardInterrupt, `future.result()` raises `BrokenProcessPool`. The code turns that into `CodetheorieError("a worker process died …")` (exit 10) before the `except KeyboardInterrupt` branch is reached. No outputs are written. This is a race; whether it occurs depends on the timing of the signal delivery. It was not reproduced in this audit (that would require a long run).
- Why it matters: SPEC §8.4 and README promise exit 130 with partial outputs.
- Suggested fix: in the parallel loop, record that a KeyboardInterrupt or SIGINT was seen (e.g. install a SIGINT handler in the main process that sets a flag, or ignore SIGINT in the worker initializer with `signal.signal(SIGINT, SIG_IGN)` so that only the main process reacts). Map `BrokenProcessPool` after an interrupt to `RunInterrupted`. Test it with a fake worker that sleeps.
- Owner: agent infrastructure.

**AUD-19 — Progress line, "best so far" and CPU time include or exclude speculative runs inconsistently**
- Severity: minor. Area: progress/timing output.
- Location: `src/playfair/solve.py:390-397` (`on_result`), `:436` (CPU sum).
- Evidence: `on_result` is called for every completed task, including speculative ones that later turn out not to belong to the run sequence. The counter `[run k/60 …]` therefore runs past the number of runs in `runs.csv`. For example, playfair-solve-X has 6 runs and `terminated` 16, so up to 22 lines could be printed. "best so far" may name a discarded run. Conversely, `cpu_seconds` in key.json sums only the runs of the sequence, so the CPU spent on discarded speculative runs is not reported.
- Why it matters: progress output and timing are infrastructure promises (§8.6, §10.2.1). The report may quote CPU time.
- Suggested fix: label speculative completions (`[speculative]`), or print only once a task's status is IN; report `cpu_seconds_all` next to `cpu_seconds`.
- Owner: agent infrastructure.

**AUD-20 — SPEC defines `terminated` in two different ways**
- Severity: minor. Area: SPEC consistency.
- Location: `docs/SPEC.md:340` (§3.9: "tasks submitted but cancelled/terminated/discarded") vs `:969-971` (§8.4: "counts speculative tasks that were already running when the sequence was complete"); code `src/common/orchestration.py:181-182`.
- Evidence: the code counts every submitted task that is not in the sequence. That includes tasks cancelled before they started and tasks that completed and were discarded, which matches §3.9 but not §8.4. (Both texts agree that the value depends on timing, and the six key.json files confirm it: 7, 10, 16, 8, 7, 10.)
- Suggested fix: change §8.4 to the §3.9 wording.
- Owner: documentation.

**AUD-21 — A language whose runs all failed disappears from the summary**
- Severity: minor. Area: D14 / selection.
- Location: `src/playfair/solve.py:306-316`.
- Evidence: `summarise_languages` creates a `LanguageSummary` only for languages with at least one `done` run. A language with only `failed` runs is missing from the summary table and from `key.json.languages`. [S D14] says "display the result of each of the six languages". The failure is printed as a warning on stderr and appears in runs.csv.
- Suggested fix: show such a language with "failed" instead of a score (it is not passed to K10).
- Owner: agent infrastructure.

**AUD-22 — `solve --out DIR` leaves an empty directory behind on early errors**
- Severity: minor. Area: output directories.
- Location: `src/playfair/cli.py:145, 156-161`.
- Evidence: the output directory is created before the ciphertext is read. The clean-up on error runs only for the default timestamped directory (`args.out is None`). `solve short.txt --out X` (exit 3) leaves an empty `X/` (checked in this audit). A later run with the same `--out` still works (an empty directory is accepted).
- Suggested fix: create `--out` only after step 6 of §8.1 (or also remove it when it was created by this call and is still empty).
- Owner: agent infrastructure.

**AUD-23 — `pip install -e .` installs a top-level package named `src`**
- Severity: minor. Area: packaging / reproducibility.
- Location: `pyproject.toml:12, 18-19` (`playfair = "src.playfair.cli:main"`, `include = ["src*"]`).
- Evidence: after the rename, the import name is `src`. Installed into an environment, the package claims the generic top-level name `src`, which collides with any other project that does the same. The README marks the install as optional and runs with `python -m src.playfair` from the root, which works.
- Suggested fix: either keep the install documented as unsupported (remove the console script), or use a `src/`-layout with a real package name inside (`src/codetheorie/…`, which would undo D01). This is a decision for the student.
- Owner: agent infrastructure / student decision.

### Info

**AUD-24 — What the git history can and cannot establish about the kernel boundary**
- Severity: info. Area: CLAUDE.md compliance.
- Location: commits `f711602`, `a3e33cc`, `6da8c9f`, `89e5ac8`, `8934a12`, `1003af6`.
- Evidence:
  - `f711602` (result of agent prompt 02) contains exactly 20 `raise NotImplementedError("student kernel: …")` lines, one per registered kernel. So at that point the agent's output had no kernel bodies.
  - Kernel bodies first appear in `a3e33cc` ("Imp. common", written *inside* the docstrings with the stubs still in place) and `6da8c9f` ("Imp. playfair", moved into the bodies). Then come `89e5ac8` (K03/K20 filler update) and `8934a12` (K08 rolling index). AI_USAGE.md attributes none of these to an agent.
  - `89e5ac8` mixes agent work (prompt 02b: SPEC, CLI, config, output, tests, K03/K20 docstrings) and student work (K03/K20 bodies) in one commit, so the history cannot separate the two inside `prepare.py`. Only the prompt's instruction ("Do not change the bodies") and the student's statement attribute the bodies.
  - `1003af6` recorded `codetheorie/kernels.py` as deleted and re-added. A file-by-file diff against `8934a12` shows that in all seven kernel modules and in `kernels.py` only import lines, module paths and docstring module names changed; no kernel body changed.
  - All commits carry the student's git identity. Git records who committed, not who typed the code. The history is therefore consistent with the division of work but cannot prove it.
  - The guard test (`tests/test_guard.py`) checks markers and the location of stub errors, not authorship.
- Suggested fix: state this honestly in the report (AI usage section). Keep future agent and student changes in separate commits.
- Owner: documentation.

**AUD-25 — Kernel bodies follow the agent-written pseudocode closely**
- Severity: info. Area: report / oral discussion.
- Location: e.g. `src/playfair/prepare.py` K03 (pseudocode `:262-277` vs body `:306-328`), K20, `src/common/annealing.py` K18, `src/playfair/attack.py` K19.
- Evidence: the docstrings (agent) contain step-by-step pseudocode. Several bodies are one-to-one transliterations of it (same variable names `alternative`, `inserted`/`p`, `pairs`, `out`). CLAUDE.md requires the pseudocode, so this is allowed. But PLAN §2 says "No kernel code comes from AI", and the report must say where AI was used.
- Suggested fix: the report should say that the agent supplied contracts, pseudocode and hints for every kernel and that the student wrote the bodies from them. In the oral discussion, be ready to explain each kernel without the docstring (wrap-around, rectangle order, filler choice, Δ/T scale, best vs final state).
- Owner: documentation (student).

**AUD-26 — Reproducibility verified from the result folders**
- Severity: info. Area: seeds, filler independence, round-based stopping (D11, §8.4, S03).
- Location: `results/*/key.json`, `results/*/runs.csv`.
- Evidence (compared field by field, excluding `seconds`):
  - `playfair-solve-X-20240228` vs `playfair-solve-Q-20240228`: the 12 rows of runs.csv are identical (seed, iterations, accepted, scores, keys, preview). So the filler does not influence the search (S03).
  - `playfair-solve-X-20240228` vs `playfair-exhaustive-20240228`: indices 0–11 (rounds 0–1) are identical. Run seeds are mode-independent (§8.2).
  - Default mode stops at the end of the first round that contains a solved run. For the generated seeds, en is solved at index 1 (round 0): 6 runs, `stop_round` 0. For seed 20240228, en is solved at index 7 (round 1): 12 runs, `stop_round` 1.
  - Exhaustive mode: once en is solved, no further en runs follow (indices 7, 13, … are absent, or 13, 19, … for seed 20240228). The others continue until 60 runs; the last round (11) is partial in language order (nl, de, fr get 12 runs; es, it 11), and `stop_round` is null, as §8.4 specifies.
  - All six folders give the same canonical key (equal hash), the same `full_avg` (−10.025136, as in S02), `reencrypt_ok` true, keyword verdict "keyword" (tail 10), and the same `plaintext.txt` (equal hash). `key_found` differs between seeds but is canonically equal (§5.7); the three folders with seed 20240228 have the same `key_found`.
  - `check --result` gives `re-encryption: OK` for all six.
- Not verifiable from these folders: independence of `--workers` (all six used 12 workers). It is covered only by the fake tests `test_results_independent_of_workers` and `test_solve_independent_of_workers` (workers 1 vs 3).
- Owner: —

**AUD-27 — The "solved" threshold is close to the score of the correct key under wrong-language tables**
- Severity: info. Area: threshold / language choice (B4, A5).
- Location: `results/playfair-exhaustive*/runs.csv` (`equivalent_to_best` column).
- Evidence: runs with the fr, de and it tables found the canonical best key (`equivalent_to_best = true`) and scored the correct decryption at −11.918 (fr), −12.220 (de) and −12.644 (it). That is only 0.42 nats per 4-gram below the threshold −11.5. So the threshold separates "right key in the right language" from "right key scored in the wrong language" with a small margin. The language choice (highest `full_avg`, K10) is what decides, and it clearly picked en (−10.025).
- Why it matters: for the report (threshold choice, Q01) and for reuse in Opgaven 1/3/4. A language closer to English, or a shorter text, might cross the threshold in a wrong language. That would stop the default mode with a "solved" run in the wrong language. The final language would still be chosen by score.
- Suggested fix: mention this in the report; optionally record in DECISIONS that "solved" means "readable in some language", not "language identified".
- Owner: documentation (student).

**AUD-28 — Minor remarks on kernel bodies (no wrong results)**
- Severity: info. Area: kernels.
- Location / evidence:
  - K16 `src/common/annealing.py:78` uses `rng.uniform(0, 1)` instead of `rng.random()` (SPEC §7.3). `uniform(a, b)` is `a + (b − a)·random()`, so it gives the same value and the same random stream. It is equivalent, but differs from the SPEC wording.
  - K19 `src/playfair/attack.py:334-335` builds `make_square(key)` (permutation check + dict) for every candidate. This is correct, and the speed is now adequate (AUD-7), but it is the obvious remaining cost (§12.2).
  - K06 `src/playfair/cipher.py:188-195` raises ValueError without a message (see AUD-15).
  - K20 `src/playfair/prepare.py:396-399` raises IndexError on odd-length input (the contract says even, and every caller passes even text).
  - The kernel bodies have almost no comments of their own; the comments are in the agent's docstrings. For "voldoende commentaar" the student may add a few lines in K08 (already present), K15 and K18.
- Owner: student kernel.

**AUD-29 — Test oracles: what is derived and what is given**
- Severity: info. Area: tests / CLAUDE.md test sources.
- Location: `tests/playfair/test_prepare.py:142-152`; `tests/playfair/test_prepare.py:155-179`.
- Evidence: TRAPCASES D1–D4 give *ciphertexts* (`CPTLMTNR`, `SLYKWK`, `FRYK`, `KWKWKW`). They give the prepared forms only partly: `BOXQ` (D3) and `III` (D4). `test_trap_preparation` expects `BALXLOON`, `TAXQXI`, `BOXQ`, `IXIXIX`. These come from SPEC §5.3/§11.2, which the student approved, and the docstring honestly says "derived from ASSUMPTIONS D". The CLI tests check the D ciphertexts themselves. The random invariant test `test_preparation_invariants` would accept a K03 that inserts superfluous fillers: `"AB" → "AXBX"` satisfies every checked invariant. Only the golden vectors catch that. None of the validators (`_is_valid_preparation*`, `_kind`) is an implementation of a kernel. All other kernel-test expected values were checked against PLAYFAIR_MODEL §6, TRAPCASES, the student-supplied 02b values (`prompts/02b_filler_flag.md` point 4) or properties, and recomputed by hand in this audit.
- Owner: agent infrastructure (tests).

**AUD-30 — PLAYFAIR_MODEL §9 questions 2 and 4 were never put to the teacher**
- Severity: info. Area: open questions.
- Location: `docs/PLAYFAIR_MODEL.md:170-177`; `docs/SPEC.md:1520-1529` (§15.1 has T1 and T2 only); `dev_notes/PLAN.md` §8.2.
- Evidence: §9 asks four questions: variant; doubled X / odd X; language; form of the reported plaintext. SPEC §15.1 copies only 1 and 3, and they were answered from memory (S01). Questions 2 and 4 are exactly the points where the data surprised (Q filler, S02) and where the result is presented (prepared vs clean text). This predates the restructuring.
- Suggested fix: ask questions 2 and 4 (e-mail) before the oral discussion, or state in the report that the Q filler is inferred from the data (S02).
- Owner: documentation (student).

**AUD-31 — `pytest -m slow` (synthetic end-to-end)**
- Severity: info. Area: tests / runtime claims.
- Location: `tests/playfair/test_end_to_end.py`.
- Evidence: **7 passed in 366 s (6.1 min)**. Every language was solved in its first restart: each `test_synthetic_solve_per_language[…]` took 40.4–41.3 s, which is one 300 000-iteration run in one process. `test_cli_solve_synthetic_english` (6 languages, all CPUs, `--seed 1`) took 120.6 s. README §6 says "≈ 15–40 min" for `pytest -m slow`. A single-process run now takes ≈ 41 s, against the planning prototype's 115 s that README §6 and SPEC §12.2 still quote. This supports AUD-7: the kernels are about 2.8× faster than the documented reference point.
- Suggested fix: update README §6 (`pytest -m slow` ≈ 6–10 min; one run ≈ 41 s in one process, ≈ 105–112 s with 12 parallel workers).
- Owner: —

**AUD-32 — SPEC example values not updated to `max_runs` = 60**
- Severity: info. Area: SPEC consistency.
- Location: `docs/SPEC.md:1168` (§10.2.5: "Runs: 12 of max 80"); `:1547` (Q03 answer "up to a limit of 80 runs", with a note).
- Evidence: the example output line still shows 80. The Q03 answer is the student's literal answer and carries an S04 note, which is fine as history.
- Suggested fix: change the example to "of max 60".
- Owner: documentation.

---

## Checked and found correct

Kernels (against PLAYFAIR_MODEL §2–§6, SPEC §5, §7; edge cases probed directly):

- **K01** `square_from_keyword`: J → I before the duplicate check; first occurrence kept; tail from PLAYFAIR25. PALMERSTON, JUPITERJ (D11), all three D12 variants, empty keyword, and permutation input unchanged. Always 25 distinct letters without J.
- **K02** `letter_positions`: `(n // 5, n % 5)`; PALMERSTON examples of §5.1.
- **K03** `prepare_plaintext`: pairs, not neighbours (DINNER untouched); advance by one after a filler; padding; I-J counts as doubled (`AARDRIJK…`); alternative filler for both doubled and padding cases (`XXX` → `XQXQXQ`, `QQQ` with F = Q → `QXQXQX`); empty input → empty. All golden, D1–D4, D6 and 02b values.
- **K04/K05**: row/column wrap-around (`ON→NR`, `LX→TL`); rectangle order (first output letter in the first letter's row); decryption with non-negative mod. All 600 ordered pairs on 50 random squares: no equal output letters, mutual inverses, reverse-pair property.
- **K06/K07**: non-overlapping pairs; K06 rejects odd length, J, and equal pairs; K07 keeps fillers and I. Round trips in both directions. 25 equivalent squares encrypt identically; the transpose does not; D13 with the shifted square.
- **K08/K09**: overlapping 4-grams across digraph boundaries; natural log; sum (K08) vs average over ℓ − n + 1 (K09); 0.0 below n; ValueError in K09 below n. The rolling index `(idx % 26^(n−1))·26 + c` is correct, also for n = 1.
- **K10/K11**: descending score, ties alphabetical, a permutation of the keys; empty input → empty list.
- **K12–K15**: the three swaps on PALMERSTON (SPEC §11.9 values recomputed by hand); the input is never changed; K15 always returns a different permutation; frequencies 0.90/0.05/0.05 via `MUTATION_PROBABILITIES`; distinct pairs via `rng.sample`.
- **K16**: Δ ≥ 0 always accepted (including Δ = 0); `u` drawn only for Δ < 0; exp underflow → never accepted.
- **K17**: 100 steps 46.0 → 0.46 (never 0), T_k = t0 − k·t_step computed directly; `(0.46, 0.46, 1)` → one step. Rounding of a non-integer ratio is safe: the last T is ≥ t_step/2 > 0. Only K = 0 is a problem (AUD-12).
- **K18**: the initial state is scored once; Δ = candidate − current; best kept separately from current; `best_score ≥ final_score`; `on_step` once per step with cumulative counts; the result carries best and final.
- **K19**: slices the ciphertext once; the score is the K08 sum on the first `score_letters`; K15 + K17 + K18; `best_score` equals a re-scoring of `best_state` (test).
- **K20**: decides on the original digraphs; removes F only when the next pair starts with the same letter; one final F; never G; no J restored. `TAXQXI`/`TAQXQI` unchanged.
- `run_one` uses `best_state` (not `final_state`) for the full decryption and the scores (§8.5).

Infrastructure:

- CT2 loader: 7-bit length prefix (≤ 5 bytes); UTF-8; magic, language and n against the file name; duplicate or missing A–Z letters; exact table size `4·L^n`; NaN/±inf/positive values; per-n mass tolerance (D03); big-endian byte swap; projection by *character* positions (de L = 30, es L = 27) and renormalisation by `ln(mass_az)`; per-process cache. LD1–LD11 are each produced by a test. The real files pass (`data/ct2/SOURCE.json`, commit `4c8f2bb…`, the same commit as D03).
- Fetch: sparse, blob-less clone; never `-sp` files; SOURCE.json with sha256; idempotency without network (tested); git missing → exit 4.
- Ciphertext validation §9.2 in order: foreign character → exit 3 with 1-based position; J → I with warning; odd length → drop the last letter with warning; equal pair → exit 3 with the exact message; case and whitespace silent. D7–D10 via CLI and unit tests. The Opgave 2 facts (3404 letters, 1702 digraphs, 25 letters, no J, 0 equal pairs, 298 distinct digraphs, IoC 0.0537) match PLAYFAIR_MODEL §7.
- Plaintext validation §9.1: the D5 message is exact; tabs and newlines are removed; only ASCII a–z is upper-cased (`é`, `Ä`, `ı`, `ß` are foreign).
- `--filler`: case-insensitive, one PLAYFAIR25 letter. It is validated before input, kernels, data or output directory are touched (`isascii()` guard against `ß`/`ı` upper-casing). It reaches K03 (encrypt), K20 (decrypt `--clean`, solve), key.json, the clean-up header and the summary. It does not affect search, re-encryption or `check` (confirmed by AUD-26).
- Run planning: index = round·L + j; seed = `derive_seed(master, "playfair", language, restart)`, the same in both modes; the default mode plans exactly `max_runs` candidates; the exhaustive mode plans the full grid and is capped by `max_tasks`. The rng is used first by `random_key`, then by K19.
- Round-based stopping (`classify`): statuses are monotone; speculation only over UNKNOWN candidates; a success becomes "known" only at the round boundary (the whole stop round runs); the exhaustive mode is per group, with a partial last round in language order. Results depend on outcomes, not on timing. Verified on real data (AUD-26) and with fakes for workers 1 vs 3.
- Worker termination: non-cancellable OUT futures become "zombies" that keep their slot; `terminate_workers()` (3.14) when the sequence is complete and tasks are still running; `shutdown(wait=True)` otherwise.
- Alternatives: all languages, within `best − tie_margin`, deduplicated by canonical key (best run kept), sorted alphabetically, `[]` below 2 keys (D15 test with fakes).
- Canonical form: A moved to (0, 0) = the alphabetically smallest shift; idempotent. Keyword recognition: longest strictly increasing suffix over all 25 shifts, ties to the smallest shift, verdicts 8 / 6–7 / ≤ 5 (Q05).
- Output files: the key.json schema keys of §10.2.1, runs.csv header and formatting (6 decimals, `true`/`false`), the plaintext_clean header with the filler, UTF-8 and `\n`. Exit codes 0/1/2/3/4/5/10/130 mapped in `run_main`; `solve` exits 1 on not solved or re-encryption mismatch.
- Seeds: no module-level `random.*` call anywhere in `src/` or `tests/`; a generated seed is printed and recorded (`seed_generated`).
- `data/` and `results/` are git-ignored and not in `git ls-files`; the fixtures record their sources (`tests/fixtures/SOURCES.md`).
- English: all code, comments, docs and commit messages are English. Dutch appears only in `assignment/` and as quotations of the course notes.
- Consistency of values: threshold −11.5, tie margin 0.05, `max_runs` 60, filler default X / alternative Q (X for every other filler), schedule 46 → 0.46 × 100 × 3000, 600 scored letters, mutation probabilities 0.90/0.05/0.05 and keyword tails 8/6. These agree in ASSUMPTIONS (B4 60), DECISIONS (S03, S04, Q05 amendment), SPEC §7.5, `config.py`, the CLI defaults, README §3, and the parameters of all six key.json files.
- Restructuring: apart from AUD-1, AUD-9 and AUD-10, every sentence of `8934a12:ASSUMPTIONS.md`, `DECISIONS.md`, `SPEC.md` and `PLAN.md` is present in the new files. SPEC changed only in paths, §2 layout and the D01 row; PLAN gained only its "internal plan" header. `.gitignore`, `pyproject.toml`, the README commands, and the LD1 and fetch paths all point to `src/…`, and the README commands run as written. `OPENQ.md` and `ACTIVEQUEUE.md` are empty templates, as stated (the open questions stay in SPEC §15).

---

## Readiness for submission (report outline of PLAN §11)

| Report part | Available in the repository | Missing or to fix |
|---|---|---|
| 1. Cipher model and conventions | PLAYFAIR_MODEL §1–§6, SPEC §5, ASSUMPTIONS A1–A4; S01–S03 (Q filler from the data) | state that T1 was recorded from memory (S01), and questions 2/4 (AUD-30) |
| 2. Attack | SPEC §7 (score in nats, 600 letters, linear schedule 46 → 0.46, 90/5/5 mutations, threshold −11.5, rounds and restarts, language choice), PLAYFAIR_MODEL §8 (why linear, not geometric) | the threshold margin remark (AUD-27); the umlaut assumption Q16 (ä → A …) |
| 3. Result | the six result folders: language en, canonical key, keyword verdict, re-encryption OK, `full_avg` −10.025 | current runtimes (AUD-7); choose which folder is "the" result and cite its seed and command; X/I-J presentation (B5, filler Q) |
| 4. Validation | golden vectors, trap cases, property tests (269 tests green), re-encryption check, synthetic end-to-end tests, verification 03, this audit, reproducibility evidence (AUD-26) | the fixed D13 entry (AUD-1); the ruff-clean state (AUD-4) |
| 5. AI usage | AI_USAGE.md, prompts 01–04, CLAUDE.md division of work | the restructuring row (AUD-2); the pseudocode statement (AUD-25); what git can and cannot show (AUD-24) |
| 6. References | course notes ch. 1 Ex. 1.3 pp. 19–21, slides les 1 (15–18); CT2 LanguageStatistics (Apache-2.0, commit `4c8f2bb2794e2263a0fd11bf1425f4badd7fef45`); Aldarrab & May arXiv:2012.15229; NLTK Gutenberg (LANGUAGE_DATA §4) | Python 3.14 and tools used; the fixture independence limitation (SOURCES.md) |

Also needed for submission: README Status and result section (AUD-5); the report file itself (AUD-6).

---

## Cross-reference with `prompts/03_verification_answer.md`

This section was written only after all findings above were fixed. The verification of
2026-11-17 (black box, result folders `results/playfair-20261117-211140/` (R1) and
`results/repro/` (R2), both no longer in the working tree) is compared item by item with
the state of 2026-11-29.

| 03 item | 03 verdict / open point | State now | This audit |
|---|---|---|---|
| Check 1–8 (inputs, key, keyword, CLI cipher checks, result, plaintext, scores, output format) | PASS | Still true for the six new folders: same canonical key, `full_avg`, keyword verdict and plaintext hash in all six; `check --result` OK; trap cases and golden vectors pass via CLI and tests. | AUD-26; "Checked and found correct" |
| Check 4 / open point 6: F3 for `solve` not checked | NOT CHECKED | Covered by `tests/playfair/test_cli.py::test_filler_validation` (solve exits 2 before the ciphertext, data or output directory is touched). This audit did not run it by hand either, since the test covers it. | — (resolved by tests) |
| Check 7: the de run finds the same canonical key with −12.22 | explained | Seen again: fr −11.918, de −12.220, it −12.644 for the correct key in the exhaustive folders, close to −11.5. | AUD-27 (new: the threshold-margin consequence) |
| Check 8 / open point 6: screen summary of §10.2.5 not saved | NOT CHECKED | Still not saved in any result folder (only the four files). Keep the stdout of the final solve for the report. | readiness table (part 3) |
| Check 9: reproducibility FAIL (80 vs 60 `max_runs`; `terminated` 9 vs 11) | FAIL (strict) | Resolved. The same-seed folders now use the same `max_runs` = 60. Their runs.csv are identical except `seconds`, also across `--filler X`/`Q` and across default/exhaustive for rounds 0–1. SPEC §8.4 now states that `terminated` is timing-dependent (commit `5b022c5`). | AUD-26; AUD-20 (SPEC §3.9 and §8.4 still define `terminated` differently) |
| Check 10 / open point 3: worst case unproven, projected 1 168–1 204 s | NOT CHECKED | Measured: 60-run exhaustive solves took 626 s and 640 s; mean run 105–112 s (12 workers). C2 holds with a large margin. But README §6, SPEC §12.3, the Q17 note and S04 still give 238 s / ≈ 20 min, and the benchmark has still never been run (`src/benchmarks/results/` does not exist). | AUD-7 |
| Open point 1: `instructions.txt` says "x", the data show Q | report it | Unchanged; documented in S01–S03 and SPEC §15.1 T1 note. Not repeated as a finding here, but the report must say it (readiness part 1). | AUD-30 (related: teacher questions 2 and 4 never asked) |
| Open point 2: reproducibility run not like-for-like; which folder to cite | decide | R1 and R2 are gone; six new folders exist. A folder still has to be chosen as "the" result for the report. | readiness table (part 3) |
| Open point 4: stale numbers in SPEC (§7.5 `MAX_RUNS` 80, Q03, Q17, "rounds" vs "batches", D03 in §6.1/§6.2) | stale | §7.5 now 60; Q03 and Q17 carry S04 notes; §12.3 now distinguishes 10 rounds from 5 batches. **Still open:** D03 in SPEC §6.1/§6.2/§13 and the §10.2.5 example "of max 80". | AUD-8, AUD-32 |
| Open point 5: four deviations of the plaintext from the published text | verify | Not examined in this audit: CLAUDE.md forbids agents to recover the plaintext by any means, and the deviations are irrelevant to the code. | — |
| Open point 7: first-solve folder `results/playfair-20261117-010922/` | keep or remove | Removed, as were R1 and R2. So the evidence cited by S02 (first solve) and S04 (238 s measurement) is no longer in the working tree. The facts in S02 are reproduced by the new seed-20240228 folders; S04's measurement is not. | AUD-7 |
| Open point 8: save the verification prompt | do it | Saved as `prompts/03_verification.md`, but the AI_USAGE.md row still says "not yet saved". | AUD-2 |

Findings of this audit that 03 could not see (it did not read code, tests or history):
AUD-1 (D13 corruption, which came after 03), AUD-3 (K10 in the fakes), AUD-4 (ruff),
AUD-5 (README status), AUD-9–AUD-11 (restructuring), AUD-12–AUD-23 (code and tests),
and AUD-24/AUD-25 (what the history shows about the kernel boundary).

Note for the student: `prompts/03_verification_answer.md` (committed) contains the full
key, the keyword and a description of the plaintext source. That is consistent with the
student's own solve, but it means the solution is in the repository's history. Decide
whether that is intended before the repository is shared.
