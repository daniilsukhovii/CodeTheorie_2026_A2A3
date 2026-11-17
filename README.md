# CodeTheorie 2026–2027 — Opgave 2 (Playfair)

Programming assignment of the course Codetheorie (University of Antwerp). This
repository solves **Opgave 2**: a ciphertext-only attack on a Playfair cipher (5 × 5
square, I = J) by simulated annealing with 4-gram language scores for six languages
(nl, en, de, fr, es, it). The shared package `codetheorie/common/` is meant to be reused
for Opgaven 1, 3 and 4.

Documents: `SPEC.md` (specification), `ASSUMPTIONS.md` (student decisions),
`docs/PLAYFAIR_MODEL.md` (the cipher), `docs/LANGUAGE_DATA.md` (the language data),
`DECISIONS.md`, `AI_USAGE.md` (where AI generated code).

> **Status.** The infrastructure, the tests and the stubs of the 20 student kernels exist.
> Until the student has written the kernels (functions marked `# STUDENT KERNEL`, list
> in SPEC.md §1), `encrypt`, `decrypt` and `solve` stop with exit code 5 and name the
> first missing kernel.

## 1. Install (Python 3.14, standard library only)

```bash
python3.14 -m venv .venv
source .venv/bin/activate
pip install pytest ruff          # development tools only; the program needs no packages
```

Nothing has to be installed to run the program: run it from the repository root with
`python -m codetheorie.playfair …`. (Optional: `pip install -e .` adds a `playfair`
command.)

## 2. Fetch the language data (once)

```bash
python scripts/fetch_language_data.py
```

This needs `git`. It makes a sparse clone of
[CrypTool 2](https://github.com/CrypToolProject/CrypTool-2) (folder
`LanguageStatistics`, Apache-2.0), copies `{nl,en,de,fr,es,it}-{1..5}gram-nocs.gz` into
`data/ct2/` (git-ignored), validates them, writes `data/ct2/SOURCE.json` and prints the
commit hash (cite it in the report). Running it again does nothing if the files are intact
(`--force` downloads again). The test fixtures in `tests/fixtures/` are committed; they
were built once with `python scripts/make_fixtures.py` (sources: `tests/fixtures/SOURCES.md`).

## 3. Run

```bash
# encrypt / decrypt with a keyword or a 25-letter key
python -m codetheorie.playfair encrypt --keyword PALMERSTON LORDGRANVILLESDINNERPARTY
python -m codetheorie.playfair decrypt --keyword PALMERSTON --clean MTTBBNESWHTLMPTCUSGNBRPSOX
python -m codetheorie.playfair encrypt --key PALMERSTONBCDFGHIKQUVWXYZ -i plain.txt -o cipher.txt
python -m codetheorie.playfair encrypt --keyword PALMERSTON --filler Q BALLOON   # → CPMKMTNR
python -m codetheorie.playfair decrypt --keyword PALMERSTON --clean --filler Q CPMKMTNR

# facts of a ciphertext; optional re-encryption check of a result
python -m codetheorie.playfair check assignment/02-OPGAVE-playfair.txt
python -m codetheorie.playfair check assignment/02-OPGAVE-playfair.txt --result results/playfair-…

# the attack (all six languages, up to 60 runs in total, all CPUs)
python -m codetheorie.playfair solve assignment/02-OPGAVE-playfair.txt --seed 12345
python -m codetheorie.playfair solve FILE --exhaustive     # solved languages stop, others continue
python -m codetheorie.playfair solve assignment/02-OPGAVE-playfair.txt --filler Q   # Opgave 2
python -m codetheorie.playfair solve --help                # all options and defaults
```

Plaintext input: letters and whitespace only (accents, punctuation and digits are an
error, ASSUMPTIONS D5). Ciphertext input: J is replaced by I and an odd last letter is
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
they check; trap-case tests cite `[S D#]` of ASSUMPTIONS.md. A recommended order for
writing the kernels is the order K01 → K20 of SPEC.md §1 (`codetheorie/kernels.py`).

## 5. Benchmark

```bash
python -m benchmarks.bench_playfair --quick        # ≈ 1 min, extrapolates the full run
python -m benchmarks.bench_playfair --workers 12   # includes one full 300 000-iteration run
```

It measures decryption, scoring and mutation speed, search iterations per second, the time
of one run, the slowdown under parallel load, and projects the best and worst full-solve
time against the 20-minute target (SPEC §12.3–12.4). It uses a synthetic ciphertext, never
the Opgave 2 file. Results: table on stdout and `benchmarks/results/bench-<timestamp>.json`.

## 6. Expected runtime

Reference numbers of the planning prototype (PLAYFAIR_MODEL.md §8; your kernels may be
faster or slower — run the benchmark): one run of 300 000 iterations ≈ 115 s in one
process.

| What | Runs | Wall time with 12 workers |
|---|---|---|
| `solve`, best case (solved in round 0) | 6 | ≈ 2–4 min (one round) |
| `solve`, worst case (never solved, or `--exhaustive` up to the cap) | 60 | ≈ 5 × 238 s ≈ 20 min (measured ≈ 238 s per run with 12 workers; target ≤ 20 min) |
| `pytest -m "not kernel"` | — | ≈ 20 s |
| `pytest -m "kernel and not slow"` | — | ≈ 1 min |
| `pytest -m slow` | 6 × 1–3 runs + one `solve` | ≈ 15–40 min |
