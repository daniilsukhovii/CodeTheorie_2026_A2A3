<task>
Implement docs/SPEC_ADFGVX.md — all infrastructure for Opgave 3, the stubs of the new student
kernels K21–K41 with pseudocode and hints, and the tests. Do not implement any student kernel
and do not change the behaviour of the Opgave 2 program.
</task>

<context>
docs/SPEC_ADFGVX.md is approved: prompts/06b_adfgvx_spec_answers.md integrated my answers
QX01–QX17 and the clarifications C1–C3 into its body (places tagged "(answer QXnn)" or
"(clarification Cn)"). Do not edit the SPEC; if it is ambiguous, stop and ask. Values I want
to find in `src/adfgvx/config.py` and the CLI defaults: key lengths 1–10, R = 60 restarts per
key length, λ = 1.0, k = 2 candidates, a round = 12 phase-2 runs, M = 60 runs, P = −60 nats
per digit, T = −10.5 nats per 4-gram with the average of QX04, T0 = 20.0, T_STEP = 0.2,
600 iterations per step; no `--exhaustive`.

CLAUDE.md defines the boundary between my kernels and your infrastructure and now covers
Opgave 3 — follow it literally. The stubs are my working sheets: their docstrings must let me
implement each kernel without searching the internet: contract, invariants, language-agnostic
pseudocode, and hints on the pitfalls of this cipher — grid positions versus position numbers,
the column lengths of an incomplete last row, equal keyword letters, row label before column
label, the exact formula and the expected range of the phase-1 statistic, why the block moves
are needed, the score units and temperature scale of phase 2 (sum over the whole text, unlike
Playfair), the digit rule, copying a key before mutating it, explicit seeds, complexity, and
references to docs/ADFGVX_MODEL.md, the course notes pages (pp. 15, 17, 24–26) and
docs/SPEC_ADFGVX.md.

The shared package src/common/ and the Playfair package must keep working exactly as now:
every existing test stays green and unchanged unless SPEC_ADFGVX.md lists a change to the
shared package that I approved.
</context>

<sources>
docs/SPEC_ADFGVX.md (approved), dev_notes/ASSUMPTIONS.md (XA1–XC5),
dev_notes/TRAPCASES.md (XD1–XD15), CLAUDE.md, docs/ADFGVX_MODEL.md, docs/LANGUAGE_DATA.md,
docs/SPEC.md (shared package and conventions), assignment/*, the existing code and tests. Do
NOT run any attack on assignment/03-OPGAVE-adfgvx.txt (`check` on it is allowed). If
SPEC_ADFGVX.md or an answer is ambiguous, stop and ask; do not decide.
</sources>

<done_when>
1) docs/SPEC_ADFGVX.md unchanged.
2) The package layout of SPEC_ADFGVX.md exists; nothing in src/common/ changed except what the
   SPEC lists as an approved change.
3) Morse and letter input, validation and the `check` command implement the SPEC; `python -m
   src.adfgvx check assignment/03-OPGAVE-adfgvx.txt` prints the facts of ADFGVX_MODEL.md §7
   and nothing key-dependent.
4) Every new student kernel is a stub (`# STUDENT KERNEL`, raise NotImplementedError) with the
   docstring described above; nothing else raises NotImplementedError; the kernel registry and
   the guard test include the new kernels; K01–K20 are untouched.
5) The CLI implements the SPEC (encrypt, decrypt, solve, check, and what XC3 adds); with
   kernels missing, the preflight fails with exit 5 naming the first missing kernel.
6) The orchestration splits phase 1 and phase 2 over processes as the SPEC says; for a given
   seed the outputs are identical for every `--workers` value (tests with fake kernels).
7) The test list of the SPEC exists with the markers `kernel`, `slow`, `data`; `pytest -m "not
   kernel"` passes; `pytest -m kernel` fails only with NotImplementedError for the new kernels
   (the Playfair kernel tests stay green); every kernel test names the SPEC section it checks
   and trap-case tests cite `[S XD#]`; no test or fake contains a working implementation of a
   kernel.
8) src/benchmarks/bench_adfgvx.py as the SPEC says (synthetic ciphertexts only).
9) README.md gains an Opgave 3 section (run, test, benchmark, expected runtime, status:
   kernels not yet written; both ways to get the optional packages: `pip install numpy
   wordninja` in the virtual environment, or `pip install -e ".[adfgvx]"`, which also installs
   the top-level package `src`, see README §1); AI_USAGE.md gains rows for every generated
   file of this prompt;
   dev_notes/DECISIONS.md gains the agent decisions of the SPEC (from D15 on).
10) `ruff check .` passes; type hints everywhere; all text in English.
</done_when>

<output_format>
Write the files; do not commit. In your reply: (1) every point where you had to interpret the SPEC,
(2) the list of new student kernels with file and function name in the order I should
implement them, (3) the test command outputs.
</output_format>
