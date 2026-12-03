# 12 — Fixes of the Opgave 3 audit (agent part): answer

Session of 2026-12-02, HEAD `550f62a` (working tree: only `prompts/12_adfgvx_audit_fixes.md`
staged). Before starting: `ruff check .` clean, `pytest -m "not slow"` green (621 passed,
37 deselected, 29.2 s). Nothing is committed. `solve` was never run on the Opgave 2 or
Opgave 3 file; on those files only `check`, `check --result` and `morse` were run. No key,
square or plaintext of Opgave 2 or 3 is written in any file of this prompt.

## (1) Items

| Item | Status | Files |
|---|---|---|
| A1 (AUD3-6) | done | `docs/SPEC_ADFGVX.md` (status line, tag list, §14 intro, §15.2) |
| A2 (AUD3-6) | done | `dev_notes/DECISIONS.md` (D27 note, D39 title) |
| A3 (AUD3-6, S-f) | done; a dated note added under the options, because option (b) says "(no penalty needed)" | `dev_notes/ASSUMPTIONS.md` (XA8) |
| A4 (AUD3-6) | done | `src/adfgvx/phase2.py` (K39 docstring), `tests/adfgvx/test_phase2.py` (docstring), `src/adfgvx/config.py` (comment) |
| A5 (S-b … S-f) | done | `dev_notes/DECISIONS.md` (S07, S08), `dev_notes/ASSUMPTIONS.md` (notes in XA4, XC1, XC5) |
| A6 (AUD3-13) | done; `dev_notes/PLAN.md` NOT added to the claude.ai cleanup row (S-g) | `AI_USAGE.md` |
| B1 (AUD3-4, S-c) | done | `docs/SPEC_ADFGVX.md` (§2.2, §9.10, §12 intro, D30), `README.md`, `pyproject.toml`, `src/adfgvx/phase1.py` and `src/adfgvx/phase2.py` (module docstrings), `tests/adfgvx/test_phase1.py`, `tests/adfgvx/test_phase2.py` |
| C1 (AUD3-3) | done, passes | `tests/adfgvx/conftest.py`, `tests/adfgvx/test_phase2.py`, `tests/adfgvx/test_end_to_end.py`, SPEC §12.7 |
| C2 (AUD3-7) | done, passes | `tests/adfgvx/test_end_to_end.py`, SPEC §12.7 |
| C3 (AUD3-5) | done, passes | `tests/adfgvx/test_phase2.py`, SPEC §12.6 |
| C4 (AUD3-8) | done, passes | `tests/adfgvx/fakes.py`, `tests/adfgvx/test_solve_infra.py`, SPEC §12.10 |
| C5 (AUD3-10) | done, passes | `tests/common/test_transposition.py`, SPEC §12.1 |
| D1 (AUD3-11, S-e) | done | `src/adfgvx/check.py`, `tests/adfgvx/test_morse.py`, `tests/adfgvx/test_check.py`, SPEC §10.2 and §12.10, `README.md` |
| D2 (AUD3-12) | done | `src/adfgvx/solve.py`, `src/adfgvx/output.py`, `tests/adfgvx/fakes.py`, `tests/adfgvx/test_solve_infra.py`, SPEC §6 and §11.2, §12.10 |
| D3 (AUD3-14) | done | `src/adfgvx/cli.py`, `src/common/transposition.py` |
| E1 (AUD3-15) | done | `README.md` |

No item was stopped. No test failed.

Details:

- **C1** `test_end_to_end_with_digits` (kernel, slow, data): exit 0; key length 7; letters
  right on **100 %** of the true letter positions (no rotation; the rotated alignments give
  3.7 %); 2 different digit symbols = n − 26 (n = 28); best run en, `full_avg` −9.623; the six
  runs of the wrong candidate (L = 9) are not solved (best −15.83). Only 2 of the 8 true
  digit positions hold a digit (the S05 trade-off, as AUD3-17). Solve time 14.5 s
  (phase 1 7.5 s, phase 2 7.0 s).
- **C4** the interruption is raised the way the Playfair test does it: a fake kernel raises
  `KeyboardInterrupt` with `--workers 1` (`interrupting_climb_order` for phase 1,
  `interrupting_search_substitution` for language `de` in phase 2), so the real
  `run_rounds` turns it into `RunInterrupted`. Three tests: phase 1 → 130, no stdout, output
  directory removed; phase 2 with `--languages en,de` → 130, files written with
  `"interrupted": true`, 1 completed run; phase 2 with `--languages de,en` → 130, nothing
  written, directory removed.
- **D1** existing test changed: `test_letters_warnings` in `tests/adfgvx/test_morse.py`
  expected `removed 2 whitespace characters` for `"dxgx FFDG\n"`; it now expects 1 (the final
  newline is silent). New: `test_letters_outer_whitespace_is_silent`,
  `test_letters_inner_whitespace_warns`, `test_check_letters_file_with_final_newline`
  (through the CLI). The error position of a foreign character is still counted in the raw
  input (XD9 unchanged). `python -m src.adfgvx morse -i assignment/03-OPGAVE-adfgvx.txt |
  python -m src.adfgvx morse` no longer prints a warning.
- **D2** `Phase1Run` gets an internal field `cpu_seconds` (default 0.0) filled with
  `time.process_time()` in `run_phase1_one`; `phase1.csv` (explicit column list) and the
  `key.json` schema are unchanged. With `--workers` > 1 the total adds the climbs'
  `cpu_seconds` instead of their wall `seconds`. The summary drops "CPU …" from the
  `Phase 2` line and prints `CPU (whole solve): <x> s` on its own line after the language
  table, before `Best:`. Test changes: `test_solve_writes_the_files` (asserts the new line and
  its place), `test_results_do_not_depend_on_workers` (its helper now zeroes `cpu_seconds` of
  `Phase1Run` too), new `test_phase1_cpu_is_measured_per_climb` (a fake climb sleeps 0.2 s:
  wall ≥ 0.2 s, CPU < 0.1 s; measured total CPU 0.01–0.16 s against 1.6 s of climb wall time).
- **D3** `resolve_key` calls `keys.parse_keyword(args.keyword, kernels)`, whose body is exactly
  the two removed lines (normalise, then K21), so the positions, the word and the warnings are
  identical; `tests/adfgvx/test_cli.py` is green. No output added.

## (2) Edits of SPEC_ADFGVX, ASSUMPTIONS and DECISIONS (place → old → new)

### docs/SPEC_ADFGVX.md (27 places tagged "(change 12)")

| Place | Old | New |
|---|---|---|
| status line | "amended 2026-12-02 by decision S05 (prompts/09_adfgvx_digit_rule.md)" | "… by decision S05 (…), by decision S06 (default P = −60 again) and by the audit fixes of prompts/12_adfgvx_audit_fixes.md (decision S08) (change 12)" |
| tag list, (decision S05) | "it overrides … including answer QX03 on the default of P" | "… on the default of P until decision S06" |
| tag list | — | new tags **(decision S06)** (the default of P is −60 again; overrides S05 on that default) and **(change 12)**; "decision S05" → "decision S05 or S06 carries its tag" |
| §2.2 extra | "numpy MAY be used only inside the phase-1 kernels K27–K29" | "… only inside the `solve` kernels K27–K29 and K41 (decision S08, AUD3-4); today only K41 uses it" |
| §2.2 | "the phase-1 kernels need no fallback path"; "K27–K29 import it inside their body"; "every test that calls K27–K29 or runs `solve` … starts with importorskip" | "the kernels need no fallback path"; "K27–K29 and K41 import it …"; "every test that calls K41 or runs `solve` with the real kernels calls importorskip; the K27–K29 tests do not" |
| §6 `Phase1Run` | — | `cpu_seconds: float = 0.0  # process_time of the climb; not in phase1.csv` |
| §9.10 | "a phase-1 kernel that imports it does not fail here" | "a kernel that imports it (K27–K29, K41) does not fail here" |
| §10.2 letters step 2 | "Remove whitespace; if any: warning" | leading/trailing whitespace silent and not counted (decision S08); inner whitespace removed with the warning, `k` counts only the inner whitespace |
| §10.2 examples | — | `DXGXFFDG` + `\n` → no warning; `"  DXGX"` → no warning; `dxgx FFDG` + `\n` → whitespace warning (1) + lower-case warning (4) |
| §11.2 summary example | `Phase 2: … wall 24.0 s, CPU 510.2 s` | `Phase 2: … wall 24.0 s`; new line `CPU (whole solve): 530.0 s` before `Best:` (= the `cpu_seconds` of the key.json example) |
| §11.2 text | — | what `CPU (whole solve)` contains (main process + process_time of every climb and run in a worker) |
| §12 intro | "Every test that calls K27–K29 or runs `solve` …" | "Every test that calls K41 or runs `solve` …; the K27–K29 tests run without numpy" |
| §12.1 | — | row "K22 errors" |
| §12.6 | — | K41 score invariant test (C3) |
| §12.7 | — | wrong key lengths never solved (C2); end to end with digits (C1) |
| §12.10 | — | letters whitespace (D1), Ctrl-C (C4), CPU time (D2) |
| §14 intro | "D27 is amended by S05." | "D27 is amended by S05 and S06" |
| §14 D30 row | "K27–K29 MAY import numpy …"; "Tests use importorskip" | "K27–K29 and K41 MAY …; today only K41 does"; "Tests that call K41 or `solve` with the real kernels use importorskip" |
| §15.2 S05 row | "… K38 unchanged; P default 0" | "… P default 0, −60 again by S06" |
| §15.2 | — | new row S06 (P default −60 again; S05 stays; D27, D39 amended) → §4.1, §8.1, §8.5, §11.1, §12.10, §14 |

Search for "P = 0", "default 0", "0.0" next to the penalty: the remaining hits are historical
and correct (§8.1 "with P = 0 a digit position counts …" explains S06; QX03 row "default
briefly 0"; D39 row "`DIGIT_PENALTY = 0.0`, since S06 `−60.0`"). The student answers of §16
are unchanged.

### dev_notes/ASSUMPTIONS.md

| Place | Old | New |
|---|---|---|
| XA8, under the options | — | "Note (2026-12-02, prompt 12): option (b) says "(no penalty needed)"; the decision keeps a penalty in (b) (default P = −60, decision S06) …; the option text is kept as written." |
| XA8 Decision (S-f) | "Decision: (a), The default value is P = -60; …" | "Decision: (b) with the default P = −60 (decisions S05 and S06, 2026-12-02). Originally (2026-11-30): (a), The default value is P = -60; …" (original sentence verbatim; the two notes kept) |
| XA4 | — | Note (2026-12-02, prompt 12, S08, AUD3-11): letters, leading/trailing whitespace silent, inner whitespace warns |
| XC1 | — | Note (2026-12-02, prompt 12, S08, AUD3-4): numpy is used by K41; allowed in K27–K29 and K41; today only K41 |
| XC5 | — | Note (2026-12-02, prompt 12, S08, AUD3-9): the three validators of test_phase2.py are allowed |

### dev_notes/DECISIONS.md

| Place | Old | New |
|---|---|---|
| D27 | — | Note (2026-12-02, prompt 12): the check `P ≤ 0` stays; the default is −60 (S06 amends D27 and D39; briefly 0 between S05 and S06); the XA8 window no longer applies |
| D39 title | "… formula tests unchanged" | "… formula tests unchanged (superseded by S06)" |
| before D-999 | — | S07 "Deadline of Opgaven 2 and 3 moved to 8 December 2026" and S08 "Answers to the Opgave 3 audit (prompt 11)" (Who: Daniil Sukhovii; 2026-12-02; accepted) |

The Who and Decision lines of D36–D39 are unchanged (they still say "to be approved by the
student" and "accepted"; see (6)).

## (3) Checks

**Kernel bodies.** A throw-away script in the session scratch directory (outside the
repository) parsed, at HEAD and in the working tree, every function preceded by
`# STUDENT KERNEL` in the twelve kernel modules and compared the source after the docstring:
`kernel functions compared: 42 (registry: 42, K21-K42: 22); identical: 42; different: 0`.
All bodies K01–K42 are byte-identical to HEAD. Docstrings changed only for K39 (one citation).

**ruff:** `ruff check .` → "All checks passed!".

**pytest:** whole suite 677 passed, 0 failed, 0 skipped (C1 included; all Playfair tests green), see (4).

**check --result:** `python -m src.adfgvx check assignment/03-OPGAVE-adfgvx.txt --result
results/adfgvx-solve-20240228` → exit 0, `re-encryption: OK`, no warning;
`python -m src.playfair check assignment/02-OPGAVE-playfair.txt --result
results/playfair-solve-Q-20240228` → exit 0, `re-encryption: OK`.

**No numpy (B1).** A temporary venv in the scratch directory (Python 3.14.10, pytest 9.2.0,
no numpy): `pytest tests/adfgvx/test_phase1.py tests/adfgvx/test_phase2.py
tests/adfgvx/test_end_to_end.py` (all markers) → **87 passed, 9 skipped**, 0 failed. Skipped:
the module `test_end_to_end.py` (module-level `importorskip`, 24 tests) and the 8 tests that
call K41 (`test_search_substitution_per_language` × 6, `test_digits_are_the_rarest_symbols`,
the new `test_search_score_is_the_symbol_score`). `test_phase1.py` no longer has the
module-level `importorskip` (none of its tests uses numpy) and runs completely.

**S06 margin (C2).** Highest `full_avg` of a run whose key length is not the true L, over the
ten `test_end_to_end` messages and `test_even_key_length`: **−12.606** (message L = 4, wrong
candidate L = 8, a multiple of the true L), i.e.
2.1 nats below the threshold −10.5. The other cases: −13.91 (L = 2) and −14.86 … −17.03.
The right runs scored −9.29 … −9.87. For the digits test (C1) the wrong candidate's best was
−15.83. No margin is asserted.

## (4) Runtimes (E1, this machine: 12 logical CPUs, Python 3.14.10, 2026-12-02)

| Command | Result | Wall time |
|---|---|---|
| `pytest -m "not slow"` | 638 passed, 39 deselected | 31.2 s |
| `pytest -m slow tests/adfgvx` | 32 passed, 272 deselected | 318 s (5 min 18 s) |
| `pytest` (everything) | 677 passed, 0 failed, 0 skipped | 696.2 s (11 min 36 s) |

README: the Opgave 3 "Test" section has the first two rows; the §6 rows are labelled
"Opgave 2 only (measured 2026-11-30)"; the whole-suite figure is added with its date.

## (5) Interpretations

1. **D2, internal field.** The prompt forbids new columns or `key.json` fields; the per-climb
   CPU time needs a carrier inside the program, so `Phase1Run.cpu_seconds` was added as an
   internal dataclass field (keyword, default 0.0, listed in SPEC §6). Not written anywhere.
2. **D2, place of the line.** "On its own line": `CPU (whole solve): <x> s` directly before
   `Best:`, so that the `Phase 2` line stays next to its language table. No whole-solve wall
   time was added to the screen (it is in `key.json`).
3. **B1, phase2 module docstring.** Not listed in B1, but it is where a student reading K41
   looks; one sentence added (numpy allowed inside K41, why `solve` needs numpy). Kernel
   docstrings of K27–K29 and K41 unchanged.
4. **B1, test_end_to_end.** Its module-level `importorskip` stays: every test in it runs
   `solve`'s machinery with the real kernels (`test_phase1_finds_the_key_length` reaches only
   phase 1, which does not need numpy today, but it is part of the solve suite; SPEC §12 says
   tests that run `solve` with the real kernels skip).
5. **C1, rotation.** "Agrees on ≥ 95 % of the true letter positions (or a rotation by one
   symbol)": the found text and its two rotations are each compared with the true text on the
   letter positions; the best of the three must reach 95 %.
6. **C3** carries `slow` and `data` besides `kernel`: it runs a (short) search, and CLAUDE.md
   says such tests carry `slow`; it needs the CT2 table.
7. **C4** uses fakes that raise `KeyboardInterrupt` (as `tests/fakes.interrupting_search_one`
   for Playfair) instead of monkeypatching `run_rounds`; this exercises the real conversion
   in `run_rounds` and the CLI's exit 130.
8. **D1.** `removed_whitespace` now counts only the inner whitespace (the number in the
   warning), as for Morse slash mode. Character positions in the "not an ADFGVX letter" error
   still count from the first character of the raw input.
9. **SPEC tags.** "(change 12)" is defined in the tag list (it was not), and the new tests
   are listed in SPEC §12 so that §12 stays the test list. The "(decision S06)" tag text
   follows A1 literally.
10. **AI_USAGE.md.** The three rows for the old answer files and the two rows of this prompt
    are appended at the end (historical rows untouched), each saying that prompt 12 added it.
11. **S08** lists the S-labels with their AUD3 numbers; S-b is its own entry S07, as A5 asks.

## (6) Findings left to the student

Kernel bodies (student code; not touched here):

- **AUD3-5 / AUD3-16** `src/adfgvx/phase2.py:416-459` (body of K41 `search_substitution`):
  the numpy scorer (digram indices, `code − 65` so that digits become negative, the
  four-letter window mask, the rolling 4-gram index, `P · #digits`, line 446) has no comment.
  Suggested: four or five comment lines, and one line stating that the inner score is an
  equivalent of K39 ∘ K26 (`symbol_score(polybius_decode(...))`). The invariant now has a test
  (C3); it passes (|difference| ≤ 1e-6).
- **AUD3-10** error messages: `src/common/transposition.py:169` (K22: `length < 1` raises
  "n must be non-negative"); `src/adfgvx/square.py:260` (K26: an odd length raises "invalid
  intermediate symbol"); `src/adfgvx/phase2.py:65` (K36 `swap_symbols`) and `:519` (K42
  `letter_digrams`) raise `ValueError()` without a message. Behaviour is correct; the C5 tests
  check the K22 error cases without a message match.

Repository housekeeping:

- **AUD3-20** `results/adfgvx-20261202-180254/` (git-ignored): a `--split-words` solve of
  18:02, same seed, key and score as `adfgvx-solve-20240228`; README does not name it. Delete
  it, or mention it as the `--split-words` example.
- (Not an audit item) D36–D39 still say "Who: agent (Claude Code), to be approved by the
  student" above "Decision: accepted"; A2 forbade changing those lines.

For the report (S-a: written later by the student as a PDF):

- **AUD3-1** the report itself: model (ADFGVX_MODEL §1–§6, the misprint), attack (SPEC
  §7–§9, XB1–XB6, S05, S06), result (language, order, the square as determined on 24 cells,
  runtime), validation (tests, `check --result`, prompts 10 and 11), AI usage (AI_USAGE.md),
  references. The found square must survive a clean clone (`results/` is git-ignored).
- **AUD3-17** the S05 trade-off, measured: in the digits tests only 2 of 8 true digit
  positions hold a digit (digits among the 26 most frequent symbols are read as letters); the
  end-to-end test with digits (C1) gives the same 2/8 with all letters right.
- **AUD3-18** two margins: on the Opgave 3 data the best wrong language is 0.29 nats from the
  threshold; the wrong candidate ≈ 5 nats. Synthetic: the wrong key length stays ≥ 2.1 nats
  below the threshold (−12.61 at worst, see (3)).
- **AUD3-19** the git history shows kernel bodies changing only in student-labelled commits,
  but every commit has the same author; authorship rests on commit messages and AI_USAGE.md.
  This prompt again changes no kernel body (see (3)).
- **Prompt 10, open point 3**: −10.5 is not a strong language discriminator (it −10.79); the
  ranking K10 is.
- **Prompt 10, open point 4**: three deviations of the found plaintext from the published text
  (prompt 10 §5; not copied here); they come from the encrypted version, not from the attack,
  since a wrong cell changes every occurrence of one symbol.
- **Prompt 10, open point 5**: 12 of 36 cells undetermined (any permutation re-encrypts); show
  the square as determined on 24 cells.
- **Prompt 10, open point 6**: golden vectors 1.6 and 1.7 are checked by the kernel tests
  `test_transpose_golden` / `test_untranspose_golden`; cite those, not the CLI.

Not done on purpose: AUD3-13's request to add `dev_notes/PLAN.md` to the claude.ai cleanup row
of AI_USAGE.md (S-g: planning documents are not recorded there).
