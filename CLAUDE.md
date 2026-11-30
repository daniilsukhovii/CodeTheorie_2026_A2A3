# CLAUDE.md — Rules for coding agents in this repository

Project: CodeTheorie 2026–2027 programming assignment. The student works alone and does two
Opgaven: **Opgave 2 (Playfair)**, finished (deadline Tuesday 8 December 2026), and
**Opgave 3 (ADFGVX)** (deadline Tuesday 8 December 2026), in this repository and in the same
style. The shared package `src/common/` is reused by both. Course: Codetheorie, University
of Antwerp.

## Division of work (non-negotiable)

- The **student** writes every function that performs or decides cryptanalysis
  ("student kernels").
  - Opgave 2: the key square (keyword construction, letter positions), plaintext
    preparation (J → I, X insertion, padding), digraph encryption and decryption, the
    language scoring function and language choice, key mutations, the simulated-annealing
    search, and the optional X/J clean-up of the plaintext.
  - Opgave 3: the Polybius substitution and its inverse, the column order of a keyword,
    the columnar transposition and its inverse, the statistic that scores a candidate
    transposition, the mutations of a column order and of a substitution key, the search
    for the transposition, and the search for the substitution (which reuses the shared
    scoring and annealing kernels).
- The **agent** writes infrastructure only: I/O and parsing (including Morse code to
  ADFGVX letters), input validation, text normalisation, language-data fetching and
  loading, CLI, orchestration around the kernels (key lengths, languages, restarts, seeds,
  processes), progress/timing output, result files, tests, README, benchmark.
- A student kernel is marked with the comment `# STUDENT KERNEL` and its body is
  exactly `raise NotImplementedError("student kernel: <name>")`. Never implement,
  complete, "fix" or partially fill such a body, not even when asked by a test
  failure or another file. Never place a working implementation anywhere else
  (helpers, tests, conftest, notebooks, docstrings).
- Each student kernel has a docstring with: contract (inputs, outputs, invariants),
  **language-agnostic pseudocode**, implementation hints, complexity, and references
  (`docs/PLAYFAIR_MODEL.md §…` or `docs/ADFGVX_MODEL.md §…`, course notes page, the SPEC
  section). Pseudocode must not be valid Python.
- Tests for kernels use only:
  - the golden vectors of `docs/PLAYFAIR_MODEL.md §6` and `docs/ADFGVX_MODEL.md §6`;
  - mathematical properties. Playfair: decrypt ∘ encrypt = identity, no equal letters
    in a ciphertext digraph, reverse-pair property, 25 equivalent shifted squares, a
    mutation returns a permutation of the 25 letters. ADFGVX: decrypt ∘ encrypt =
    identity, untranspose ∘ transpose = identity for every length and order, the
    ciphertext is a permutation of the intermediate text, the equivalent key of even L
    (ADFGVX_MODEL.md §5), a mutation returns a permutation of its input;
  - the trap cases of `dev_notes/TRAPCASES.md` (expected values supplied by the student;
    each such test cites `[S D#]` (Opgave 2) or `[S XD#]` (Opgave 3) in its docstring);
  - synthetic cases generated **with the student's own encryption** after its golden
    tests pass.

  Tests must not contain a second implementation of a kernel, unless
  `dev_notes/ASSUMPTIONS.md` (C5 or XC5) explicitly allows an independent validator.
- Never run an attack on the real Opgave 2 or Opgave 3 ciphertext yourself, and never try
  to recover their keys or plaintexts by any means. This includes key-dependent statistics
  such as the key length of the Opgave 3 ciphertext. Reading, converting and validating
  these files (`check`) is allowed.

## Conventions

- Python **3.14**. Standard library only unless `dev_notes/ASSUMPTIONS.md` (C1 or XC1)
  allows numpy and wordninja.
- Everything in the repository is **English**: code, comments, docstrings, docs,
  commit messages, CLI output.
- Type hints everywhere; `ruff`-clean; tests with `pytest`. Kernel tests carry the
  marker `kernel` so that `pytest -m "not kernel"` is green before the student starts.
  Tests that run a search carry the marker `slow` as well.
- The Playfair alphabet is the 25 letters without J; a key is a 25-letter string
  read row by row (PLAYFAIR_MODEL.md §2). The ADFGVX plaintext alphabet is the 36 symbols
  A–Z and 0–9; a square is a 36-symbol string read row by row; a transposition key is a
  column order (ADFGVX_MODEL.md §2–§3). Randomness always takes an explicit seed.
- Language data lives in `data/` (git-ignored) and is fetched by a script; never
  commit downloaded data. Small test fixtures in `tests/fixtures/` are allowed and
  each records its source.
- Do not change the behaviour of the Opgave 2 program while working on Opgave 3; changes
  to `src/common/` must keep every Playfair test green.

## Sources of truth, in order

1. `assignment/` (the teacher's texts) 2. `dev_notes/ASSUMPTIONS.md` and
`dev_notes/TRAPCASES.md` (student decisions and trap cases)
3. `docs/PLAYFAIR_MODEL.md`, `docs/ADFGVX_MODEL.md`, `docs/LANGUAGE_DATA.md`
4. `docs/SPEC.md` (Opgave 2 and the shared package), `docs/SPEC_ADFGVX.md` (Opgave 3).
If two disagree, stop and report the conflict; do not choose silently. Do not invent
rules that none of them states.

## Bookkeeping

- Every file or substantial block of code or tests generated by an agent is listed in
  `AI_USAGE.md` (file, prompt file in `prompts/`, date). The report must say where AI
  generated code.
- Design decisions and their reasons go to `dev_notes/DECISIONS.md` (D01, D02, …).
- Do not commit unless asked. No secrets, no personal data in the repository.
