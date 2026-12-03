# DECISIONS.md — Design decisions and their reasons

D01–D12 are the agent's infrastructure decisions of SPEC.md §13, approved with SPEC.md on
2026-11-16. Student decisions are in ASSUMPTIONS.md and in the answers of SPEC.md §15.
D13–D14 are amendments decided by the student during prompt 02.
D15–D35 are the agent's infrastructure decisions for Opgave 3 (SPEC_ADFGVX.md §14),
approved with SPEC_ADFGVX.md on 2026-12-01; D20, D23, D28 and D30 were amended by the
student's answers (SPEC_ADFGVX.md §16), D34 and D35 lie within answer QX17 and
clarification C2. Copied by prompts/07_adfgvx_infrastructure.md.

***
## D01 — flat package `codetheorie/` at the repository root

Phase: SPEC.md §13 (agent design decisions), approved with SPEC.md

Date: 2026-11-16; modified 2026-11-29

Who: agent (Claude Code), approved by the student; modification: Daniil Sukhovii

Analysis: runs with `python -m` without install; matches [S C4] example

Change: flat package at the repository root: `codetheorie/` until 2026-11-29, then `src/`

Modified 2026-11-29 (student, WDD-A1 repository template): the package folder `codetheorie/`
is renamed to `src/`, and `benchmarks/` and `scripts/` are moved into it (`src/benchmarks/`,
`src/scripts/`). The layout stays flat: `python -m src.playfair …` works from the repository
root without install; the import name is now `src`. [S C4] names `codetheorie/common/` only
as an example; `common/` next to `playfair/` is unchanged.

Decision: modified
***
## D02 — shared CLI conventions and exit codes (SPEC §3.10, §10.3)

Phase: SPEC.md §13 (agent design decisions), approved with SPEC.md

Date: 2026-11-16

Who: agent (Claude Code), approved by the student

Analysis: reuse for Opgaven 1, 3, 4

Change: shared CLI conventions and exit codes (SPEC §3.10, §10.3)

Decision: accepted
***
## D03 — CT2 mass tolerance

Phase: SPEC.md §13 (agent design decisions), approved with SPEC.md; amendment decided by the
student during prompt 02

Date: 2026-11-16

Who: agent (Claude Code), approved by the student; amendment: student

How found: All six CT2 5-gram files have Σ exp between 1.0006 (en) and
1.1053 (fr) at commit `4c8f2bb2794e2263a0fd11bf1425f4badd7fef45`, outside [0.99, 1.01];
n = 1–4 are within 1.0000–1.0030.

Analysis: observed 1.000–1.003 for n ≤ 4 [D §1.1]; catches corrupt files

Change: CT2 mass tolerance [0.99, 1.01] for n = 1–4; **[0.99, 1.15] for n = 5**

D03 (5-gram tolerance). Decision: keep [0.99, 1.01] for n ≤ 4 and accept
[0.99, 1.15] for n = 5 (Opgave 2 uses only 4-grams). SPEC.md §6.1/§6.2 still state the
single range and should be updated by the student.

Note (2026-11-30, prompt 05): SPEC §6.1, the LD11 message of §6.2 and the D03 row of §13
have been updated to the per-n range; the student confirmed D03 on 2026-11-30 (places
marked "(change 05)" in SPEC).

Decision: modified
***
## D04 — no on-disk table cache

Phase: SPEC.md §13 (agent design decisions), approved with SPEC.md

Date: 2026-11-16

Who: agent (Claude Code), approved by the student

Analysis: projection of a 4-gram table is fast enough; less state

Change: no on-disk table cache

Decision: accepted
***
## D05 — default workers = `os.process_cpu_count()`

Phase: SPEC.md §13 (agent design decisions), approved with SPEC.md

Date: 2026-11-16

Who: agent (Claude Code), approved by the student

Analysis: [S C2] needs parallelism

Change: default workers = `os.process_cpu_count()`

Decision: accepted
***
## D06 — `solve` requires ≥ `score_letters` letters

Phase: SPEC.md §13 (agent design decisions), approved with SPEC.md

Date: 2026-11-16

Who: agent (Claude Code), approved by the student

Analysis: the search scores 600 letters [S B3]

Change: `solve` requires ≥ `score_letters` letters

Decision: accepted
***
## D07 — warning when `--key` is normalised

Phase: SPEC.md §13 (agent design decisions), approved with SPEC.md

Date: 2026-11-16

Who: agent (Claude Code), approved by the student

Analysis: the user sees which square was used

Change: warning when `--key` is normalised

Decision: accepted
***
## D08 — timestamped default output directory

Phase: SPEC.md §13 (agent design decisions), approved with SPEC.md

Date: 2026-11-16

Who: agent (Claude Code), approved by the student

Analysis: runs never overwrite each other

Change: timestamped default output directory

Decision: accepted
***
## D09 — wording of all messages except [S D5]

Phase: SPEC.md §13 (agent design decisions), approved with SPEC.md

Date: 2026-11-16

Who: agent (Claude Code), approved by the student

Analysis: not fixed by any source

Change: wording of all messages except [S D5]

Decision: accepted
***
## D10 — guard test that holds before and after kernels are filled

Phase: SPEC.md §13 (agent design decisions), approved with SPEC.md

Date: 2026-11-16

Who: agent (Claude Code), approved by the student

Analysis: CLAUDE.md stub rule without breaking later

Change: guard test that holds before and after kernels are filled

Decision: accepted
***
## D11 — round-based, worker-independent stopping (SPEC §8.4)

Phase: SPEC.md §13 (agent design decisions), approved with SPEC.md

Date: 2026-11-16

Who: agent (Claude Code), approved by the student

Analysis: reproducibility with one seed [S B4]

Change: round-based, worker-independent stopping (SPEC §8.4)

Decision: accepted
***
## D12 — kernels injected via `PlayfairKernels`

Phase: SPEC.md §13 (agent design decisions), approved with SPEC.md

Date: 2026-11-16

Who: agent (Claude Code), approved by the student

Analysis: orchestration testable without kernels

Change: kernels injected via `PlayfairKernels`

Decision: accepted
***
## D13 — 4-gram minimum in the tests (SPEC §11.7)

Phase: Amendments decided by the student during prompt 02

Date: 2026-11-16

Who: student

Change: The fr 4-gram minimum is −18.474; the
documented range "−18.5 … −23.2" is rounded to one decimal, so the test uses
[−23.25, −18.45].

Decision: accepted
***
## D14 — Keyword verdicts (answer Q05)

Phase: Amendments decided by the student during prompt 02

Date: 2026-11-16

Who: student

Change: tail ≥ 8 → `keyword`; 6–7 → `possible` (shown,
marked uncertain); ≤ 5 → `none`.

Decision: accepted
***
## S01 — Teacher answer T1 was recorded from memory

Phase: Student decisions after the first solve

Date: 2026-11-17

Who: student

Context: The answer "Yes" to T1 in
SPEC.md §15.1 (course version, "X as separator and as padding") was written down by the
student from memory; it is not a written
statement of the teacher.

Change: —

Decision: accepted
***
## S02 — The Opgave 2 data contradict the X filler of T1

Phase: Student decisions after the first solve

Date: 2026-11-17

Who: student

How found: The first solve
(`--seed 20240228`, language en, average −10.025 nats per 4-gram, re-encryption OK)
gives a decryption in which **Q** is the filler: 53 times between two equal letters of
a pair (e.g. `TRAVELQLER`, `CONVENIENTQTO`, `FREQEOF`) and once as padding at the end
(`MANQNERQ`); X occurs only inside real words (`EXIST`, `EXPLAIN`, …).

Analysis: The cipher rules
of T1 (right / down / rectangle with the first letter's row first) are confirmed by the
same result. Consequence: the heuristic clean-up (K20), which removes only X, leaves all
Q fillers in `plaintext_clean.txt`.

Change: —

Decision: accepted
***
## S03 — The filler letter becomes a parameter

Phase: Student decisions after the first solve

Date: 2026-11-17

Who: student

Change: A `--filler LETTER` option is added
(default `X`, the course model and ASSUMPTIONS A2); Opgave 2 is cleaned with
`--filler Q`. With filler F, the alternative filler (used when F would create FF, the
generalisation of A2) is Q if F = X, otherwise X. Implemented by
`prompts/02b_filler_flag.md`; the kernel bodies of K03 and K20 are updated by the
student. The search itself does not depend on the filler.

Decision: accepted
***
## S04 — Changed the maximum number of runs from 80 to 60

Phase: Student decisions after the second solve

Date: 2026-11-17

Who: student

Analysis: 80 runs were found to be too optimistic for the machine this project was built on
(measured ≈ 238 s per run with 12 workers in `results/playfair-20261117-211140`, so 80 runs
= 7 rounds ≈ 28 min). The new estimate is that 60 runs (5 rounds ≈ 19.8 min) should fit
within the 20 minute time limit.

Change: Changed the maximum number of runs from 80 to 60.

Note (2026-11-30, prompt 05): the measurement above (≈ 238 s per run with 12 workers) was
made on 2026-11-17 (commit `5564775`), before commit `8934a12` (2026-11-29, rolling 4-gram
index in K08). Its folder `results/playfair-20261117-211140/` no longer exists. New
measurements on the development machine (12 logical CPUs, 12 workers; `results/` is not
committed): the six result folders of 2026-11-29, made after `8934a12`, give a mean run
time of 104.6–111.9 s (`timing.mean_run_seconds`; `results/playfair-solve-Q`,
`playfair-solve-X`, `playfair-solve-Q-20240228`, `playfair-solve-X-20240228`,
`playfair-exhaustive`, `playfair-exhaustive-20240228`), and the two 60-run folders
(`playfair-exhaustive`, `playfair-exhaustive-20240228`) took 639.8 s and 625.6 s wall
(≈ 10.7 and 10.4 min). The benchmark of 2026-11-30 (`python -m src.benchmarks.bench_playfair
--workers 12`) measured one run at 44.6 s in one process and projects 552 s for 60 runs.
The decision (60 runs, 20-minute target) is unchanged.

Decision: accepted
***
## D15 — placement of the ADFGVX code (`src/adfgvx/`, transposition in `src/common/`)

Phase: SPEC_ADFGVX.md §14 (agent design decisions), approved with SPEC_ADFGVX.md

Date: 2026-12-01

Who: agent (Claude Code), approved by the student

Analysis: [S XC3 (b), XC4 (b)]; the statistic reads digrams, so it is ADFGVX-specific

Change: `src/adfgvx/` package; K21–K24 in `src/common/transposition.py`, K30–K35 in `src/common/order_search.py`; the phase-1 statistic K27–K29 in `src/adfgvx/phase1.py`, passed to the generic climb as a callable

Decision: accepted
***
## D16 — kernel registry `ADFGVX_KERNELS` / `ALL_KERNELS` and the extended guard test

Phase: SPEC_ADFGVX.md §14 (agent design decisions), approved with SPEC_ADFGVX.md

Date: 2026-12-01

Who: agent (Claude Code), approved by the student

Analysis: Playfair code and tests see the same registry; CLAUDE.md stub and pseudocode rules

Change: registry: `KERNELS` unchanged, new `ADFGVX_KERNELS`, `ALL_KERNELS`, `BY_NAME` over all, unique names; guard test extended (ALL_KERNELS, `SPEC_ADFGVX.md` reference, Invariants section, pseudocode must not parse as Python)

Decision: accepted
***
## D17 — an order is the tuple of position numbers by grid column

Phase: SPEC_ADFGVX.md §14 (agent design decisions), approved with SPEC_ADFGVX.md

Date: 2026-12-01

Who: agent (Claude Code), approved by the student

Analysis: one representation for input, kernels, output

Change: an order is the tuple of position numbers by grid column (1-based), as printed in [M §3]

Decision: accepted
***
## D18 — phase-1 tasks, seeds and selection

Phase: SPEC_ADFGVX.md §14 (agent design decisions), approved with SPEC_ADFGVX.md

Date: 2026-12-01

Who: agent (Claude Code), approved by the student

Analysis: worker-independent, reuses the shared runner and its Ctrl-C handling

Change: phase 1: tasks `(L, restart)` via `run_rounds` with no success; seed parts `("adfgvx", "phase1", L, restart)`; best per L by score (ties: lower restart); key lengths ranked by score (ties: smaller L)

Decision: accepted
***
## D19 — phase-2 rounds, index formula and seeds

Phase: SPEC_ADFGVX.md §14 (agent design decisions), approved with SPEC_ADFGVX.md

Date: 2026-12-01

Who: agent (Claude Code), approved by the student

Analysis: deterministic, as [P §8.2]; results independent of `--workers`

Change: phase 2: round order candidate rank, then languages; `index = round·(k·Λ) + rank·Λ + j`; seed parts `("adfgvx", "phase2", L, language, restart)`; with the defaults a round is 12 runs and `M = 60` is 5 full rounds (answer QX02, QX14); one batch per round on 12 workers is an expectation, not a rule (clarification C3)

Decision: accepted
***
## D20 — what is infrastructure and what is a kernel (Opgave 3)

Phase: SPEC_ADFGVX.md §14 (agent design decisions), approved with SPEC_ADFGVX.md

Date: 2026-12-01

Who: agent (Claude Code), approved by the student

Analysis: as answer Q14 of [P §15]; confirmed (answer QX12), with the new rule on `reading_order` (answer QX12)

Change: infrastructure, not kernels: Morse, all input validation and repair (including the square repair of [S XA6]), `random_positions`, `random_square`, the A-B-C keyword, `transpose_square`, `equivalent_positions`, `reading_order` (messages only), pipelines, run evaluation and selection, `unused_digrams`, `digit_cells`, `format_square_marked`. K23/K24 do not use `reading_order` (it is not mentioned in §5.6 or in their docstrings; the student computes σ in the kernels)

Note (2026-12-01, decision E1 of prompts/07_adfgvx_infrastructure.md): `unused_digrams` and `digit_cells` are computed by infrastructure, for presentation and `key.json` only; they decide nothing in the attack.

Decision: accepted
***
## D21 — errors before warnings; positions and token numbers in messages

Phase: SPEC_ADFGVX.md §14 (agent design decisions), approved with SPEC_ADFGVX.md

Date: 2026-12-01

Who: agent (Claude Code), approved by the student

Analysis: the user can find the defect; [S XD9] prints only the error

Change: errors before warnings; 1-based character positions; Morse tokens numbered in the raw split including empty tokens

Decision: accepted
***
## D22 — wording of the messages (Opgave 3)

Phase: SPEC_ADFGVX.md §14 (agent design decisions), approved with SPEC_ADFGVX.md

Date: 2026-12-01

Who: agent (Claude Code), approved by the student

Analysis: not fixed by any source

Change: wording of all messages except the phrases fixed by XD6, XD7, XD9, XD10, XD12

Decision: accepted
***
## D23 — key flags `--square`, `--keyword` | `--order`

Phase: SPEC_ADFGVX.md §14 (agent design decisions), approved with SPEC_ADFGVX.md

Date: 2026-12-01

Who: agent (Claude Code), approved by the student; amendment: the student's answers of SPEC_ADFGVX.md §16

Analysis: [S XA5 (b/c)] does not fix the syntax; the student chose the warning (answer QX11)

Change: flags `--square`, `--keyword` | `--order`; `--order` syntax (commas/whitespace) unchanged (answer QX11); keyword: outer whitespace stripped silently, inner whitespace removed with a warning (answer QX11); square: whitespace removed silently

Decision: modified
***
## D24 — `morse` command: direction by format detection

Phase: SPEC_ADFGVX.md §14 (agent design decisions), approved with SPEC_ADFGVX.md

Date: 2026-12-01

Who: agent (Claude Code), approved by the student

Analysis: reproduces the Opgave 3 file format exactly

Change: `morse`: direction by format detection; letters → Morse with `/` separators and a final `/`; odd length allowed

Decision: accepted
***
## D25 — extra output `phase1.csv` and a `phase1` block in `key.json`

Phase: SPEC_ADFGVX.md §14 (agent design decisions), approved with SPEC_ADFGVX.md

Date: 2026-12-01

Who: agent (Claude Code), approved by the student

Analysis: phase-1 results are needed for the report and the benchmark

Change: extra output `phase1.csv` and a `phase1` block in `key.json`

Decision: accepted
***
## D26 — `solve` needs at least 8 letters

Phase: SPEC_ADFGVX.md §14 (agent design decisions), approved with SPEC_ADFGVX.md

Date: 2026-12-01

Who: agent (Claude Code), approved by the student

Analysis: K40 = `K39 / (len − 3)` is undefined below 4 symbols (agrees with answer QX04)

Change: `solve` needs at least 8 letters (4 symbols, one 4-gram position)

Decision: accepted
***
## D27 — `--key-lengths` flag and numeric flag checks

Phase: SPEC_ADFGVX.md §14 (agent design decisions), approved with SPEC_ADFGVX.md

Date: 2026-12-01

Who: agent (Claude Code), approved by the student

Analysis: faster tests; a positive penalty would reward digits

Change: `--key-lengths` flag (default 1–10); `--digit-penalty ≤ 0` (the XA8 window ≈ −80 < P < −40 is guidance, not checked; answer QX03); numeric flag checks of §11.1

Note (2026-12-02, prompt 12): the check `P ≤ 0` stays; the default of `--digit-penalty` is −60 (decision S06, which amends D27 and D39; between S05 and S06 it was briefly 0). The XA8 window no longer applies since decision S05.

Decision: accepted
***
## D28 — IoC conventions, K38 tie rules, K40 and `full_avg = −inf`

Phase: SPEC_ADFGVX.md §14 (agent design decisions), approved with SPEC_ADFGVX.md

Date: 2026-12-01

Who: agent (Claude Code), approved by the student; amendment: the student's answers of SPEC_ADFGVX.md §16

Analysis: deterministic kernels and orchestration

Change: IoC = 0.0 for fewer than 2 digrams / pairs; K38 tie rules (digram index, alphabetical) and digits 0–9 after the letters (answer QX13); K40 = `K39 / (len − 3)` raises `ValueError` only for `len < 4` (answer QX04), which D26 excludes in `solve`; should it happen anyway, `full_avg = −inf` (never solved); `full_ngrams = len − 3`

Decision: modified
***
## D29 — default output directory `results/adfgvx-<timestamp>`; `encrypt` prints letters

Phase: SPEC_ADFGVX.md §14 (agent design decisions), approved with SPEC_ADFGVX.md

Date: 2026-12-01

Who: agent (Claude Code), approved by the student

Analysis: as D08; Morse via the `morse` command

Change: default output directory `results/adfgvx-<timestamp>`; `encrypt` prints letters only

Decision: accepted
***
## D30 — numpy only for `solve` (and the benchmark); no module-level import

Phase: SPEC_ADFGVX.md §14 (agent design decisions), approved with SPEC_ADFGVX.md

Date: 2026-12-01

Who: agent (Claude Code), approved by the student; amendment: the student's answers of SPEC_ADFGVX.md §16

Analysis: Opgave 2, the other commands and `pytest -m "not kernel"` must run with the standard library only [S C1]; answer QX06

Change: numpy is required only by `solve` (and the benchmark); `encrypt`, `decrypt`, `check`, `morse` work without it. No module imports numpy or wordninja at module level; K27–K29 MAY import numpy inside their body (docstring hint). The `solve` command of `cli.py` checks numpy (and wordninja with `--split-words`) before any work → exit 2 with `pip install .[adfgvx]` in the message; `solve()` itself does not, so orchestration tests with fakes need no numpy. Tests use `pytest.importorskip("numpy")`

Decision: modified
***
## D31 — kernels injected via `AdfgvxKernels`

Phase: SPEC_ADFGVX.md §14 (agent design decisions), approved with SPEC_ADFGVX.md

Date: 2026-12-01

Who: agent (Claude Code), approved by the student

Analysis: as D12: orchestration testable with fakes

Change: kernels injected via `AdfgvxKernels`

Decision: accepted
***
## D32 — candidate intermediate text computed once in the main process

Phase: SPEC_ADFGVX.md §14 (agent design decisions), approved with SPEC_ADFGVX.md

Date: 2026-12-01

Who: agent (Claude Code), approved by the student

Analysis: no repeated work per run

Change: the main process computes each candidate's intermediate text once (K24) and passes it in the phase-2 payload

Decision: accepted
***
## D33 — the re-encryption check is kept although it holds for every key

Phase: SPEC_ADFGVX.md §14 (agent design decisions), approved with SPEC_ADFGVX.md

Date: 2026-12-01

Who: agent (Claude Code), approved by the student

Analysis: [S XC5] asks for it; it still catches inconsistent kernels

Change: the re-encryption check is kept although it holds for every key (§5.7)

Decision: accepted
***
## D34 — marks of undetermined square cells on screen and in `key.json`

Phase: SPEC_ADFGVX.md §14 (agent design decisions), approved with SPEC_ADFGVX.md

Date: 2026-12-01

Who: agent (Claude Code), approved by the student

Analysis: answer QX17 leaves the marking symbol and the JSON form to the agent; ASCII marks work on every terminal; digram strings match the labels of the table

Change: screen: each square cell = symbol + marks (`*` digit cell, `?` unused digram, `*?` both), field width 3, one legend line below the table; `key.json`: `square.unused_digrams` and `square.digit_cells` inside the `square` object, lists of digram strings (row label first) in digram-index order; `square.key` and `square.table` unchanged (no marks); `runs.csv` unchanged

Note (2026-12-01, decision E3 of prompts/07_adfgvx_infrastructure.md): the marks stay as specified (`*`, `?`, `*?`, legend line).

Decision: accepted
***
## D35 — Morse details: token numbering, counting, wording

Phase: SPEC_ADFGVX.md §14 (agent design decisions), approved with SPEC_ADFGVX.md

Date: 2026-12-01

Who: agent (Claude Code), approved by the student

Analysis: C2 fixes the behaviour, not the numbering, counting or wording

Change: Morse details: slash-mode tokens numbered in the raw split after whitespace removal (as D21); trailing whitespace after the final `/` is not counted in the whitespace warning; only the empty token after the last `/` is the terminator, so `//` at the end gives one empty-token warning and `/` alone gives one (leading `/`); space-mode tokens numbered in the `str.split()` order; warning texts of §10.2

Note (2026-12-01, decision E2 of prompts/07_adfgvx_infrastructure.md): leading and trailing whitespace of a Morse input is ignored silently in both modes, whether or not the input ends with `/`; only whitespace between the first and the last non-whitespace character gives the whitespace warning (SPEC_ADFGVX.md §10.2 slash step 1). The rule "trailing whitespace after the final `/` is not counted" above is the special case of this note.

Decision: accepted
***

## S05 — Digits only for symbols beyond the 26 most frequent (XA8 changed from (a) to (b))
 
Phase: Opgave 3, kernel implementation (K1–K3), after the first synthetic end-to-end tests
 
Date: 2026-12-02
 
Who: Daniil Sukhovii
 
How found: With all kernels K21–K41 written, `pytest tests/adfgvx` gave 4 end-to-end failures
in which the plaintext was correct except for one letter shown as a digit:
`test_end_to_end[4]`, `[10]` and `test_even_key_length` (fr: `BECKFR` → `BEC1FR`, `BEC8FR`) and
`test_end_to_end[6]` (it: `UNWILLING` → `UN8ILLING`).
 
Context: XA8 (a): a digit breaks the chain of 4-grams and costs P = −60 nats; the class of a
symbol (letter or digit) was left to the phase-2 search. K occurs once in the fr test text
and W once in the it test text.
 
Analysis: The four 4-grams around the single K sum to −63.4 nats (BECK −12.5, ECKF −15.6,
CKFR −16.9, KFRL −18.5; CT2 fr), around the single W to −62.6 (MUNW −18.3, UNWI −16.9,
NWIL −14.7, WILL −12.7; CT2 it). A digit there costs only −60, so the digit gives the higher
score: the search found the true maximum of the score, not a wrong optimum. This is the
consequence already written in the XA8 Analysis ("a really rare symbol can still become a
digit"). A stronger P does not solve it: at P = −60 the digits test already recognised only
2 of 8 true digit positions, and a stronger P makes true digits even less likely, while the
gap between a rare letter (≈ −63) and a digit read as a letter (≈ −74 … −78) is narrow and
depends on the text. Relaxing the tests (allowing a few digits for letters) would leave the
same error in the real result. A structural rule removes the cause: a symbol that is among
the 26 most frequent of the text is always a letter.
 
Change: XA8 becomes option (b). Let n be the number of different digrams in the
intermediate text, ranked by count (descending), ties by digram index (as K38, D28). The
first min(n, 26) of them ("letter digrams") always hold letters; only the other occurring
digrams (n − 26 of them, if n > 26) hold digits. So a text with at most 26 different symbols
gets no digits at all, and a text with more gets exactly n − 26 digit symbols, the rarest
ones. Kernels: a new student kernel K42 computes the letter digrams; K37 never moves a digit
onto a letter digram; K41 passes the letter digrams to K37; K38 already satisfies the rule.
The penalty P no longer influences the search (the number of digits is fixed by the text);
its default becomes 0 so that the average score of a text with digits is not lowered against
the threshold; `--digit-penalty` stays. Implemented by `prompts/09_adfgvx_digit_rule.md`
(SPEC, stubs, infrastructure, tests); the bodies of K37, K41 and K42 are written by the
student.
 
Decision: accepted

***
## D36 — K42 `letter_digrams` registered last, implemented before K37 and K41

Phase: SPEC_ADFGVX.md §14 (agent design decisions), within decision S05 (prompts/09_adfgvx_digit_rule.md)

Date: 2026-12-02

Who: agent (Claude Code), to be approved by the student

Analysis: S05 adds a student kernel; the registry IDs of K21–K41 are cited in the report, the tests and the SPEC, so they should not shift. K37 and K41 use the result of K42, and the preflight must reach K42 before them

Change: K42 `letter_digrams(intermediate) -> frozenset[int]` in `src/adfgvx/phase2.py`, appended to `ADFGVX_KERNELS` as K42; recommended implementation order K42 → K37 → K41 (SPEC_ADFGVX.md §1); the preflight calls K42 on the XD5 intermediate right after K36, then K37 with `(SQ, rng, frozenset({0, 1}))` (cells where SQ holds K and Z) (SPEC_ADFGVX.md §9.10); guard test extended to K21–K42; new infrastructure test: with every other kernel a no-op, a stub K42 is named by the preflight

Decision: accepted
***
## D37 — K37 forbidden swaps, uniform draw, and the K41 precondition

Phase: SPEC_ADFGVX.md §14 (agent design decisions), within decision S05 (prompts/09_adfgvx_digit_rule.md)

Date: 2026-12-02

Who: agent (Claude Code), to be approved by the student

Analysis: S05 says K37 "never moves a digit onto a letter digram" and draws "uniform over the allowed swaps"; the exact condition, the treatment of score-neutral swaps and of an initial key that breaks the rule are left open

Change: the pair `{i, j}` is forbidden iff the swap puts a digit on a letter digram: `(key[i] is a digit and j ∈ letter_digrams) or (key[j] is a digit and i ∈ letter_digrams)`; uniform over the allowed unordered pairs (rejection over uniform ordered pairs is uniform because the condition is symmetric, and it terminates because two letter cells always form an allowed pair); swaps that do not change the score (two digits, two unused digrams) stay allowed. K41: precondition "every letter digram holds a letter in the initial key" (K38's key does), not checked; K41 binds the letter digrams to K37 with a closure or `functools.partial`, so K18 is unchanged

Decision: accepted
***
## D38 — `AdfgvxKernels` not extended with K42

Phase: SPEC_ADFGVX.md §14 (agent design decisions), within decision S05 (prompts/09_adfgvx_digit_rule.md)

Date: 2026-12-02

Who: agent (Claude Code), to be approved by the student

Analysis: the prompt listed `AdfgvxKernels` among the places to update; D31 makes the bundle the set of kernels that `solve.py`, `check.py` and `cli.py` call. K42 is called only inside K41, like K36 and K37, which are not in the bundle either; the preflight resolves kernels through the registry, not the bundle

Change: `AdfgvxKernels` and the fakes are unchanged; K42 is reached through the registry (preflight) and through K41. If orchestration ever needs K42 directly (for example to report the letter digrams in `key.json`), a field is added then

Decision: accepted
***
## D39 — digit penalty default 0; flags, files and formula tests unchanged (superseded by S06)

Phase: SPEC_ADFGVX.md §14 (agent design decisions), within decision S05 (prompts/09_adfgvx_digit_rule.md)

Date: 2026-12-02

Who: agent (Claude Code), to be approved by the student

Analysis: S05: P no longer influences the search, its default becomes 0, `--digit-penalty` stays

Change: `DIGIT_PENALTY = 0.0` (config, CLI help, README, SPEC_ADFGVX.md §4.1, §8.1, §11); the check `P ≤ 0` (D27) and the `digit_penalty` field of `key.json`, the `digits` column of `runs.csv` are unchanged; the K39/K40 value tests and the preflight keep an explicit `P = −60`, because they test the formula of K39, not the default

Note (2026-12-02): the default was changed back to −60.0 by decision S06.

Decision: accepted
***

## S06 — Digit penalty −60 again: P separates the runs of different candidates (amends S05)

Phase: Opgave 3, kernel implementation, after decision S05

Date: 2026-12-02

Who: Daniil Sukhovii

How found: after S05, `pytest tests/adfgvx` gave 3 failures, `test_end_to_end[6]`, `[9]` and
`test_even_key_length`: exit 0 ("solved"), but `plaintext.txt` was garbage with digits. In
`runs.csv` of `[6]` the right candidate (L = 6, it) had −9.38 with 0 digits, the wrong one
(L = 9) −9.19 … −9.54 in all six languages with 218 digits (12.6 %), all "solved".

Analysis: S05 is right that P does not steer the search (constant within a run), but wrong
that P = 0 is harmless: `full_avg` also ranks runs of different candidates and decides
"solved". A wrong order gives all 36 digrams, so 10 digit symbols and ≈ 12–15 % digits. K40
divides by all len − 3 positions, but with P = 0 the ≈ 40 % of the windows that hold a digit
add 0 nats, so the average rises from ≈ −15.7 per scored 4-gram to ≈ −9.2 per position,
better than the right text. Changing the denominator of K40 (QX04) was rejected: it changes
a kernel and still rewards a text that is mostly digits.

Change: `DIGIT_PENALTY = −60.0` (as before S05, answer QX03); S05 (letter digrams) stays.
Measured: wrong candidates fall to ≈ −16.5 … −17.4 (not solved), the right runs keep the same
key and the same score when they have no digits; `pytest tests/adfgvx`: 289 passed. SPEC,
README and the default test updated; D27 and D39 amended.

Decision: accepted
***

## S07 — Deadline of Opgaven 2 and 3 moved to 8 December 2026

Phase: Opgave 3, after the audit of prompt 11

Date: 2026-12-02

Who: Daniil Sukhovii

How found: AUD3-2 of prompts/11_adfgvx_audit_answer.md: `assignment/instructions.txt` says "DEADLINE = dinsdag 1 december", while CLAUDE.md and dev_notes/PLAN.md say Tuesday 8 December 2026, and no decision recorded the change.

Context: `assignment/instructions.txt` is an older version of the assignment text with the old date.

Change: the deadline of Opgaven 2 and 3 is Tuesday 8 December 2026. `assignment/instructions.txt` (the teacher's text) stays unchanged with its old date (1 December); CLAUDE.md and dev_notes/PLAN.md use the moved date.

Decision: accepted
***

## S08 — Answers to the Opgave 3 audit (prompt 11)

Phase: Opgave 3, after the audit of prompt 11 (applied by prompts/12_adfgvx_audit_fixes.md)

Date: 2026-12-02

Who: Daniil Sukhovii

How found: the findings AUD3-1 … AUD3-20 of prompts/11_adfgvx_audit_answer.md.

Change:
- AUD3-1 (S-a): the 2-page report of Opgave 3 is written later by the student, as a PDF outside prompt 12.
- AUD3-4 (S-c): numpy stays in K41. numpy is allowed in the `solve` kernels K27–K29 and K41 (imported inside the function body, D30); today only K41 uses it. The documents and tests follow the code.
- AUD3-9 (S-d): the three validators of tests/adfgvx/test_phase2.py (digram counts, the K37 forbidden-pair condition, the K38 letter order) are allowed (note to ASSUMPTIONS XC5); the tests are not changed.
- AUD3-11 (S-e): leading and trailing whitespace of a LETTERS ciphertext is removed silently, as decision E2 does for Morse; whitespace between the first and the last non-whitespace character still gives the warning.
- AUD3-6 (S-f): the agent rewrites the Decision line of ASSUMPTIONS XA8 to "(b) with the default P = −60 (decisions S05 and S06)", keeping the original text.
- AUD3-13 (S-g): AI_USAGE.md records the code-related agent work and the agent's answer files, not the planning documents (CLAUDE.md, PLAN.md, docs/*) or the prompt texts (rule S-h of prompts/05_audit_fixes.md); dev_notes/PLAN.md is therefore not added to the claude.ai cleanup row.

Decision: accepted
***

## D-999 — <Short name>

<This is a template and should remain at the bottom of the file, but not be presented in tables.>

Phase: <Phase number, phase description, something that allows for the identification of a product manufacturing phase.>

Date: <Last modified date.>

Who: <The name of the person or persons filling this out.>

How found: <Optional.
How the problem was discovered, or how an opportunity for improvement was identified.>

Context: <Optional.
The context of the problem or observation.>

Analysis: <Optional.
An explanation from which a decision or changes might follow.
This may include the logic and mathematics underlying the problem or the changes.>

Change: <A description of the actions taken and changes made to fix or improve the project.>

Decision: <Brief confirmation: accepted, modified, rejected.>
***
