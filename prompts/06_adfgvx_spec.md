<task>
Write docs/SPEC_ADFGVX.md for the CodeTheorie Opgave 3 solver (ADFGVX, ciphertext-only
attack: transposition first, then the substitution per language with 4-gram scores), Python
3.14, precise enough that a coding agent can build all infrastructure and I can implement the
cryptanalysis kernels myself from it. Do not write code yet.
</task>

<context>
CodeTheorie (University of Antwerp) programming assignment 2026. I work alone and do two
Opgaven: Opgave 2 (Playfair) is finished in this repository; Opgave 3 (ADFGVX, deadline
Tuesday 8 December 2026) is built in the same repository and in the same style. Graded on a
runnable, commented program with a README, a report of at most 2 pages per Opgave that states
where AI generated code, and an oral discussion.

I will personally implement these kernels: the Polybius substitution and its inverse, the
column order of a keyword, the columnar transposition and its inverse, the statistic that
scores a candidate transposition, the mutations of a column order and of a substitution key,
the search for the transposition, the digit rule of the phase-2 score if my decisions need
one, and the search for the substitution, which must reuse the shared kernels for scoring
(K08–K11) and simulated annealing (K16–K18). Everything else (Morse decoding, validation, CLI,
orchestration of key lengths / restarts / languages / seeds / processes, progress and timing,
result files, tests, benchmark, README) will be generated.

The shared package `src/common/` (docs/SPEC.md §3) must be reused as it is. If Opgave 3 needs
a change there, list it separately with the reason and show that the Opgave 2 program and its
tests are not affected. My decisions are fixed in dev_notes/ASSUMPTIONS.md (entries XA1–XC5;
where an entry says "as [S A5]" or similar, the Opgave 2 entry applies) and the trap cases in
dev_notes/TRAPCASES.md (XD1–XD15, with my expected values); follow them exactly. The cipher is
fixed by docs/ADFGVX_MODEL.md and the language data by docs/LANGUAGE_DATA.md. I will not ask
the teacher anything further.
</context>

<sources>
Only these files in this repository: CLAUDE.md, assignment/instructions.txt,
assignment/03-OPGAVE-adfgvx.txt, docs/ADFGVX_MODEL.md, docs/LANGUAGE_DATA.md,
docs/SPEC.md (for the shared package, the conventions, the exit codes and the style),
dev_notes/ASSUMPTIONS.md, dev_notes/TRAPCASES.md, dev_notes/DECISIONS.md, and the existing code
under src/common/ and src/kernels.py (read the interfaces; do not change anything). Do NOT run
any attack on assignment/03-OPGAVE-adfgvx.txt and do not compute key-dependent statistics on
it (CLAUDE.md). If something is not stated in the sources, say so; do not invent rules. Where
ASSUMPTIONS.md is silent or contradicts another source, list it as an open question for me
instead of deciding.
</sources>

<done_when>
1) The package layout is given (as decided in XC3–XC4), every module with its purpose,
   function signatures with types and data structures; every student kernel is marked as such
   and numbered from K21 on; the extension of the kernel registry (src/kernels.py) and of the
   guard test is described; reused shared functions are named with their SPEC.md sections.
2) Every rule and formula is written out with its convention: Morse codes and the parsing and
   validation of Morse and letter input (XA3, XA4); the square string ↔ (row, column) ↔
   digram, row label first; keyword → position numbers with equal letters left to right;
   column lengths of an incomplete last row by grid position; transposition and its inverse;
   the equivalent key of even L; the phase-1 statistic as an exact formula with its expected
   range (XB2); the phase-1 search: moves, restarts, key lengths and what is passed to phase 2
   (XB3, XB4); the phase-2 score with its units and the digit rule (XA8); the initial key, the
   mutation, the acceptance probability and the temperature schedule (XB5); the "solved"
   criterion and stopping (XB6); equivalent keys and rotated plaintexts (XB7); presentation
   (XB8).
3) The use of the existing CT2 loader and scorer for a 36-symbol plaintext is specified (which
   symbols are scored, what happens with digits), with no change to the loader.
4) A numeric test list: the golden vectors of ADFGVX_MODEL.md §6 (including the intermediate
   text of Example 1.8 and its corrected ciphertext), the keyword → positions table of §3, the
   properties and the even-L equivalence of §5, the facts of §7 via `check`, my trap cases
   XD1–XD15 with my expected behaviour, phase-1 tests on synthetic ciphertexts (finds L and the
   order), phase-2 tests on synthetic substitutions, and synthetic end-to-end solves (random
   square and order, L = 1 … 10, fixture text, encrypted with my own encryption; success =
   identical plaintext, or as XB7 defines for an equivalent key or a rotated plaintext).
5) The CLI, all output files and their formats, exit codes (shared with Opgave 2) and error
   messages.
6) A performance section: runtime of phase 1 and phase 2 per run and of a full solve; how the
   work is split over processes so that the result for a seed does not depend on `--workers`;
   the benchmark that measures my implementation; the target of XC2.
7) A traceability table: every item XA1–XC5 and XD1–XD15 → SPEC_ADFGVX.md section.
8) Agent design decisions are marked "(agent decision, Dnn)" with numbers from D15 on, and
   collected in one section (to copy into dev_notes/DECISIONS.md once approved).
9) Open questions for me are listed separately at the end, numbered QX01, QX02, …; none of
   them is addressed to the teacher.
</done_when>

<output_format>
Write docs/SPEC_ADFGVX.md (English, one markdown document). Do not change any other file. Do
not commit. In your reply: the open questions first, then a short summary of the SPEC.
</output_format>
