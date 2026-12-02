<task>
Audit Opgave 3 and the shared package against their own specification and rules.
Report findings only: do not change any file except the two named in
<output_format>.
</task>

<context>
CodeTheorie (University of Antwerp) programming assignment 2026. The student works
alone on two Opgaven in this repository: Opgave 2 (Playfair, finished and audited
before, prompts/04–05) and Opgave 3 (ADFGVX, `src/adfgvx/`, plus the shared modules
`src/common/transposition.py` and `src/common/order_search.py`). This audit is about
Opgave 3 and every change made to `src/common/` and the shared tests for it.
Division of work (CLAUDE.md): the student wrote the bodies of the kernels K21–K42
(functions marked `# STUDENT KERNEL`); coding agents wrote everything else
(AI_USAGE.md, including two rows for a claude.ai chat session without a prompt
file). The submission is graded on a runnable, commented program with a README, a
report of at most 2 pages that states where AI generated code, and an oral
discussion.

History of Opgave 3: SPEC by prompts/06 and 06b; infrastructure and stubs by
prompt 07 (commit of 2026-12-01); kernels by the student; prompt 08 (test fix);
decision S05 and prompt 09 (letter digrams K42, digit penalty default 0); decision
S06 (digit penalty −60 again, after three end-to-end failures caused by P = 0). The
real ciphertext has been solved: results/adfgvx-solve-20240228/ and, with
`--workers 3`, results/adfgvx-repro/ (git-ignored). If
prompts/10_adfgvx_verification_answer.md exists, do not read it until your own
findings are written down; afterwards cross-reference it in a separate section.

You are a fresh session without the conversation history. Do NOT run `solve` on
assignment/03-OPGAVE-adfgvx.txt (CLAUDE.md). You may run `pytest` (all markers;
`-m slow` if time allows), `ruff check .`, the CLI commands
`python -m src.adfgvx encrypt|decrypt|check|morse` and `python -m src.playfair
encrypt|decrypt|check`, the benchmark on its synthetic input, and git commands that
only read (log, show, diff, blame). The project needs Python 3.14 (pyproject.toml);
report test failures that come from an older interpreter separately.
</context>

<sources>
The whole repository: CLAUDE.md, dev_notes/ASSUMPTIONS.md (XA–XC),
dev_notes/TRAPCASES.md (XD), docs/SPEC_ADFGVX.md (body, §16 answers, places tagged
with decisions), dev_notes/DECISIONS.md (D15–D39, S05, S06), dev_notes/PLAN.md,
docs/ADFGVX_MODEL.md, docs/LANGUAGE_DATA.md, docs/SPEC.md (shared package),
README.md, AI_USAGE.md, prompts/*, assignment/*, all code (src/) and tests,
pyproject.toml, .gitignore, results/, data/ct2/SOURCE.json, and the git history.
Judge against the sources of truth in the order of CLAUDE.md. Where two sources
disagree, report the disagreement instead of deciding which one is right.
</sources>

<done_when>
The audit covers at least:

1) correctness of every kernel K21–K42 against ADFGVX_MODEL.md and
   SPEC_ADFGVX.md, including edge cases (N < L, N a multiple of L, N mod L = L − 1,
   L = 1, equal keyword letters, odd length, empty input, digits, the even-L
   equivalent key, ties in K38/K42, the K37 rejection rule and its uniformity,
   best vs final state of K41, the denominator of K40);
2) correctness of the infrastructure: Morse and letter input (XA3, XA4, XD9–XD12),
   validation of keyword, order and square, phase-1 planning, seeds and candidate
   selection, phase-2 rounds and stopping, determinism independent of `--workers`,
   worker failures and Ctrl-C, the "solved" rule and the language order, the
   re-encryption check, undetermined cells (`?`, `*`), output files and exit codes,
   the preflight;
3) consistency of values and rules across ASSUMPTIONS.md, TRAPCASES.md,
   DECISIONS.md, SPEC_ADFGVX.md, code, tests and README: threshold, candidates,
   restarts, max_runs, schedule, digit rule and digit penalty after S05 and S06
   (look for every remaining "P = 0" or "default 0"), key lengths, runtime claims
   vs the `timing` of the result folders;
4) tests: does each test check what its docstring claims; are kernel-test expected
   values taken only from the sources allowed by CLAUDE.md; does any test or fake
   contain a second implementation of a kernel; which code paths have no test; is
   the end-to-end test strong enough to catch a wrong candidate that is reported as
   solved (the failure behind S06);
5) CLAUDE.md compliance: the kernel boundary (no agent-written kernel bodies; use
   the git history and AI_USAGE.md, and say what the history can and cannot
   establish), completeness of AI_USAGE.md for Opgave 3, English everywhere, data/
   not committed, seeds always explicit, the Opgave 2 behaviour unchanged (all
   Playfair tests green; compare `src/common/` before and after Opgave 3 with
   `git diff`);
6) code quality: `ruff check .`, type hints, comments sufficient for the
   "voldoende commentaar" requirement, dead code, misleading names or docstrings
   (including docstrings of kernels that still describe a superseded decision);
7) reproducibility from a clean clone: README steps for Opgave 3 (install with the
   `adfgvx` extra, fetch data, tests, run, `check --result`, benchmark) and the
   claimed runtimes;
8) readiness for submission: what the 2-page report of Opgave 3 needs
   (dev_notes/PLAN.md §10: model, attack, result, validation, AI usage,
   references), which of it is already in the repository, and what is missing.

Each finding is numbered AUD3-n and has: severity (critical / major / minor /
info), area, location (file:line or commit), evidence, why it matters, suggested
fix, and owner (student kernel / agent infrastructure / documentation).
</done_when>

<output_format>
Write prompts/11_adfgvx_audit_answer.md (English): a summary (number of findings
per severity), the findings ordered by severity, a list of things checked and found
correct, and finally the cross-reference with 10_adfgvx_verification_answer.md (if
it exists). Add one row for that file to AI_USAGE.md (prompt:
`prompts/11_adfgvx_audit.md`). Do not commit. In your reply: the counts per severity
and every critical and major finding in one line each.
</output_format>
