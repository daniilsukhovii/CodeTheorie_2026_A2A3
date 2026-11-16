<task>
Write SPEC.md for the CodeTheorie Opgave 2 solver (Playfair, ciphertext-only attack
by simulated annealing with language scoring), Python 3.14, precise enough that a
coding agent can build all infrastructure and I can implement the cryptanalysis
kernels myself from it. Do not write code yet.
</task>

<context>
CodeTheorie (University of Antwerp) programming assignment 2026; graded on a
runnable, commented program with a README, a report of at most 2 pages per Opgave
that states where AI generated code, and an oral discussion. I will personally
implement these kernels: the key square (keyword construction, letter positions),
plaintext preparation (J → I, X insertion, padding), digraph encryption and
decryption, the n-gram scoring function with language choice, key mutations, the
simulated-annealing search, and the optional plaintext clean-up. Everything else
(I/O, ciphertext validation, text normalisation, language-data fetch and loader,
CLI, orchestration of languages / restarts / seeds / processes, progress and
timing, result files, tests, benchmark, README) will be generated. The shared
parts (normalisation, language data, scoring interface, generic annealing
interface, CLI conventions) must be reusable for Opgaven 1, 3 and 4. My decisions
are fixed in ASSUMPTIONS.md; follow them exactly. The cipher is fixed by
docs/PLAYFAIR_MODEL.md and the language data by docs/LANGUAGE_DATA.md.
</context>

<sources>
Only these files in this repository: assignment/instructions.txt,
assignment/02-OPGAVE-playfair.txt, docs/PLAYFAIR_MODEL.md,
docs/LANGUAGE_DATA.md, ASSUMPTIONS.md, CLAUDE.md. If something is not stated
there, say so; do not invent rules. Where ASSUMPTIONS.md is silent or
contradicts another source, list it as an open question instead of deciding.
</sources>

<done_when>
1) the package layout is given, with a shared package separate from the Playfair
   package, and every module has a purpose, function signatures with types, and
   data structures; every student kernel is marked as such;
2) every rule and formula is written out with its convention: key string ↔
   (row, column), keyword construction, plaintext preparation incl. my choices for
   XX and odd length, the three encryption and decryption rules, the equivalence
   of the 25 shifted squares, the score (units: log base, sum or average, letters
   scored), the acceptance probability and the temperature schedule, the
   "solved" criterion, and the A–Z projection (and J folding if chosen) of the
   CT2 tables;
3) the CT2 file format is specified field by field as in LANGUAGE_DATA.md §1.1,
   with the loader's validation errors;
4) a numeric test list: the three golden vectors and the single-digraph examples
   of PLAYFAIR_MODEL.md §6, the keyword square PALMERSTON, the properties of §5,
   the 25 equivalent squares, the ciphertext facts of §7, the A–Z mass values of
   LANGUAGE_DATA.md §1.2, language identification on fixtures, synthetic
   end-to-end solves (random square, fixture text, encrypted with my own
   encryption; success = equivalent square or ≥ 99 % correct letters), and my trap
   cases from ASSUMPTIONS.md with expected behaviour;
5) the CLI, all output files and their formats, exit codes and error messages;
6) a performance section: runtime per run and per full solve, what is scored
   during the search, parallelism, the benchmark that measures my
   implementation, and the target from ASSUMPTIONS.md;
7) a traceability table: every ASSUMPTIONS.md item → SPEC.md section;
8) open questions are listed separately, including those of PLAYFAIR_MODEL.md §9.
</done_when>

<output_format>
Write SPEC.md to the repository root (English, one markdown document). Do not
commit yet. In your reply: open questions first, then a short summary of SPEC.md.
</output_format>
