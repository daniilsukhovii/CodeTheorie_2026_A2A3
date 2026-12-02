<task>
Implement my decision S05 (dev_notes/DECISIONS.md) on the agent side: the SPEC, the kernel
contracts and stubs, the infrastructure and the tests. Fix the one wrong assertion of the
workers test. Do not change the body of any student kernel. Do not commit.
</task>

<context>
Opgave 3 (ADFGVX). All student kernels K21–K41 are now implemented by me. The end-to-end
tests showed that with XA8 (a) a letter that occurs once can become a digit (fr `BECKFR` →
`BEC1FR`, it `UNWILLING` → `UN8ILLING`); S05 explains why and replaces XA8 (a) by XA8 (b).
Read S05 first; it is the source for this prompt.

The rule of S05, exactly: let n be the number of different digrams occurring in the
intermediate text; rank them by count, descending, ties by digram index (the tie rule of K38,
D28). The first min(n, 26) are the "letter digrams": in every key of the phase-2 search they
hold letters. Consequences: a text with n ≤ 26 has no digits; a text with n > 26 has exactly
n − 26 digit symbols, the rarest ones. The penalty P is constant during the search; its
default becomes 0 (`--digit-penalty` stays, still ≤ 0).

Division of work for this prompt:
- Mine (student, do not implement or edit the bodies): K37 `mutate_substitution`, K41
  `search_substitution`, and the new K42 `letter_digrams`. K38 already satisfies the rule;
  its body stays as it is.
- Yours: everything else below. For K37, K41 and K42 you write the contract, invariants,
  language-agnostic pseudocode and hints in the docstring; K42 is a new stub
  (`# STUDENT KERNEL`, raise NotImplementedError). Kernel tests that need my new bodies will
  fail until I write them: that is expected.

Interface (decide details yourself as agent decisions D36+, and stop if something here is
impossible):
- K42 `letter_digrams(intermediate: str) -> frozenset[int]` in src/adfgvx/phase2.py: the
  digram indices (6 · row + column) of the letter digrams; ValueError on odd length or a
  letter outside ADFGVX, as K38.
- K37 `mutate_substitution(key, rng, letter_digrams=frozenset())`: as now, a swap of two
  different positions, but never one that puts a digit on a letter digram; uniform over the
  allowed swaps (rejection sampling allowed); with the default empty set the behaviour is the
  old one. The extra parameter has a default so that the shared annealing loop K18, which
  calls `mutate(key, rng)`, is unchanged.
- K41: computes the letter digrams with K42 once and passes them to K37 (for example with a
  closure); the pseudocode and hints of K41 say so. The signature of K41 stays.
</context>

<sources>
dev_notes/DECISIONS.md (S05), dev_notes/ASSUMPTIONS.md (XA8), docs/SPEC_ADFGVX.md,
docs/ADFGVX_MODEL.md, CLAUDE.md, the code and the tests. Never run an attack on
assignment/03-OPGAVE-adfgvx.txt. If something is ambiguous, stop and ask.
</sources>

<work>
1) docs/SPEC_ADFGVX.md: apply S05 everywhere it matters (§1 kernel table with K42, §4.1 P
   default 0, §6 / §8.1 the digit rule and why P no longer steers the search, §8.3 K38 already
   gives the letter digrams letters, §8.4 K37, §8.5–§8.6 K41 and K42, §9.10 preflight inputs
   for K37 and K42, §12 tests, §13 if runtimes change, §14 new agent decisions D36+, §15
   traceability). Tag every changed place "(decision S05)". Leave §16 as it is. Update the
   status line: "amended 2026-12-02 by decision S05 (prompts/09_adfgvx_digit_rule.md)".
2) dev_notes/ASSUMPTIONS.md XA8: below the Decision line add
   `Note (2026-12-02, decision S05 of dev_notes/DECISIONS.md): changed from (a) to (b); see S05.`
   and extend the Date line with `; changed 2026-12-02 (S05)`. No other change.
3) Code: the K42 stub and the new K37/K41 docstrings; the kernel registry (K42), the guard
   test, `AdfgvxKernels`, the preflight; `config.DIGIT_PENALTY = 0.0`, the CLI help and every
   place that states −60 as the default (README included).
4) Tests (no second implementation of a kernel; properties only, as CLAUDE.md allows):
   - K42: the result has min(n, 26) elements, all of them occurring digrams; every member
     occurs at least as often as every occurring non-member; odd length and foreign letters
     raise ValueError.
   - K37 with letter digrams from K42 on fixture intermediates: after many mutations every
     letter digram still holds a letter; each result differs from its input in exactly two
     positions and is a permutation of the 36 symbols; with an empty set the old properties
     hold.
   - K38 output gives a letter to every digram returned by K42 (property linking the two).
   - §12.6 digits test: for a synthetic text with digits and n > 26, the number of digit
     symbols in the result equals n − 26; for the fixture texts (no digits) the result has no
     digit (this is what the end-to-end tests then expect).
   - tests/adfgvx/test_end_to_end.py, test_results_do_not_depend_on_workers: replace
     `assert code == 0, err` by `assert code in (0, 1), err` with the comment "1 = not
     solved (Italian text, en,de only); the files are still written". This test checks
     determinism, not solving. Leave `assert code == 0` in test_end_to_end.
   - The strict end-to-end comparisons of §12.7 and test_even_key_length stay as they are.
5) Bookkeeping: AI_USAGE.md one row for this prompt; dev_notes/DECISIONS.md the agent
   decisions D36+ of step 1, in the template format, after D35.
</work>

<done_when>
1) Every item of <work> is done or stopped with a question.
2) The bodies of all student kernels K01–K41 are byte-identical to HEAD (prove it with a
   throw-away script outside the repository that compares the body after the docstring).
3) `ruff check .` clean; `pytest -m "not kernel"` green; the Playfair tests unchanged and
   green.
4) `pytest tests/adfgvx tests/common -m kernel`: list every failing test with its reason; the
   only allowed reasons are NotImplementedError of K42 and the new K37/K41 properties that my
   current bodies do not meet yet.
5) Nothing committed; no run on the Opgave 3 ciphertext.
</done_when>

<output_format>
Write the files; do not commit. In your reply: (1) the SPEC edits (section → old → new), (2)
the new agent decisions, (3) every point where you had to interpret S05, (4) the order in
which I should update K42, K37 and K41, with the tests that check each, (5) the test outputs.
</output_format>
