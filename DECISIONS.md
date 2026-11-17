# DECISIONS.md — Design decisions and their reasons

D01–D12 are the agent's infrastructure decisions of SPEC.md §13, approved with SPEC.md on
2026-11-16. Student decisions are in ASSUMPTIONS.md and in the answers of SPEC.md §15.

| ID | Decision | Reason |
|---|---|---|
| D01 | flat package `codetheorie/` at the repository root | runs with `python -m` without install; matches [S C4] example |
| D02 | shared CLI conventions and exit codes (SPEC §3.10, §10.3) | reuse for Opgaven 1, 3, 4 |
| D03 | CT2 mass tolerance [0.99, 1.01] for n = 1–4; **[0.99, 1.15] for n = 5** (amended 2026-11-16, see below) | observed 1.000–1.003 for n ≤ 4 [D §1.1]; catches corrupt files |
| D04 | no on-disk table cache | projection of a 4-gram table is fast enough; less state |
| D05 | default workers = `os.process_cpu_count()` | [S C2] needs parallelism |
| D06 | `solve` requires ≥ `score_letters` letters | the search scores 600 letters [S B3] |
| D07 | warning when `--key` is normalised | the user sees which square was used |
| D08 | timestamped default output directory | runs never overwrite each other |
| D09 | wording of all messages except [S D5] | not fixed by any source |
| D10 | guard test that holds before and after kernels are filled | CLAUDE.md stub rule without breaking later |
| D11 | round-based, worker-independent stopping (SPEC §8.4) | reproducibility with one seed [S B4] |
| D12 | kernels injected via `PlayfairKernels` | orchestration testable without kernels |

## Amendments decided by the student during prompt 02 (2026-11-16)

- **D03 (5-gram tolerance).** All six CT2 5-gram files have Σ exp between 1.0006 (en) and
  1.1053 (fr) at commit `4c8f2bb2794e2263a0fd11bf1425f4badd7fef45`, outside [0.99, 1.01];
  n = 1–4 are within 1.0000–1.0030. Decision: keep [0.99, 1.01] for n ≤ 4 and accept
  [0.99, 1.15] for n = 5 (Opgave 2 uses only 4-grams). SPEC.md §6.1/§6.2 still state the
  single range and should be updated by the student.
- **4-gram minimum in the tests (SPEC §11.7).** The fr 4-gram minimum is −18.474; the
  documented range "−18.5 … −23.2" is rounded to one decimal, so the test uses
  [−23.25, −18.45].
- **Keyword verdicts (answer Q05).** tail ≥ 8 → `keyword`; 6–7 → `possible` (shown,
  marked uncertain); ≤ 5 → `none`.

## Student decisions after the first solve (2026-11-17)

- **S01 — Teacher answer T1 was recorded from memory.** The answer "Yes" to T1 in
  SPEC.md §15.1 (course version, "X as separator and as padding") was written down by the
  student from memory; it is not a written
  statement of the teacher.
- **S02 — The Opgave 2 data contradict the X filler of T1.** The first solve
  (`--seed 20240228`, language en, average −10.025 nats per 4-gram, re-encryption OK)
  gives a decryption in which **Q** is the filler: 53 times between two equal letters of
  a pair (e.g. `TRAVELQLER`, `CONVENIENTQTO`, `FREQEOF`) and once as padding at the end
  (`MANQNERQ`); X occurs only inside real words (`EXIST`, `EXPLAIN`, …). The cipher rules
  of T1 (right / down / rectangle with the first letter's row first) are confirmed by the
  same result. Consequence: the heuristic clean-up (K20), which removes only X, leaves all
  Q fillers in `plaintext_clean.txt`.
- **S03 — The filler letter becomes a parameter.** A `--filler LETTER` option is added
  (default `X`, the course model and ASSUMPTIONS A2); Opgave 2 is cleaned with
  `--filler Q`. With filler F, the alternative filler (used when F would create FF, the
  generalisation of A2) is Q if F = X, otherwise X. Implemented by
  `prompts/02b_filler_flag.md`; the kernel bodies of K03 and K20 are updated by the
  student. The search itself does not depend on the filler.

## Student decisions after the second solve (2026-11-17)

- **S04 — Changed the maximum number of runs from 80 to 60.**
  80 runs were found to be too optimistic for the machine this project was built on
  (measured ≈ 238 s per run with 12 workers in `results/playfair-20261117-211140`, so 80 runs
  = 7 rounds ≈ 28 min). The new estimate is that 60 runs (5 rounds ≈ 19.8 min) should fit
  within the 20 minute time limit.
