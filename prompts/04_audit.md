<task>
Audit the whole repository against its own specification and rules. Report
findings only: do not change any file except the two named in <output_format>.
</task>

<context>
CodeTheorie (University of Antwerp) programming assignment 2026, Opgave 2
(Playfair, ciphertext-only attack by simulated annealing with 4-gram language
scores), built so that the shared package can be reused for Opgaven 1, 3 and 4.
Division of work (CLAUDE.md): the student wrote the bodies of the kernels K01–K20
(functions marked `# STUDENT KERNEL`); coding agents wrote everything else
(AI_USAGE.md). The submission will be graded on a runnable, commented program
with a README, a report of at most 2 pages that states where AI generated code,
and an oral discussion.

Repository layout (WDD-A1 template, applied on 2026-11-29): the package folder
`codetheorie/` was renamed to `src/` (import name `src`, run with
`python -m src.playfair …` from the repository root) and `benchmarks/` and
`scripts/` were moved into it (`src/benchmarks/`, `src/scripts/`). SPEC.md is in
`docs/`; ASSUMPTIONS.md, DECISIONS.md and PLAN.md are in `dev_notes/`; the trap
cases D1–D15 were moved from ASSUMPTIONS.md §D to `dev_notes/TRAPCASES.md` with
the same IDs (still cited as `[S D#]`); `dev_notes/OPENQ.md` and
`dev_notes/ACTIVEQUEUE.md` are empty templates (the open questions and their
answers stay in SPEC.md §15). The restructuring is commit 1003af6 ("WDD-A1
Template", 2026-11-29 17:17): one commit with the `git mv` renames and the path
edits together. The renames and edits were made by a coding agent at the
student's request (the student committed them); they include import and path
edits in code and tests, and path updates in the File column of AI_USAGE.md. Use
`git log --follow` to trace files across the renames; git records
`codetheorie/kernels.py`, `codetheorie/playfair/__main__.py`, ASSUMPTIONS.md and
DECISIONS.md as deleted and re-added, so read their earlier versions with
`git show 8934a12:<old path>`. The prompt files prompts/01–03 and
03_verification_answer.md predate the restructuring and use the old paths; treat
that as history, not as a defect.

The real ciphertext has been solved. The working tree holds six result folders
(git-ignored), all written on 2026-11-29 after commit 1003af6, all with 12 workers
and `max_runs` 60:

| Folder | Seed | Options | File time |
|---|---|---|---|
| results/playfair-solve-Q/ | generated (3173459339) | `--filler Q` | 17:25 |
| results/playfair-solve-X/ | generated (2533506381) | default filler X | 17:28 |
| results/playfair-exhaustive/ | generated (4199945761) | `--exhaustive --filler Q` | 17:40 |
| results/playfair-solve-X-20240228/ | `--seed 20240228` | default filler X | 17:48 |
| results/playfair-solve-Q-20240228/ | `--seed 20240228` | `--filler Q` | 17:56 |
| results/playfair-exhaustive-20240228/ | `--seed 20240228` | `--exhaustive --filler Q` | 18:13 |

Seed 20240228 is the seed of the first solve in DECISIONS S02. The three
same-seed folders let you check reproducibility without running `solve`: compare
their key.json and runs.csv with what SPEC.md says about seeds, the filler (the
search does not depend on it, S03) and round-based stopping (D11, §8.4).

None of the folder names is the default `playfair-<timestamp>`. The folder
results/playfair-20261117-211140/, cited in DECISIONS S04 and SPEC §12.3, is no
longer in the working tree. The latest kernel change is commit 8934a12 ("rolling
index", K08 `ngram_score` in `scoring.py`), made after S04's measurement.

You are a fresh session without the conversation history. Do not read
prompts/03_verification_answer.md (or any other *_answer.md) until your own
findings are written down; afterwards you may cross-reference it in a separate
section. Do NOT run `solve` on assignment/02-OPGAVE-playfair.txt (CLAUDE.md).
You may run `pytest -m "not slow"`, `ruff check .`, the CLI commands
`python -m src.playfair encrypt|decrypt|check`, git commands that only read
(log, show, diff, blame), and `pytest -m slow` if time allows.
</context>

<sources>
The whole repository: CLAUDE.md, dev_notes/ASSUMPTIONS.md,
dev_notes/TRAPCASES.md, docs/SPEC.md (body, §15 answers, "(change 02b)"),
dev_notes/DECISIONS.md, dev_notes/PLAN.md, dev_notes/OPENQ.md,
dev_notes/ACTIVEQUEUE.md, docs/PLAYFAIR_MODEL.md, docs/LANGUAGE_DATA.md,
README.md, src/README.md, tests/README.md, AI_USAGE.md, prompts/*, assignment/*,
all code (src/) and tests, pyproject.toml, .gitignore, results/,
data/ct2/SOURCE.json, and the git history. Judge against the sources of truth in
the order of CLAUDE.md; TRAPCASES.md stands where ASSUMPTIONS.md §D stood (source
[S]). Where two sources disagree, report the disagreement instead of deciding
which one is right.
</sources>

<done_when>
The audit covers at least:

1) correctness of every kernel K01–K20 against PLAYFAIR_MODEL.md and SPEC.md,
   including edge cases (odd length, J, doubled filler, the alternative filler,
   empty input, wrap-around, equivalent squares, schedule end points, acceptance
   at Δ = 0, best vs final state);
2) correctness of the infrastructure: CT2 loader (format, validation errors
   LD1–LD11, A–Z projection and renormalisation), ciphertext and plaintext
   validation, `--filler` handling, run planning and seeds, round-based and
   `--exhaustive` stopping, determinism independent of `--workers`, worker
   termination and Ctrl-C, alternatives and tie margin, canonical form, keyword
   verdict, output files and exit codes;
3) consistency of values and rules across ASSUMPTIONS.md, TRAPCASES.md,
   DECISIONS.md, SPEC.md, code, tests and README (threshold, tie margin, max_runs
   60 after S04, filler default and alternative, schedule, scored letters,
   mutation probabilities, runtime claims vs the `timing` of the six key.json
   files and their runs.csv), and whether
   the WDD-A1 restructuring lost or changed any content of the documents (compare
   dev_notes/* and docs/SPEC.md with their versions before the restructuring) or
   left stale paths in current files;
4) tests: does each test check what its docstring claims; are kernel-test
   expected values taken only from the sources allowed by CLAUDE.md; does any
   test or fake contain a second implementation of a kernel; which code paths
   have no test;
5) CLAUDE.md compliance: the kernel boundary (no agent-written kernel bodies;
   use the git history and AI_USAGE.md, and say clearly what the history can and
   cannot establish, e.g. for commits that mix agent and student work, and for
   commit 1003af6 that renamed the kernel files), completeness of
   AI_USAGE.md, English everywhere, data/ not committed, seeds always explicit;
6) code quality: `ruff check .` findings, type hints, comments sufficient for the
   "voldoende commentaar" requirement, dead code, misleading names or docstrings;
7) reproducibility from a clean clone: README steps (install, fetch data with
   `python src/scripts/fetch_language_data.py`, tests, run, benchmark with
   `python -m src.benchmarks.bench_playfair`) and the claimed runtimes;
8) readiness for submission: what the 2-page report needs (method, result,
   validation, AI usage, references — dev_notes/PLAN.md §11) and which of it is
   already available in the repository, and what is missing.

Each finding is numbered AUD-n and has: severity (critical / major / minor /
info), area, location (file:line or commit), evidence, why it matters, suggested
fix, and owner (student kernel / agent infrastructure / documentation).
</done_when>

<output_format>
Write prompts/04_audit_answer.md (English): a summary (number of findings per
severity), the findings ordered by severity, a list of things checked and found
correct, and finally the cross-reference with 03_verification_answer.md. Add one
row for that file to AI_USAGE.md (prompt: `prompts/04_audit.md`). Do not commit.
In your reply: the counts per severity and every critical and major finding in
one line each.
</output_format>
