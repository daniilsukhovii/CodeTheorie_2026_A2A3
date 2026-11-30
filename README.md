# CodeTheorie 2026–2027 — Opgave 2 (Playfair)

Programming assignment of the course Codetheorie (University of Antwerp). This
repository solves **Opgave 2**: a ciphertext-only attack on a Playfair cipher (5 × 5
square, I = J) by simulated annealing with 4-gram language scores for six languages
(nl, en, de, fr, es, it). The shared package `src/common/` is meant to be reused
for Opgaven 1, 3 and 4.

Documents: `docs/SPEC.md` (specification), `dev_notes/ASSUMPTIONS.md` (student decisions),
`dev_notes/TRAPCASES.md` (trap cases), `docs/PLAYFAIR_MODEL.md` (the cipher),
`docs/LANGUAGE_DATA.md` (the language data), `dev_notes/DECISIONS.md`, `dev_notes/PLAN.md`,
`AI_USAGE.md` (where AI generated code).

> **Status (2026-11-30).** All 20 student kernels (functions marked `# STUDENT KERNEL`,
> list in `docs/SPEC.md` §1) are written by the student. The program works: `encrypt`,
> `decrypt`, `check` and `solve` run as described below, and Opgave 2 is solved (see
> "Result of Opgave 2"). Where AI generated code (infrastructure, tests, documentation)
> is recorded in `AI_USAGE.md`.

## Result of Opgave 2

The result is the folder `results/playfair-solve-Q-20240228/` (`results/` is git-ignored;
the folder is kept on the development machine). It was produced by

```bash
python -m src.playfair solve assignment/02-OPGAVE-playfair.txt --seed 20240228 \
    --filler Q --out results/playfair-solve-Q-20240228
```

(seed 20240228, default mode, `--filler Q` because Opgave 2 uses Q as its filler,
DECISIONS S02–S03). Language found: `en`. Verify the folder (re-encryption of
`plaintext.txt` with `key_found` gives the ciphertext back) with

```bash
python -m src.playfair check assignment/02-OPGAVE-playfair.txt --result results/playfair-solve-Q-20240228
```

## 1. Install (Python 3.14, standard library only)

```bash
python3.14 -m venv .venv
source .venv/bin/activate
pip install pytest ruff          # development tools only; the program needs no packages
```

Nothing has to be installed to run the program: run it from the repository root with
`python -m src.playfair …` (normal use). `pip install -e .` is optional; it installs a
top-level package named `src` (this project's import name) and a `playfair` command, so
use it only in a dedicated virtual environment, where no other project installs a
package named `src`.

## 2. Fetch the language data (once)

```bash
python src/scripts/fetch_language_data.py
```

This needs `git`. It makes a sparse clone of
[CrypTool 2](https://github.com/CrypToolProject/CrypTool-2) (folder
`LanguageStatistics`, Apache-2.0), copies `{nl,en,de,fr,es,it}-{1..5}gram-nocs.gz` into
`data/ct2/` (git-ignored), validates them, writes `data/ct2/SOURCE.json` and prints the
commit hash (cite it in the report). Running it again does nothing if the files are intact
(`--force` downloads again). The test fixtures in `tests/fixtures/` are committed; they
were built once with `python src/scripts/make_fixtures.py` (sources: `tests/fixtures/SOURCES.md`).

## 3. Run

```bash
# encrypt / decrypt with a keyword or a 25-letter key
python -m src.playfair encrypt --keyword PALMERSTON LORDGRANVILLESDINNERPARTY
python -m src.playfair decrypt --keyword PALMERSTON --clean MTTBBNESWHTLMPTCUSGNBRPSOX
python -m src.playfair encrypt --key PALMERSTONBCDFGHIKQUVWXYZ -i plain.txt -o cipher.txt
python -m src.playfair encrypt --keyword PALMERSTON --filler Q BALLOON   # → CPMKMTNR
python -m src.playfair decrypt --keyword PALMERSTON --clean --filler Q CPMKMTNR

# facts of a ciphertext; optional re-encryption check of a result
python -m src.playfair check assignment/02-OPGAVE-playfair.txt
python -m src.playfair check assignment/02-OPGAVE-playfair.txt --result results/playfair-…

# the attack (all six languages, up to 60 runs in total, all CPUs)
python -m src.playfair solve assignment/02-OPGAVE-playfair.txt --seed 12345
python -m src.playfair solve FILE --exhaustive     # solved languages stop, others continue
python -m src.playfair solve assignment/02-OPGAVE-playfair.txt --filler Q   # Opgave 2
python -m src.playfair solve --help                # all options and defaults
```

Plaintext input: letters and whitespace only (accents, punctuation and digits are an
error, `dev_notes/TRAPCASES.md` D5). Ciphertext input: J is replaced by I and an odd last letter is
dropped, with a warning (A3).

`--filler LETTER` (`encrypt`, `decrypt`, `solve`; default `X`, the course model): the
letter Playfair inserts between two equal letters of a pair and as padding at an odd
end. When the filler itself would be doubled, the alternative filler is used (Q for
filler X, X for any other filler). `encrypt` uses it to prepare the plaintext;
`decrypt --clean` and `solve` use it for the heuristic clean-up, which removes the
filler but never the alternative filler. The search does not depend on it. Opgave 2
uses Q as its filler (DECISIONS S02–S03), so solve it with `--filler Q`. Any value
other than one letter A–Z except J (case-insensitive) is a usage error (exit 2).

`solve` prints one progress line per run on stderr and a summary on stdout (all languages
with score and the start of their plaintext, best language, canonical key, keyword
candidate, re-encryption check, heuristic clean-up, alternatives). It writes
`key.json`, `plaintext.txt`, `plaintext_clean.txt` and `runs.csv` to
`results/playfair-<timestamp>/` (or `--out DIR`). Defaults (SPEC §7.5): threshold
−11.5 nats per 4-gram, tie margin 0.05, temperature 46 → 0.46 in 100 steps of 3 000
iterations, 600 scored letters, 60 runs in total. Without `--seed` a seed is generated
and printed; with the same seed the results are identical for every `--workers` value.

Exit codes: 0 success / solved, 1 not solved or re-encryption mismatch, 2 usage error,
3 invalid input, 4 language data missing or invalid, 5 student kernel not implemented,
10 internal error (`--debug` prints the traceback), 130 interrupted.

## 4. Test

```bash
pytest -m "not kernel"            # infrastructure only — green before any kernel exists
pytest -m "kernel and not slow"   # kernel tests (golden vectors, properties, trap cases)
pytest -m slow                    # synthetic end-to-end solves (long, see §6)
pytest                            # everything
ruff check .
```

Markers: `kernel` (needs a student kernel), `slow` (runs a search), `data` (needs
`data/ct2/`, skipped with a hint when it is missing). Kernel tests name the SPEC section
they check; trap-case tests cite `[S D#]` of `dev_notes/TRAPCASES.md`. A recommended order for
writing the kernels is the order K01 → K20 of SPEC.md §1 (`src/kernels.py`).

## 5. Benchmark

```bash
python -m src.benchmarks.bench_playfair --quick        # ≈ 1 min, extrapolates the full run
python -m src.benchmarks.bench_playfair --workers 12   # includes one full 300 000-iteration run
```

It measures decryption, scoring and mutation speed, search iterations per second, the time
of one run, the slowdown under parallel load, and projects the best and worst full-solve
time against the 20-minute target (SPEC §12.3–12.4). It uses a synthetic ciphertext, never
the Opgave 2 file. Results: table on stdout and `src/benchmarks/results/bench-<timestamp>.json`.

## 6. Expected runtime

Measured on the development machine (12 logical CPUs, Python 3.14). The `results/`
folders cited here are git-ignored and therefore not in the repository. The reference of
the planning prototype (one run ≈ 115 s in one process, PLAYFAIR_MODEL.md §8, SPEC §12.2)
is no longer representative; run the benchmark (§5) on another machine.

| What | Runs | Wall time | Source |
|---|---|---|---|
| one run (300 000 iterations), one process | 1 | ≈ 45 s (44.6 s) | benchmark 2026-11-30, `--workers 12` |
| one run under full load, 12 workers | 1 | ≈ 105–112 s (mean per folder; single runs 55–122 s) | the six result folders of 2026-11-29 |
| `solve`, best case (solved in round 0) | 6 | ≈ 110 s (108.5 s, 109.9 s) | `results/playfair-solve-Q/`, `results/playfair-solve-X/` |
| `solve`, worst case (never solved, or `--exhaustive` up to the cap) | 60 | ≈ 10.5 min (625.6 s, 639.8 s; target ≤ 20 min) | `results/playfair-exhaustive-20240228/`, `results/playfair-exhaustive/` |
| `pytest -m "not slow"` | — | ≈ 25 s (284 tests) | 2026-11-30 |
| `pytest -m slow` | 6 synthetic solves + one `solve` (6 languages) | ≈ 6.3 min (378 s; one run per language ≈ 41–46 s, the CLI solve 117 s) | 2026-11-30 |

With 12 workers the speculative execution (SPEC §8.4) runs round 1 alongside round 0, so
the Opgave 2 result (12 runs, solved in round 1) took 113.8 s.
