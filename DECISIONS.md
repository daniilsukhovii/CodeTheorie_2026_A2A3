# DE<task>
Step 1: integrate my answers to the open questions (SPEC.md §15) into the body of
SPEC.md. Step 2: implement SPEC.md — all infrastructure, the student-kernel stubs
with pseudocode and hints, and the full test suite. Do not implement any student
kernel.
</task>

<context>
SPEC.md is approved together with my answers in SPEC.md §15 (T1–T2, Q01–Q18).
Where an answer in §15 differs from the body of SPEC.md (values marked "not set",
"provisional", "open" or "until Qxx is answered"), the answer wins. CLAUDE.md
defines the boundary between my kernels and your infrastructure — follow it
literally; it already contains the change requested in Q18. The stubs are my
working sheets: their docstrings must let me implement each kernel without
searching the internet (contract, invariants, language-agnostic pseudocode, hints
on pitfalls such as modulo of negative numbers, the order of the rectangle rule,
pairs vs. letters, score units and temperature scale, copying a key before
mutating it, explicit seeds, the speed-ups of SPEC §12.2, complexity, and
references to docs/PLAYFAIR_MODEL.md, the course notes pages and SPEC.md).
</context>

<sources>
SPEC.md (body + §15 answers), ASSUMPTIONS.md, CLAUDE.md, docs/PLAYFAIR_MODEL.md,
docs/LANGUAGE_DATA.md, assignment/*. Language data and test texts only from the
URLs in LANGUAGE_DATA.md. If SPEC.md or an answer is ambiguous, stop and ask; do
not decide.
</sources>

<done_when>
1) SPEC.md body updated for every §15 answer, each changed place tagged
   "(answer Qxx)": SOLVED_THRESHOLD = −11.5 on the full decryption with the run's
   own table (Q01); max 80 runs in total (Q02); round-based stopping plus an
   `--exhaustive` mode (Q03) specified precisely: in that mode a language with a
   solved run gets no further runs, the other languages continue round by round,
   stop when every language is solved or 80 runs are used, deterministic for a
   seed and independent of --workers; TIE_MARGIN = 0.05 over all runs of all
   languages (Q04); mutation probabilities 90/5/5 fixed in SPEC and checked by a
   frequency test (Q07); the remaining answers as written. SPEC.md status line:
   "approved 2026-11-16 with the answers of §15". No other edits to SPEC.md;
2) the repository layout of SPEC.md §2 exists; shared code is in its own package;
   `.gitignore` gains `data/`, `results/`, `benchmarks/results/` and `.idea/`;
3) scripts/fetch_language_data.py works as SPEC §6.5 (sparse clone of CT2, six
   languages, n = 1..5, no "-sp" files, SOURCE.json, prints the commit hash,
   idempotent);
4) the CT2 loader implements SPEC §6.1–6.4 with the errors LD1–LD11; tests as
   SPEC §11.7, incl. the A–Z mass values;
5) tests/fixtures as SPEC §6.6 with SOURCES.md;
6) every student kernel K01–K20 of SPEC §1 is a stub (`# STUDENT KERNEL`,
   raise NotImplementedError) with the docstring described above; nothing else
   raises NotImplementedError; the kernel registry and the guard test follow SPEC
   §1 and §11.12 (D10: the guard holds before and after I fill a kernel — do not
   test that a body is still the NotImplementedError line);
7) the CLI implements SPEC §8–§10 (encrypt, decrypt, solve incl. --exhaustive,
   check); with kernels missing, the preflight fails with exit 5 naming the first
   missing kernel (SPEC §8.7);
8) the test list of SPEC §11 exists with the markers `kernel`, `slow`, `data`;
   `pytest -m "not kernel"` passes; `pytest -m kernel` fails only with
   NotImplementedError; every kernel test names the SPEC section it checks and
   trap-case tests cite [S D#];
9) benchmarks/bench_playfair.py as SPEC §12.4;
10) README.md (install with Python 3.14, fetch data, run, test, benchmark,
    expected runtime), AI_USAGE.md (every generated file → this prompt; SPEC.md
    entry updated: approved by the student, body edited by this prompt) and
    DECISIONS.md with D01–D12 copied from SPEC §13;
11) ruff passes; type hints everywhere; all text in English.
</done_when>

<output_format>
Write the files; do not commit. In your reply: (1) the list of SPEC.md edits of
step 1 (section → old → new), (2) every point where you had to interpret SPEC.md,
(3) the list of student kernels with file and function name in the order I
should implement them, (4) the test command outputs.
</output_format>
CISIONS.md — Design decisions and their reasons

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
