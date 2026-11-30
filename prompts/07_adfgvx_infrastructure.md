<task>
Step 1: integrate my answers to the open questions of docs/SPEC_ADFGVX.md into its body.
Step 2: implement docs/SPEC_ADFGVX.md — all infrastructure for Opgave 3, the stubs of the new
student kernels with pseudocode and hints, and the tests. Do not implement any student kernel
and do not change the behaviour of the Opgave 2 program.
</task>

<context>
docs/SPEC_ADFGVX.md is approved together with my answers to its open questions (QX01, …).
Where an answer differs from the body (values marked "not set", "provisional", "open" or "until
QXnn is answered"), the answer wins.
<!-- Before running: add here every answer that sets a value you want checked explicitly,
     for example the threshold, the number of phase-1 restarts, the digit penalty. -->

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
docs/SPEC_ADFGVX.md (body + answers), dev_notes/ASSUMPTIONS.md (XA1–XC5),
dev_notes/TRAPCASES.md (XD1–XD15), CLAUDE.md, docs/ADFGVX_MODEL.md, docs/LANGUAGE_DATA.md,
docs/SPEC.md (shared package and conventions), assignment/*, the existing code and tests. Do
NOT run any attack on assignment/03-OPGAVE-adfgvx.txt (`check` on it is allowed). If
SPEC_ADFGVX.md or an answer is ambiguous, stop and ask; do not decide.
</sources>

<done_when>
1) SPEC_ADFGVX.md body updated for every answer, each changed place tagged "(answer QXnn)";
   status line: "approved <date> with the answers of §<n>". No other edits to the SPEC.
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
   kernels not yet written); AI_USAGE.md gains rows for every generated file of this prompt;
   dev_notes/DECISIONS.md gains the agent decisions of the SPEC (from D15 on).
10) `ruff check .` passes; type hints everywhere; all text in English.
</done_when>

<output_format>
Write the files; do not commit. In your reply: (1) the list of SPEC_ADFGVX.md edits of step 1
(section → old → new), (2) every point where you had to interpret the SPEC, (3) the list of new
student kernels with file and function name in the order I should implement them, (4) the test
command outputs.
</output_format>
