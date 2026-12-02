# 11 — Audit of Opgave 3 (ADFGVX) and the shared package: answer

Fresh session, 2026-12-02, HEAD `2dd556d` (working tree clean except the untracked
`prompts/11_adfgvx_audit.md`). Report only: the only files written are this one and one row
of `AI_USAGE.md`. Nothing is committed. `solve` was **not** run on
`assignment/03-OPGAVE-adfgvx.txt`, and no key-dependent statistic was computed on it; only
`check`, `morse` and `check --result` were run on it. The result folders were read for
their metadata (`key.json` parameters, timing, `runs.csv` scores); no plaintext or square
from them is copied here.

Sources were weighed in the order of CLAUDE.md. Where two sources disagree the
disagreement is reported, not decided.

## Summary

| Severity | Count | Findings |
|---|---|---|
| critical | 1 | AUD3-1 |
| major | 2 | AUD3-2, AUD3-3 |
| minor | 13 | AUD3-4 … AUD3-16 |
| info | 4 | AUD3-17 … AUD3-20 |

Overall: the kernels K21–K42 match ADFGVX_MODEL.md and SPEC_ADFGVX.md on every edge case
checked; the infrastructure matches the SPEC; `ruff check .` is clean; the full test suite
result is in "Things checked" below. The git history shows no agent-labelled commit that
changed a kernel body. Most open points are documentation: the report does not exist yet,
the deadline in CLAUDE.md disagrees with the assignment, and several places still describe
superseded decisions (P = 0, numpy for phase 1).

Commands run: `pytest` (all markers, including `slow` and `data`), `ruff check .`,
`python -m src.adfgvx encrypt|decrypt|check|morse` on the trap cases and on the Opgave 3 file
(`check`, `morse`, `check --result` only), read-only git commands (`log`, `show`, `diff`), and two throw-away probe
scripts in the session scratch directory (outside the repository) that called the student
kernels on synthetic inputs only.

---

## Findings

### AUD3-1 — The 2-page report of Opgave 3 does not exist (critical)

- **Area:** readiness for submission
- **Location:** repository (no report file); `dev_notes/PLAN.md` §10 (outline only);
  `assignment/instructions.txt` ("Verslag: maximaal 2 pagina's per opdracht … referenties
  … waar je gebruik gemaakt hebt van AI voor het genereren van code")
- **Evidence:** no file named report/verslag anywhere in the repository; PLAN §10 lists the
  six parts (model, attack, result, validation, AI usage, references). The Opgave 2 report
  is missing too (it was already AUD-6 of `prompts/04_audit_answer.md`). The result itself
  lives only in `results/adfgvx-solve-20240228/`, which is git-ignored (`.gitignore:227`),
  so a clean clone contains the key only partly (README "Result of Opgave 3" gives the order
  and the language, not the square).
- **Why it matters:** the report is a graded deliverable; without it the submission is
  incomplete.
- **What exists already for each part of PLAN §10:**
  1. *Model:* `docs/ADFGVX_MODEL.md` §1–§6 (including the misprint `CDFA` → `GDFA`), Morse
     facts §7.
  2. *Attack:* `docs/SPEC_ADFGVX.md` §7–§9, `dev_notes/ASSUMPTIONS.md` XB1–XB6, decisions
     S05 (letter digrams) and S06 (P = −60) in `dev_notes/DECISIONS.md`.
  3. *Result:* README "Result of Opgave 3" (language, order, average −9.07, 24 used
     digrams) and `results/adfgvx-solve-20240228/key.json` (square, timing 13.9 s).
  4. *Validation:* the test suite (golden vectors, trap cases XD1–XD15, synthetic
     end-to-end solves), `check --result` (re-encryption OK), `prompts/10_…_answer.md`, this
     audit.
  5. *AI usage:* `AI_USAGE.md` (see AUD3-13 for its gaps).
  6. *References:* the sources list of `docs/ADFGVX_MODEL.md` ([N], [A], ITU-R M.1677-1),
     `docs/LANGUAGE_DATA.md` (CrypTool 2), `tests/fixtures/SOURCES.md`.
- **What is missing:** the report text; the found square in a form that survives a clean
  clone (in the report, or the result folder committed or attached); a sentence on the
  equivalent key / undetermined cells (README has it); the S05 trade-off for digits
  (AUD3-17); the runtime; the measured separation of right and wrong runs (AUD3-18).
- **Suggested fix:** write the report from PLAN §10 and the material above; put the square
  and the positions in it.
- **Owner:** documentation (student).

### AUD3-2 — The deadline in CLAUDE.md and PLAN.md disagrees with the assignment (major)

- **Area:** consistency of the sources
- **Location:** `assignment/instructions.txt:35` ("DEADLINE = dinsdag 1 december");
  `CLAUDE.md:4-5`, `dev_notes/PLAN.md:11`, `dev_notes/PLAN.md:104`,
  `prompts/06_adfgvx_spec.md:10-11` ("Tuesday 8 December 2026")
- **Evidence:** the assignment text (source 1 of CLAUDE.md) says Tuesday 1 December; the
  repository's own documents say Tuesday 8 December. No entry in `DECISIONS.md`,
  `OPENQ.md` or `ASSUMPTIONS.md` records an extension. The earlier audit
  (`prompts/04_audit_answer.md:42`, `:92`) and `prompts/05_audit_fixes_answer.md:286` used
  1 December. Today is 2 December 2026.
- **Why it matters:** if the assignment date applies, the deadline has passed and the
  missing report (AUD3-1) is urgent; if an extension was agreed, it is not documented
  where CLAUDE.md requires decisions to be recorded.
- **Suggested fix:** the student confirms which date applies and records it (with its
  source, e.g. the meeting with the teacher mentioned in PLAN.md) in `DECISIONS.md`.
- **Owner:** documentation (student).

### AUD3-3 — No solve-level test has digits in the plaintext (major)

- **Area:** tests
- **Location:** `tests/adfgvx/test_end_to_end.py:37-42`, `:55-165`;
  `tests/adfgvx/test_phase2.py:281-309`
- **Evidence:** every end-to-end and CLI `solve` test (ten messages of
  `test_end_to_end`, `test_solve_display_and_files`, `test_even_key_length`,
  `test_results_do_not_depend_on_workers`) encrypts a fixture text, and the fixtures have no
  digits (n ≤ 26 different symbols, asserted in `test_intermediates_cover_both_cases`). The
  only test with digits (`test_digits_are_the_rarest_symbols`) is one K41 run on the right
  order; it does not run phase 1, the candidate selection, K40 against the threshold, the
  language order, the S06 separation or the output files. In this session that test
  printed `true digit positions holding a digit: 2/8 … digit values found: 3QXXQXQ8 (true:
  12002026)`.
- **Why it matters:** the assignment says digits can occur ("Er kunnen dus in deze tekst
  cijfers voorkomen"). The path n > 26 is exactly where decisions S05 and S06 change the
  behaviour (fixed digit cells, P = −60 against the right candidate, the denominator of
  K40), and it is untested end to end. The real Opgave 3 text has no digits, so the result
  is not affected, but the report claims a general attack.
- **Suggested fix:** add one slow end-to-end test whose plaintext contains digits (for
  example the `digits_plaintext` of `test_phase2.py`, L = 7): exit 0, the right key length
  chosen, every letter position of the plaintext ≥ 95 % correct, the number of different
  digit symbols in `plaintext.txt` = n − 26, and `runs.csv` shows no solved run for the
  wrong candidate.
- **Owner:** agent infrastructure (tests).

### AUD3-4 — numpy is documented for phase 1 but is used only in K41 (minor)

- **Area:** consistency (XC1, SPEC, README, tests)
- **Location:** `dev_notes/ASSUMPTIONS.md` XC1 Analysis ("numpy is only required for Phase 1
  statistics"); `docs/SPEC_ADFGVX.md` §2.2 ("numpy MAY be used only inside the phase-1
  kernels K27–K29"), D30; `README.md:202` ("numpy (phase 1 of solve)");
  `pyproject.toml:10` comment ("numpy for solve (K27-K29)"); `src/adfgvx/phase1.py:9-11`;
  `src/adfgvx/phase2.py:413` (`import numpy as np` inside K41); `tests/adfgvx/test_phase1.py:19`
  (`importorskip("numpy")`); `tests/adfgvx/test_phase2.py` (no `importorskip`)
- **Evidence:** K27–K29 are pure Python (`Counter`, `itertools.pairwise`); K41 builds its
  score with numpy. So the phase-1 tests are skipped without numpy although they do not need
  it, and the K41 tests (`test_search_substitution_per_language`,
  `test_digits_are_the_rarest_symbols`) would fail with `ImportError` instead of being
  skipped. The run-time behaviour is correct: `solve` checks numpy before any work, and the
  preflight reaches K41 only after that check.
- **Why it matters:** the SPEC rule is broken by a kernel, and the report and the oral
  discussion would describe the dependency wrongly.
- **Suggested fix:** student: either keep numpy in K41 and record that in XC1 (decision
  entry), or move it. Agent (after that decision): SPEC §2.2/D30, README, pyproject comment,
  the phase-1 module docstring and the `importorskip` lines (move it to the K41 tests).
- **Owner:** student kernel (choice) / documentation.

### AUD3-5 — K41 scores with its own vectorised copy of K39 ∘ K26 (minor)

- **Area:** kernel correctness / contract
- **Location:** `src/adfgvx/phase2.py:413-456` (K41 body); contract `:353-362`
- **Evidence:** the contract defines `score = symbol_score(polybius_decode(intermediate,
  key), table, P)`; the body does not call K39 or K26 but re-implements both with numpy
  (window mask of four letters, `code − 65`, `P · #digits`). A probe on synthetic text with
  digits and 30 random keys gave `max |best_score − K39(decode(best_state))| = 3.6e-12`, so
  the two agree. The difference shows in the result files: `search_score
  −15693.578993908763` vs `full_sum −15693.578993908832` in
  `results/adfgvx-solve-20240228/key.json`.
- **Why it matters:** the invariant "best_score = K39 of the decryption with best_state"
  (docstring `:362`) holds only to rounding, and no test checks it; a later change to K39
  (for example the digit rule) would not reach the search.
- **Suggested fix:** student: keep the speed-up but state in the docstring/comment that the
  inner score is an equivalent of K39 ∘ K26. Agent: a kernel test that compares
  `res.best_score` with K39 of the decoded `best_state` (abs tol 1e-6) for a text with
  digits.
- **Owner:** student kernel (comment) / agent infrastructure (test).

### AUD3-6 — Text that still describes P = 0 or a superseded decision (minor)

- **Area:** consistency after S05/S06
- **Location and evidence** (every remaining place found with a search for "P = 0",
  "default 0", "XA8 (a)", "S05" without S06):
  - `docs/SPEC_ADFGVX.md:2-5` status line: "amended 2026-12-02 by decision S05"; S06 is not
    named. `:19-21`: S05 "overrides … answer QX03 on the default of P" — no longer true;
    the tag "(decision S06)" is used (`:344`, `:767`, `:909`, `:914`, `:1358`) but not defined
    in the tag list.
  - `docs/SPEC_ADFGVX.md:1924` (§15.2): the S05 row ends with "P default 0"; there is no S06
    row.
  - `dev_notes/DECISIONS.md:701-711` D39: title "digit penalty default 0" and Change
    `DIGIT_PENALTY = 0.0` (the note at `:713` corrects it). `:483-495` D27 has no S06 note,
    although S06 (`:745`) says "D27 and D39 amended". D36–D39 (`:665`, `:679`, `:693`,
    `:707`) say "to be approved by the student" but end with "Decision: accepted".
  - `dev_notes/ASSUMPTIONS.md` XA8: "Decision: (a)" (`:434`) and option (b) "(no penalty
    needed)" (`:420`) stand next to the notes that make (b) with P = −60 the rule.
  - `src/adfgvx/phase2.py:239` (K39 contract) cites "[S XA8 (a)]";
    `tests/adfgvx/test_phase2.py:219` docstring cites "[S XA8 (a)]";
    `src/adfgvx/config.py:26` cites "S05" but not S06.
  - Correct and historical, no change needed: `AI_USAGE.md:50` (prompt 09 row),
    `prompts/09_*`, `prompts/9_answers.md`, `docs/SPEC_ADFGVX.md:916`, `:1923`, `:1963`,
    `src/adfgvx/phase2.py:269`.
- **Why it matters:** a reader of the SPEC header or §15.2 gets the wrong default; the
  report will be written from these files.
- **Suggested fix:** add S06 to the SPEC status line, tag list and §15.2; amend D27, fix the
  D39 title (or mark it "superseded by S06"), set the status of D36–D39; restate the XA8
  decision line as "(b), P = −60 (S05, S06)"; update the two "[S XA8 (a)]" citations (the
  K39 one is a docstring line, not the body).
- **Owner:** documentation (agent for SPEC/DECISIONS/docstrings; student for the XA8
  decision line).

### AUD3-7 — No direct test of the S06 property "a wrong candidate is never solved" (minor)

- **Area:** tests (strength of the end-to-end test)
- **Location:** `tests/adfgvx/test_end_to_end.py:77-90`
- **Evidence:** `test_end_to_end` asserts exit 0 and compares `plaintext.txt` with the
  true text (or a rotation). It therefore fails when a wrong candidate scores **above** the
  right one, which is how the S06 failure was found (`[6]`, `[9]`,
  `test_even_key_length`). It does not fail when a wrong candidate is "solved" but scores
  below the right one: the round still stops and the right plaintext is chosen. No test
  reads `runs.csv` to check that every run of a wrong key length is not solved, and no
  kernel test checks that K40 of a wrong-order decryption with the default P is below
  −10.5. The S06 default itself is checked only through `key.json` with fakes
  (`test_solve_infra.py:163-165`).
- **Why it matters:** the S06 argument ("P separates the runs of different candidates") is
  the reason for the default; a regression to a weaker P would pass the suite as long as
  the right candidate still wins.
- **Suggested fix:** in `test_end_to_end`, read `runs.csv` and assert `solved == false` for
  every row whose key length is not L; optionally assert a margin (`full_avg ≤ −12`) for
  those rows.
- **Owner:** agent infrastructure (tests).

### AUD3-8 — The ADFGVX Ctrl-C paths are untested (minor)

- **Area:** tests / infrastructure
- **Location:** `src/adfgvx/solve.py:397-402` (phase 1: `RunInterrupted` →
  `KeyboardInterrupt`, nothing written), `:552-561`, `:610-612` (phase 2: write the
  completed runs with `"interrupted": true`), `src/adfgvx/cli.py:174-187`
- **Evidence:** `grep -i interrupt tests/adfgvx` finds only the key list of `key.json`. The
  shared runner's Ctrl-C handling is tested in `tests/common/test_orchestration.py` (from
  Opgave 2), but not the ADFGVX-specific branches (exit 130, empty output directory removed
  in phase 1; files written and exit 130 in phase 2; `KeyboardInterrupt` when no phase-2 run
  completed).
- **Why it matters:** SPEC §11.3 promises this behaviour; it is the only exit code of §11.3
  without an ADFGVX test.
- **Suggested fix:** two fake-kernel tests that raise `RunInterrupted` (or monkeypatch
  `run_rounds`) in phase 1 and in phase 2.
- **Owner:** agent infrastructure (tests).

### AUD3-9 — Some S05 kernel tests use validators that CLAUDE.md does not list (minor)

- **Area:** tests vs CLAUDE.md (disagreement of sources)
- **Location:** `tests/adfgvx/test_phase2.py:44-47` (`digram_counts`), `:171-185` (the
  allowed-pair set recomputes K37's forbidden condition), `:196-203` (the expected letter
  order of K38, `sorted(AZ, key=(−logp, letter))`)
- **Evidence:** CLAUDE.md lists the allowed kinds of kernel-test expectations (golden
  vectors, the listed ADFGVX properties, trap cases, synthetic cases) and allows an
  independent validator only if `ASSUMPTIONS.md` XC5 says so; XC5 chose (a) (golden vectors
  and re-encryption). SPEC_ADFGVX §12.6 (written for S05, D37) prescribes exactly these
  tests. None of them is a full second implementation of a kernel, but the K38 test
  re-derives half of K38's rule and the K37 test re-derives its forbidden condition.
- **Why it matters:** the rule set and the SPEC disagree; CLAUDE.md says to report, not to
  choose.
- **Suggested fix:** the student decides: either add an XC5 note allowing these
  validators (counts, the K37 condition, the K38 letter order), or rewrite the tests as pure
  properties (for K38: `key[1]` has the highest unigram probability of all letters).
- **Owner:** documentation (student decision), then agent infrastructure.

### AUD3-10 — Kernel error messages and two untested error paths (minor)

- **Area:** kernels (quality)
- **Location:** `src/common/transposition.py:168-169` (K22: `length < 1` raises "n must be
  non-negative"); `src/adfgvx/square.py:259-260` (K26: an odd length raises "invalid
  intermediate symbol"); `src/adfgvx/phase2.py:61-62` (K36) and `:515-516` (K42):
  `ValueError()` without a message
- **Evidence:** probe: `column_lengths(3, 0)` → `ValueError('n must be non-negative')`. The
  K22 error cases (`n < 0`, `length < 1`) are in the contract but no test covers them.
- **Why it matters:** behaviour is correct; the messages mislead whoever debugs, and the
  oral discussion may ask about them.
- **Suggested fix:** student: precise messages. Agent: two `pytest.raises` cases for K22.
- **Owner:** student kernel / agent infrastructure (test).

### AUD3-11 — A letter ciphertext with a final newline gives a warning (minor)

- **Area:** input validation (design consistency)
- **Location:** `src/adfgvx/check.py:146-161`; SPEC_ADFGVX §10.2 letters step 2
- **Evidence:** `python -m src.adfgvx morse -i assignment/03-OPGAVE-adfgvx.txt | python -m
  src.adfgvx morse` prints `Warning: removed 1 whitespace characters from the ciphertext`
  (the final newline of the first command's output). The same happens for any letters file
  written by `encrypt -o` or `morse -o` and then given to `decrypt -i`, `check` or `solve`.
  For Morse input, decision E2 makes leading and trailing whitespace silent.
- **Why it matters:** conforms to the SPEC, but the program warns about its own output
  format; a user may think the file is damaged.
- **Suggested fix:** a student decision (an E2-style note for letters: leading and trailing
  whitespace silent), then a one-line change in `validate_ciphertext` and its test.
- **Owner:** documentation (student decision) / agent infrastructure.

### AUD3-12 — CPU time is approximated and printed in the "Phase 2" line (minor)

- **Area:** infrastructure (output)
- **Location:** `src/adfgvx/solve.py:628-630`; `src/adfgvx/output.py:189-190`
- **Evidence:** with `workers > 1`, `cpu_seconds` adds the phase-1 climbs' **wall** seconds
  (`Phase1Run.seconds` is `perf_counter`) as CPU time; the summary prints this
  whole-solve value as `Phase 2: … CPU …`. Example: `results/adfgvx-solve-20240228`
  reports `cpu_seconds 115.1` for a 13.9 s solve.
- **Why it matters:** the numbers may be quoted in the report.
- **Suggested fix:** measure CPU per climb (`process_time`) as phase 2 does, and label the
  value "CPU (whole solve)" or split it per phase.
- **Owner:** agent infrastructure.

### AUD3-13 — AI_USAGE.md is incomplete for Opgave 3 (minor)

- **Area:** CLAUDE.md compliance (bookkeeping)
- **Location:** `AI_USAGE.md`
- **Evidence:**
  - the agent replies kept in the repository, `prompts/06b_answers.md`,
    `prompts/07_answers.md` and `prompts/9_answers.md`, have no row (the files are
    agent-generated text; the 03/04/05/10 answer files do have rows);
  - commit `83a3ce9` ("ADFGVX cleanup", the claude.ai row at `AI_USAGE.md:52`) also changed
    `dev_notes/PLAN.md` (prompt renumbering 08–10 → 10–12), which that row does not list;
  - the intro says "All agent-generated content was produced by a coding agent (Claude
    Code)", but three rows are claude.ai chat sessions;
  - naming: `prompts/9_answers.md` breaks the two-digit scheme.
- **Why it matters:** the report must state where AI generated content; AI_USAGE.md is its
  source.
- **Suggested fix:** add the three rows, add `dev_notes/PLAN.md` to the cleanup row, say
  "Claude Code or a claude.ai chat session" in the intro; optionally rename the file.
- **Owner:** documentation.

### AUD3-14 — `reading_order` and `parse_keyword` are unused, and one docstring says otherwise (minor)

- **Area:** dead code / misleading docstring
- **Location:** `src/common/transposition.py:49-59` ("For messages only (``-v`` output)");
  `src/adfgvx/keys.py:80-83`
- **Evidence:** no call of `reading_order(` or `parse_keyword(` in `src/`; the `-v` output
  of `encrypt`/`decrypt` prints the positions, not σ (`cli.py:114-118`); `cli.resolve_key`
  repeats the body of `parse_keyword`.
- **Why it matters:** small, but the docstring promises a use that does not exist.
- **Suggested fix:** use `parse_keyword` in `resolve_key`; either print the reading order in
  `-v` or change the docstring to "for tests and messages".
- **Owner:** agent infrastructure.

### AUD3-15 — README test runtimes are stale and Opgave 3 has none (minor)

- **Area:** reproducibility (README)
- **Location:** `README.md` §6 table (`pytest -m "not slow"` ≈ 25 s, 284 tests;
  `pytest -m slow` ≈ 6.3 min, both measured 2026-11-30, before Opgave 3); Opgave 3 "Test"
  section (no time)
- **Evidence:** the suite now has the Opgave 3 tests (numbers of this session in "Things
  checked"); the Opgave 3 slow tests run ten end-to-end solves plus the phase-1 and K41
  tests.
- **Why it matters:** a grader running `pytest` from a clean clone has no idea how long it
  takes.
- **Suggested fix:** re-measure and put the Opgave 3 slow-test time into the Opgave 3
  "Test" section; mark the §6 rows as Opgave 2 only.
- **Owner:** documentation.

### AUD3-16 — The vectorised body of K41 has no comments (minor)

- **Area:** code quality ("voldoende commentaar")
- **Location:** `src/adfgvx/phase2.py:413-456`
- **Evidence:** the numpy scorer (digram indices, `code − 65` so that digits become
  negative, the four-letter window mask, the rolling 4-gram index, `P · #digits`) has no
  comment; the long docstring above it is the agent's contract and pseudocode, which
  describe a different (non-vectorised) body.
- **Why it matters:** the assignment asks for sufficient comments, and the oral discussion
  will ask the student to explain this code.
- **Suggested fix:** four or five comment lines in the body; mention that it is equivalent
  to K39 ∘ K26 (see AUD3-5).
- **Owner:** student kernel.

### AUD3-17 — The S05 trade-off, measured: most true digits come out as letters (info)

- **Area:** attack design (for the report)
- **Location:** `tests/adfgvx/test_phase2.py:281-309`; DECISIONS S05; SPEC §8.1
- **Evidence:** output of this session's run: `digits in output: 2; true digit positions
  holding a digit: 2/8; … digit values found: 3QXXQXQ8 (true: 12002026)`. With n = 28 only
  the two rarest symbols (1 and 6) can be digits; 0 and 2 are among the 26 most frequent
  and are read as the unused letters Q and X.
- **Why it matters:** this is the accepted trade-off of S05, but its size (6 of 8 digits
  wrong in a text with two four-digit numbers) belongs in the report.
- **Suggested fix:** mention it in the report next to the undetermined cells.
- **Owner:** documentation (student).

### AUD3-18 — On the real data the best wrong language is 0.29 nats from the threshold (info)

- **Area:** "solved" rule
- **Location:** `results/adfgvx-solve-20240228/runs.csv` (read only); ADFGVX_MODEL.md §8
- **Evidence:** right candidate: fr −9.07 (solved), it −10.79, es −11.12, en −11.32, de
  −11.36, nl −11.68; wrong candidate (L = 9, 132 digits each): −15.32 … −15.70. The planning
  prototype gave −11.2 … −12.9 for a wrong table. Only fr passed −10.5.
- **Why it matters:** no effect on the result (the best run is chosen by K10, and fr is
  1.7 nats ahead), but the margin of the threshold against a related language is smaller
  than the model expected; the S06 margin against the wrong candidate is large (≈ 5 nats).
- **Suggested fix:** state both margins in the report.
- **Owner:** documentation (student).

### AUD3-19 — What the git history can and cannot show about the kernel boundary (info)

- **Area:** CLAUDE.md compliance
- **Evidence:** a script compared the body (docstring excluded) of every `# STUDENT KERNEL`
  function at each commit from `d374798` to `2dd556d`:
  - `d374798` (P7, agent): all 21 kernels K21–K41 are exactly the `NotImplementedError`
    stub; `b78b556` (P9, agent) adds the K42 stub and changes K37's signature only;
  - the bodies appear and change only in commits labelled as the student's
    (`7364200`, `11dbbbb`, `70d154e`, `4b4126a`, `1dfa0a6`, `ec756bd`, `afc2d8d`, `969d7aa`);
  - the agent and claude.ai commits `ad22666`, `ba62208`, `36433c5`, `7fe9789`, `c468a01`,
    `9d81e4e`, `83a3ce9`, `2dd556d` change no kernel body; `83a3ce9` changes docstrings
    of K39/K41 only, as its AI_USAGE row says;
  - `src/playfair/` and the existing `src/common/` modules are unchanged since `bdd94e1`
    (`git diff --stat bdd94e1 HEAD`): only `src/kernels.py` (registry extended, `KERNELS`
    unchanged), `tests/test_guard.py` and `pyproject.toml` changed, plus the two new
    modules.
- **What it cannot show:** every commit has the same author (the student's git identity),
  including the agent's P7 and P9 work and the claude.ai patches, so authorship rests on the
  commit messages and AI_USAGE.md, not on git. Git cannot show whether code typed by the
  student was written with AI help outside the recorded sessions.
- **Owner:** — (statement for the report).

### AUD3-20 — An extra result folder is not documented (info)

- **Location:** `results/adfgvx-20261202-180254/` (git-ignored)
- **Evidence:** a solve with `--split-words` at 18:02, before the commits of 18:02–18:42
  (S06 docs, cleanup); same seed, same key and score as `adfgvx-solve-20240228`; it holds
  `plaintext_words.txt`. README names only the two other folders.
- **Suggested fix:** delete it or mention it as the `--split-words` example.
- **Owner:** documentation (student).

---

## Things checked and found correct

**Kernels K21–K42** (read line by line against ADFGVX_MODEL.md §2–§5 and SPEC §5, §7, §8;
probes on synthetic data):

- K21: equal letters left to right (`AAA` → 1 2 3, `ZZAA` → 3 4 1 2); the §3 table, XD5,
  XD13 via the tests.
- K22: long columns are the leftmost grid columns; `(28, 10)`, `(3, 5)` (N < L), `(0, 4)`.
- K23/K24: σ computed inside the kernels (answer QX12); round trip for every L = 1…10 and
  N ∈ {0, 1, L − 1, L, L + 1, 2L − 1, 2L, 4L − 1} with 20 orders each: 0 failures; L = 1 is
  the identity.
- K25/K26: row label first; odd length, foreign letter and invalid square → ValueError.
- K27/K28: non-overlapping digrams, overlapping pairs (QX01), 0.0 below 2 (D28), odd length
  → ValueError; K29 = K27(K24) + λ·K28(K24).
- K30–K34: the four §7.2 examples; validation of negative indices; K34 deduplicates in a
  fixed order and shuffles with the rng only.
- K35: first improvement, strict `>`, evaluations include the initial call.
- K36–K38: K37 draws ordered pairs uniformly with the shift trick and rejects on a
  symmetric condition, so it is uniform over the allowed unordered pairs and always ends
  (two letter cells are always allowed); with the empty set it never rejects. K38 ranks by
  (−count, index) and (−logp, letter), digits last, so its first 26 digrams contain K42's
  set (also checked for a text with n < 26).
- K39/K40: digits split the letter runs, P per digit, runs < 4 contribute 0; denominator
  `len − 3` with digits included (QX04); ValueError below 4.
- K41: K42 once per run, mutation bound by a closure, K18 unchanged, `best_state` (not the
  final state) is what `run_phase2_one` decodes.
- K42: odd length / foreign letter → ValueError; only occurring digrams; first min(n, 26)
  by (−count, index).

**Infrastructure:** Morse slash/space modes, terminator, `//`, leading `/`, inner and outer
whitespace (E2, D35); XD9–XD12 via the CLI (exit codes and messages as TRAPCASES.md);
keyword/order/square validation and repair (XD6–XD8); errors before warnings (D21);
phase-1 plan and seeds (D18), candidate ranking and ties, `k_eff`; phase-2 index formula,
seeds, rounds and stop at the end of the first solved round (D19); results independent of
`--workers` (fake-kernel test for 1/3/12 and real-kernel test for 1/3); failed climbs and
languages; "solved" = any run of the sequence, best = first language of K10, consistent
with the verdict line; re-encryption check (holds for every key, D33); `unused_digrams`,
`digit_cells`, marked table and legend (D34); `key.json`, `runs.csv`, `phase1.csv`,
`plaintext_words.txt` only with `--split-words`; exit codes 0/1/2/3/4/5; preflight order
including K42 before K37/K41; numpy checked before any work; no module-level numpy import.

**Opgave 3 file:** `check` prints the facts of ADFGVX_MODEL.md §7 (14 096 characters,
3 466 tokens, terminator, counts A 1196 D 650 F 621 G 192 V 423 X 384, N mod 5 = 1,
N mod L = 0 0 1 2 1 4 1 2 1 6) with no warning; `morse` round trip reproduces the file;
`check --result` gives `re-encryption: OK` for `adfgvx-solve-20240228` and `adfgvx-repro`.

**Trap cases via the CLI:** XD1 `VGXGVXVVDVVGVVXAVVAVXGAV`, XD2
`VDAXFVXXFFGGVADGGFDVGGGAGAXG`, XD3 empty line, XD9 error at position 26, XD11 `5N` with
one empty-token warning, XD12 token 3, XD13 `XWOPRNCRHA4NAW` — all as TRAPCASES.md.

**Values across documents:** threshold −10.5, k = 2, R = 60, M = 60 (5 rounds of 12),
λ = 1, schedule 20 → 0.2 in 100 × 600, key lengths 1–10, P = −60, `MIN_SOLVE_LETTERS` = 8:
the same in ASSUMPTIONS (XB3–XB6), SPEC §4.1, `config.py`, CLI help, README and the
`key.json` of the result folders (except the places listed in AUD3-4 and AUD3-6).

**Runtime claims:** README "Expected runtime" matches the `timing` of the result folders
exactly (13.9 s = 6.2 + 6.7, one run 3.6 s; `--workers 3`: 20.1 s = 11.7 + 7.3, one run
1.5 s); the worst-case estimate (≈ 40 s / ≈ 48 s) follows from them.

**CLAUDE.md:** English everywhere in code, docs and CLI output (Dutch only in quotations of
the course notes and the assignment); `data/`, `results/`, `src/benchmarks/results/`
git-ignored and not tracked; every random number comes from an explicit `random.Random`
(no `random.<function>(` or `np.random` call in `src/` or `tests/`); fakes implement no
kernel (`tests/adfgvx/fakes.py`: lookup tables, identities, constants).

**Tooling:** `ruff check .` → "All checks passed!". `pytest` (all markers, Python 3.14.10,
12 CPUs): **658 passed in 705.9 s (11 min 46 s)**, 0 failed, 0 skipped, exit 0 (Playfair
tests included, so Opgave 2 is still green; no failures from an older interpreter to
report, since 3.14 was used). This is the figure AUD3-15 suggests putting into the README. Benchmark: not re-run (it would write a new
file into `src/benchmarks/results/`); the existing
`bench-adfgvx-20261202-191106.json` (12 workers, full run, seed 1, synthetic L = 10) reports
PASS: one phase-2 run 1.30 s, 45 500 iterations/s, climbs 0.03–0.21 s for L = 6–10, projected
worst case 28.7 s against the 1 200 s target, consistent with the README.

---

## Cross-reference with `prompts/10_adfgvx_verification_answer.md`

Read only after the findings above were written. Prompt 10 was a black-box check of the
result (no source read, no `solve`); this audit reads the code. Both agree that the result is
correct and reproducible.

| Prompt 10 | This audit | Status at HEAD |
|---|---|---|
| Checks 1–9 all PASS (inputs, key, cipher checks, re-encryption, plaintext, scores, format, reproducibility, performance) | consistent: the facts, `check --result`, the trap cases and the timings were re-checked here with the same values | agrees |
| Check 3: golden vectors [N] Ex. 1.6 and 1.7 NOT CHECKED (no CLI command for a transposition alone) | the kernel tests `test_transpose_golden` / `test_untranspose_golden` (`tests/common/test_transposition.py:119-130`) cover both vectors and pass in this session's `pytest` | closed: cite the kernel tests in the report |
| Open point 1: README runtime row quoted the numbers of `adfgvx-20261202-180254` | README now quotes 13.9 / 6.2 / 6.7 / 3.6 s and the `--workers 3` row; they match the `timing` of the named folders (fixed in commit `2dd556d`) | resolved |
| Open point 2: benchmark not run | `src/benchmarks/results/bench-adfgvx-20261202-191106.json` now exists (19:11, after prompt 10): PASS, `t_run` 1.30 s, parallel slowdown 3.9×, projected phase 1 3.3 s, best 8.4 s, worst 28.7 s against 1 200 s. Not re-run here so that no file is written into the tree. README does not quote it (optional) | resolved |
| Open point 3: `it` at −10.79, 0.29 nats from the threshold | AUD3-18 (same numbers; adds the ≈ 5-nat margin of the wrong candidate) | agrees, for the report |
| Open point 4: three deviations of the plaintext from the published text | not in scope here (no plaintext read); prompt 10's argument (a wrong cell changes every occurrence of a symbol, so it cannot delete or reorder letters) is sound | for the report |
| Open point 5: 12 undetermined cells | consistent with `unused_digrams` / `digit_cells` and SPEC §9.8; AUD3-1 lists it for the report | agrees |
| Open point 6: golden vectors only via kernel tests | see check 3 above | agrees |
| Open point 7: warning for a trailing newline in a letters file | AUD3-11 (same observation, with the SPEC rule behind it and the asymmetry with E2) | agrees |
| — | AUD3-1 … AUD3-10, AUD3-12 … AUD3-17, AUD3-19, AUD3-20 need the source, the tests or the history, which prompt 10 did not read | new here |

Prompt 10 reports the third folder `results/adfgvx-20261202-180254/` as byte-identical in
key and plaintext (its §8); AUD3-20 only asks to document or delete it.
