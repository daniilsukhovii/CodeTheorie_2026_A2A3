<task>
Fix the accepted findings of the Opgave 3 audit (prompts/11_adfgvx_audit_answer.md) that
belong to the agent: documentation, infrastructure and tests. Do not change the body of
any student kernel. Do not commit; the student reviews the diff and commits.
</task>

<context>
CodeTheorie 2026 programming assignment, Opgave 3 (ADFGVX). Read CLAUDE.md and
prompts/11_adfgvx_audit_answer.md first; the AUD3 numbers below refer to that audit. The
audit was made at commit 2dd556d. Before this prompt the student committed the audit
files (prompts/11_*, its AI_USAGE.md row). Check that `ruff check .` is clean and
`pytest -m "not slow"` is green before you start; report it if not.

Student decisions for this prompt (2026-12-02), to be recorded in item A5:
- S-a (AUD3-1): the 2-page report is written later by the student, as a PDF outside this
  prompt. Do nothing for it except the list of report points in the answer.
- S-b (AUD3-2): the deadline of Opgaven 2 and 3 was moved to Tuesday 8 December 2026;
  assignment/instructions.txt is an old version of the assignment text with the old
  date. It stays unchanged (it is the teacher's text); the move is recorded (A5).
- S-c (AUD3-4): numpy stays in K41. numpy is allowed in the `solve` kernels K27–K29 and
  K41 (imported inside the function body, D30); today only K41 uses it. The documents
  and tests follow the code (item B1).
- S-d (AUD3-9): the three validators of tests/adfgvx/test_phase2.py (digram counts, the
  K37 forbidden-pair condition, the K38 letter order) are allowed; record that as a note
  to ASSUMPTIONS XC5. The tests are not changed.
- S-e (AUD3-11): leading and trailing whitespace of a LETTERS ciphertext is removed
  silently, as decision E2 does for Morse; whitespace between the first and the last
  non-whitespace character still gives the warning (item D1).
- S-f (AUD3-6): the agent rewrites the Decision line of ASSUMPTIONS XA8 (item A3).
- S-g: AI_USAGE.md records the code-related agent work and the agent's answer files, not
  the planning documents (CLAUDE.md, PLAN.md, docs/*) or the prompt texts (rule S-h of
  prompts/05_audit_fixes.md). So AUD3-13's request to add dev_notes/PLAN.md to the
  claude.ai cleanup row is NOT done; say so in the answer.

You run in Claude Code on the student's development machine (12 logical CPUs, Python
3.14).
</context>

<sources>
CLAUDE.md, prompts/11_adfgvx_audit_answer.md (findings with file:line evidence; locate
by content, lines may have moved), prompts/10_adfgvx_verification_answer.md,
dev_notes/*, docs/SPEC_ADFGVX.md, README.md, AI_USAGE.md, pyproject.toml, the code and
tests, and the git history. From result folders use only `seed`, `parameters`,
`language`, `runs`, `timing`, `reencrypt_ok` of key.json. docs/ADFGVX_MODEL.md,
docs/LANGUAGE_DATA.md, docs/PLAYFAIR_MODEL.md and assignment/* are fixed input
documents: do not edit them. If a fix needs a decision that none of these sources
states, stop and ask; do not decide.
</sources>

<rules>
- Student kernels: the body of every `# STUDENT KERNEL` function (everything after its
  docstring), K01–K42, stays byte-identical to HEAD. Prove it at the end with a small
  throw-away script outside the repository that compares the 42 bodies between HEAD and
  the working tree. Kernel docstrings may be edited (stub territory).
- Never run `solve` on assignment/03-OPGAVE-adfgvx.txt or assignment/02-OPGAVE-playfair.txt.
  `check`, `morse` and `check --result` are allowed.
- Student text stays as written: the answers in SPEC_ADFGVX §16 and the decision texts in
  ASSUMPTIONS, TRAPCASES and DECISIONS. Where such text is outdated, add a dated note
  ("Note (2026-12-02, prompt 12): …") next to it. The only exception is item A3, which the
  student asked for (S-f).
- prompts/01–11 and every *_answer.md are history: do not edit or rename them. Keep the
  historical rows of AI_USAGE.md as they are, except the intro sentence (A6).
- Mark every changed place in docs/SPEC_ADFGVX.md with "(change 12)".
- Do not change the behaviour of Opgave 2; all Playfair tests stay green.
- English; type hints; `ruff check .` clean.
- Infrastructure changes come with tests. Tests follow CLAUDE.md: no second
  implementation of a kernel in tests or fakes. New kernel tests use only properties
  and invariants stated in the kernel contracts, trap cases, or synthetic messages made
  with the student's own encryption; mark them `kernel` (and `slow`, `data` as needed).
</rules>

<work>
A. Documentation consistency

A1 (AUD3-6) docs/SPEC_ADFGVX.md: name decision S06 in the status line; define the tag
   "(decision S06)" in the tag list next to "(decision S05)" (the student's decision S06
   of DECISIONS.md, 2026-12-02: the default of P is −60 again; it overrides S05 on that
   default), and correct the S05 sentence that says S05 overrides QX03 on the default of P
   (true only until S06); in §15.2 complete the S05 row ("P default 0" → "P default 0,
   −60 again by S06") and add an S06 row with its sections. Search the whole SPEC once more
   for "P = 0", "default 0", "0.0" next to the penalty, and fix what is not historical.
A2 (AUD3-6) dev_notes/DECISIONS.md: a dated note on D27 (default −60 by S06, as S06 says
   "D27 and D39 amended"); append " (superseded by S06)" to the title of D39. Do not
   change the "Who" or "Decision" lines of D36–D39.
A3 (AUD3-6, S-f) dev_notes/ASSUMPTIONS.md XA8: the Decision field becomes
   "Decision: (b) with the default P = −60 (decisions S05 and S06, 2026-12-02).
   Originally (2026-11-30): (a), The default value is P = -60; the additional flag option
   allows users to specify their own value; this is intended for cases where the assumed
   penalty value is incorrect."
   Keep the original sentence verbatim and the two existing notes. If option (b)'s text
   "(no penalty needed)" contradicts this, add a dated note under the options; do not
   rewrite the option.
A4 (AUD3-6) Citations: the K39 docstring in src/adfgvx/phase2.py and the docstring of
   `test_symbol_score_values` in tests/adfgvx/test_phase2.py cite "[S XA8 (a)]" for the
   letter-run rule; it holds in (b) too: write "[S XA8 (a), kept in (b)]". The comment of
   `DIGIT_PENALTY` in src/adfgvx/config.py names S05 only: add S06.
A5 (S-b, S-c, S-d, S-e, S-f) dev_notes/DECISIONS.md: add, in the template format and
   before the D-999 template, two student entries (Who: Daniil Sukhovii; Date 2026-12-02;
   Decision: accepted):
   - S07 "Deadline of Opgaven 2 and 3 moved to 8 December 2026": the date in
     assignment/instructions.txt (1 December) is from an older version of the assignment
     text, which stays unchanged; CLAUDE.md and PLAN.md use the moved date. How found:
     AUD3-2.
   - S08 "Answers to the Opgave 3 audit (prompt 11)": S-a, S-c, S-d, S-e, S-f, S-g above,
     one line each, with the AUD3 number.
   Then dated notes that point to S08 in ASSUMPTIONS XC1 (numpy: K41 uses it; allowed in
   K27–K29 and K41), XC5 (the three validators allowed) and XA4 (letters: leading and
   trailing whitespace silent).
A6 (AUD3-13) AI_USAGE.md: intro sentence "produced by a coding agent (Claude Code)" →
   "produced by a coding agent (Claude Code) or in a claude.ai chat session (rows that say
   so)"; add rows for the agent answer files prompts/06b_answers.md,
   prompts/07_answers.md and prompts/9_answers.md (date from git log, prompt it answers);
   do not rename them. At the end: one row for the changes of this prompt and one for
   prompts/12_adfgvx_audit_fixes_answer.md.

B. numpy (AUD3-4, S-c)

B1 SPEC_ADFGVX §2.2 and the D30 row, README (install comment "numpy (phase 1 of solve)",
   the sentence about `pytest.importorskip`), the pyproject.toml comment
   ("numpy for solve (K27-K29)"), the module docstring of src/adfgvx/phase1.py: numpy is
   needed by `solve` because K41 uses it; K27–K29 may use it and today do not. Tests:
   tests/adfgvx/test_phase1.py runs without numpy (remove its module-level
   `importorskip("numpy")` if no test in it needs numpy; check); every test that calls
   K41 (`search_substitution`) with the real kernels is skipped without numpy
   (`pytest.importorskip` in that test or a numpy-only module/marker); verify by running
   those files once in an environment without numpy (a temporary venv outside the
   repository) and report the skip/pass counts.

C. Tests

C1 (AUD3-3) tests/adfgvx/test_end_to_end.py: one slow end-to-end test with digits in the
   plaintext: the `digits_plaintext` of test_phase2.py (move it to tests/adfgvx/conftest.py
   so both files use it), key from `synthetic_key("digits-e2e", 7, length=7)` (odd L, so no
   equivalent key), encrypted with the student's own `encrypt_text`, solved through the
   CLI with `--seed 1` and the defaults. Assert: exit 0; the key length of key.json is 7;
   the found plaintext (or a rotation by one symbol, as `test_end_to_end`) agrees with the
   true one on ≥ 95 % of the true letter positions; the number of different digit symbols
   in plaintext.txt equals n − 26 (n = the number of different symbols of the plaintext,
   here 28); no run in runs.csv with key length ≠ 7 is solved. If the test fails, do not
   loosen it and do not touch any kernel: keep it, report the numbers, and name it in your
   reply.
C2 (AUD3-7) `test_end_to_end` (all ten lengths) and `test_even_key_length`: also read
   runs.csv and assert `solved == false` for every row whose key length is not the true L.
   Record in the answer the highest `full_avg` of those rows over all cases (the S06
   margin); do not add a margin assertion.
C3 (AUD3-5) tests/adfgvx/test_phase2.py: a kernel test of the K41 invariant
   "best_score = K39 of the decryption with best_state": the digits intermediate text,
   a short schedule (for example t0 = 2.0, t_step = 1.0, 200 iterations per step) and
   P = −60; assert |res.best_score − symbol_score(polybius_decode(intermediate,
   res.best_state), table, −60)| ≤ 1e-6.
C4 (AUD3-8) tests/adfgvx/test_solve_infra.py: with fake kernels, make phase 1 and phase 2
   raise the interruption the way test_orchestration.py or the Playfair tests do
   (monkeypatch `run_rounds` if that is the simplest); assert SPEC_ADFGVX §11.3: phase 1 →
   exit 130, nothing written, the empty output directory removed; phase 2 with completed
   runs → exit 130, the files written with `"interrupted": true`; phase 2 without a
   completed run → exit 130 and nothing written.
C5 (AUD3-10, test part) tests/common/test_transposition.py: the error cases of the K22
   contract (`n < 0`, `length < 1` → ValueError), with `pytest.raises` (no message match).

D. Infrastructure

D1 (AUD3-11, S-e) src/adfgvx/check.py `validate_ciphertext`, letters mode: strip leading
   and trailing whitespace silently; inner whitespace keeps the warning with its count.
   SPEC_ADFGVX §10.2 letters steps and its examples, and README "Input rules", "(change
   12)". Tests: a letters file with a final newline gives no warning; inner whitespace
   still warns with the right count; update any existing test that expected the old
   warning, and say which.
D2 (AUD3-12) CPU time: measure each phase-1 climb's CPU with `time.process_time()` in
   `run_phase1_one` (as phase 2 does) and use it instead of the wall `seconds` in the
   `cpu_seconds` total; phase1.csv and the key.json schema stay as SPEC §11.2 (add no
   column; if a field must be added, stop and ask). The summary prints the total as
   "CPU (whole solve)" on its own line or after the wall times, not inside the "Phase 2"
   line; update SPEC_ADFGVX §11.2 (summary) and the tests that read the summary.
D3 (AUD3-14) src/adfgvx/cli.py `resolve_key` uses `keys.parse_keyword` instead of
   repeating it (check that the behaviour, warnings included, is identical; test_cli
   stays green); the docstring of `reading_order` in src/common/transposition.py says
   "for tests and messages" instead of "(-v output)". Do not add output.

E. README runtimes (AUD3-15)

E1 After all other items, measure on this machine `pytest -m "not slow"`,
   `pytest -m slow tests/adfgvx` and the whole `pytest` (wall time, counts). Put the
   Opgave 3 figures into the "Test" section of "Opgave 3 (ADFGVX)", label the rows of §6
   "Expected runtime" as Opgave 2 (measured 2026-11-30), and add the whole-suite figure
   with its date. The audit measured 658 passed in 705.9 s at 2dd556d; use your own
   numbers.
</work>

<done_when>
1) Every item of <work> is done, or stopped with a question that names the missing
   decision.
2) The 42 kernel bodies are byte-identical to HEAD (script result in the answer).
3) `ruff check .` clean; the whole `pytest` green (or only C1 failing, reported as
   such); `python -m src.adfgvx check assignment/03-OPGAVE-adfgvx.txt --result
   results/adfgvx-solve-20240228` and `python -m src.playfair check
   assignment/02-OPGAVE-playfair.txt --result results/playfair-solve-Q-20240228` exit 0.
4) No key, square or plaintext of Opgave 2 or 3 in any file you wrote or changed.
5) Nothing committed.
</done_when>

<output_format>
Write prompts/12_adfgvx_audit_fixes_answer.md (English):
(1) one line per item of <work>: done / stopped and why, files changed;
(2) the SPEC_ADFGVX, ASSUMPTIONS and DECISIONS edits (place → old → new);
(3) the results of the checks of <done_when> 2–3, the no-numpy run of B1, and the S06
    margin of C2;
(4) the runtimes of E1;
(5) every point where you had to interpret;
(6) the findings left to the student, with file:line and what each one says, without
    code: AUD3-5 and AUD3-16 (comments in the K41 body: the numpy scorer is an
    equivalent of K39 ∘ K26), AUD3-10 (error messages of K22, K26, K36, K42), AUD3-20 (the
    result folder adfgvx-20261202-180254); and for the report AUD3-1, AUD3-17, AUD3-18,
    AUD3-19 and the open points 3–6 of prompts/10_adfgvx_verification_answer.md.
In your reply: a short summary and every item that was stopped or failed.
</output_format>
