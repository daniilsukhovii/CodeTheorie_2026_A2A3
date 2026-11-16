<task>
Implement SPEC.md: all infrastructure, the student-kernel stubs with pseudocode
and hints, and the full test suite. Do not implement any student kernel.
</task>

<context>
SPEC.md is approved; my answers to its open questions are in SPEC.md §<n> /
DECISIONS.md. CLAUDE.md defines the boundary between my kernels and your
infrastructure — follow it literally. The stubs are my working sheets: their
docstrings must let me implement each kernel without searching the internet
(contract, invariants, language-agnostic pseudocode, hints on pitfalls such as
modulo of negative numbers, the order of the rectangle rule, pairs vs. letters,
score units and temperature scale, copying a key before mutating it, explicit
seeds, complexity, and references to docs/PLAYFAIR_MODEL.md, the course notes
pages and SPEC.md).
</context>

<sources>
SPEC.md, ASSUMPTIONS.md, CLAUDE.md, docs/PLAYFAIR_MODEL.md, docs/LANGUAGE_DATA.md,
assignment/*. Language data and test texts only from the URLs in
LANGUAGE_DATA.md. If SPEC.md is ambiguous, stop and ask; do not decide.
</sources>

<done_when>
1) the repository layout of SPEC.md exists; shared code is in its own package;
2) scripts/fetch_language_data: sparse-clones CT2 LanguageStatistics into data/,
   keeps only the six languages and n = 1..5 (no "-sp" files), prints the CT2
   commit hash, and is idempotent; data/ is git-ignored;
3) the CT2 loader parses and validates the format of LANGUAGE_DATA.md §1.1,
   projects to A–Z, renormalises (and folds J into I if SPEC.md says so); tests
   check the header fields, table sizes, Σ exp ≈ 1 and the A–Z mass values of §1.2;
4) tests/fixtures: one excerpt of ≥ 3 000 letters per language from the sources
   of LANGUAGE_DATA.md §2, with a SOURCES.md (URL, file, offset);
5) every student kernel is a stub (`# STUDENT KERNEL`, raise NotImplementedError)
   with the docstring described above; nothing else raises NotImplementedError;
6) the CLI validates assignment/02-OPGAVE-playfair.txt as in SPEC.md, runs the
   orchestration around my kernels (languages, restarts, seeds, processes) with
   progress and timing, and writes the outputs of SPEC.md; with kernels missing
   it fails with a clear message naming the first missing kernel;
7) `pytest -m "not kernel"` passes; `pytest -m kernel` fails only with
   NotImplementedError; every kernel test names the SPEC.md section it checks;
   search tests are also marked `slow`; a test asserts that each stub body is
   still exactly the NotImplementedError line;
8) a benchmark script measures decryptions + scorings per second and seconds per
   annealing run once my kernels exist;
9) README.md (install with Python 3.14, fetch data, run, test, benchmark,
   expected runtime), AI_USAGE.md (every generated file → this prompt) and
   DECISIONS.md (empty template D01…) exist;
10) ruff passes; type hints everywhere; all text in English.
</done_when>

<output_format>
Write the files; do not commit. In your reply: (1) every point where you had to
interpret SPEC.md, (2) the list of student kernels with file and function name
in the order I should implement them, (3) the test command outputs.
</output_format>
