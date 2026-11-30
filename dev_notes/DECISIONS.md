# DECISIONS.md — Design decisions and their reasons

D01–D12 are the agent's infrastructure decisions of SPEC.md §13, approved with SPEC.md on
2026-11-16. Student decisions are in ASSUMPTIONS.md and in the answers of SPEC.md §15.
D13–D14 are amendments decided by the student during prompt 02.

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
