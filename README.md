# CodeTheorie 2026–2027 — Opgave 2 (Playfair) and Opgave 3 (ADFGVX)

Programming assignment of the course Codetheorie (University of Antwerp). This
repository solves **Opgave 2**: a ciphertext-only attack on a Playfair cipher (5 × 5
square, I = J) by simulated annealing with 4-gram language scores for six languages
(nl, en, de, fr, es, it). It also solves **Opgave 3** (ADFGVX, `src/adfgvx/`; see the
section "Opgave 3 (ADFGVX)" at the end). The shared package `src/common/` is used by both.

Documents: `docs/SPEC.md` (specification), `dev_notes/ASSUMPTIONS.md` (student decisions),
`dev_notes/TRAPCASES.md` (trap cases), `docs/PLAYFAIR_MODEL.md` (the cipher),
`docs/LANGUAGE_DATA.md` (the language data), `dev_notes/DECISIONS.md`, `AI_USAGE.md` (where AI
generated code). The result folders of both Opgaven are in `report/` (see the sections "Result of
Opgave 2" and "Result of Opgave 3").

> **Status (2026-11-30).** All 20 student kernels (functions marked `# STUDENT KERNEL`,
> list in `docs/SPEC.md` §1) are written by the student. The program works: `encrypt`,
> `decrypt`, `check` and `solve` run as described below, and Opgave 2 is solved (see
> "Result of Opgave 2"). Where AI generated code (infrastructure, tests, documentation)
> is recorded in `AI_USAGE.md`.

## Result of Opgave 2

The result is the folder `report/playfair-solve-Q-20240228/` (a copy of the output folder;
`results/`, the default output folder, is git-ignored). It was produced by

```bash
python -m src.playfair solve assignment/02-OPGAVE-playfair.txt --seed 20240228 \
    --filler Q --out results/playfair-solve-Q-20240228
```

(seed 20240228, default mode, `--filler Q` because Opgave 2 uses Q as its filler,
DECISIONS S02–S03). Language found: `en`. Verify the folder (re-encryption of
`plaintext.txt` with `key_found` gives the ciphertext back) with

```bash
python -m src.playfair check assignment/02-OPGAVE-playfair.txt --result report/playfair-solve-Q-20240228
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

Measured on the development machine (12 logical CPUs, Python 3.14). The result folders
cited here are in `report/` (copies of the git-ignored `results/` folders). The reference of
the planning prototype (one run ≈ 115 s in one process, PLAYFAIR_MODEL.md §8, SPEC §12.2)
is no longer representative; run the benchmark (§5) on another machine.

| What | Runs | Wall time | Source |
|---|---|---|---|
| one run (300 000 iterations), one process | 1 | ≈ 45 s (44.6 s) | benchmark 2026-11-30, `--workers 12` |
| one run under full load, 12 workers | 1 | ≈ 105–112 s (mean per folder; single runs 55–122 s) | the six Playfair folders in `report/` (2026-11-29) |
| `solve`, best case (solved in round 0) | 6 | ≈ 110 s (108.5 s, 109.9 s) | `report/playfair-solve-Q/`, `report/playfair-solve-X/` |
| `solve`, worst case (never solved, or `--exhaustive` up to the cap) | 60 | ≈ 10.5 min (625.6 s, 639.8 s; target ≤ 20 min) | `report/playfair-exhaustive-20240228/`, `report/playfair-exhaustive/` |
| `pytest -m "not slow"` (Opgave 2 only, measured 2026-11-30) | — | ≈ 25 s (284 tests) | 2026-11-30 |
| `pytest -m slow` (Opgave 2 only, measured 2026-11-30) | 6 synthetic solves + one `solve` (6 languages) | ≈ 6.3 min (378 s; one run per language ≈ 41–46 s, the CLI solve 117 s) | 2026-11-30 |
| `pytest` (whole suite, Opgaven 2 and 3) | — | ≈ 11.6 min (696 s; 677 passed) | 2026-12-02 |

With 12 workers the speculative execution (SPEC §8.4) runs round 1 alongside round 0, so
the Opgave 2 result (12 runs, solved in round 1) took 113.8 s.

## Opgave 3 (ADFGVX)

A ciphertext-only attack on an ADFGVX cipher (6 × 6 Polybius square of A–Z and 0–9,
followed by a single columnar transposition with a key of length ≤ 10) in two phases:
phase 1 finds the column order with a statistic that does not depend on the square (IoC of
the digrams + IoC of consecutive digram pairs, greedy hill climbing with restarts); phase 2
finds the square per language by simulated annealing with 4-gram scores. Documents:
`docs/SPEC_ADFGVX.md` (specification), `docs/ADFGVX_MODEL.md` (the cipher),
`dev_notes/ASSUMPTIONS.md` XA1–XC5, `dev_notes/TRAPCASES.md` XD1–XD15,
`dev_notes/DECISIONS.md` D15–D39 and S05–S06.

> **Status (2026-12-02).** All 22 student kernels K21–K42 (functions marked
> `# STUDENT KERNEL`, list in `docs/SPEC_ADFGVX.md` §1) are written by the student. The
> program works: `encrypt`, `decrypt`, `check`, `morse` and `solve` run as described below,
> and Opgave 3 is solved (see "Result of Opgave 3"). Where AI generated code
> (infrastructure, tests, documentation) is recorded in `AI_USAGE.md`.

### Result of Opgave 3

The result is the folder `report/adfgvx-solve-20240228/` (a copy of the output folder;
`results/`, the default output folder, is git-ignored). It was produced by

```bash
python -m src.adfgvx solve assignment/03-OPGAVE-adfgvx.txt --seed 20240228 \
    --out results/adfgvx-solve-20240228
```

(seed 20240228 as for Opgave 2, all defaults). Language found: `fr`, solved in round 0
(average −9.07 nats per 4-gram position). Transposition key: L = 7, positions
`2 4 1 6 5 3 7` (as a keyword of A, B, C, …: `BDAFECG`). The plaintext (1 733 symbols, no
digits) is the "Appel du 18 juin" of Charles de Gaulle (1940). Only 24 of the 36 digrams
occur in the ciphertext (the text uses 24 letters: no K, no W, no digit), so the square is
determined on those 24 cells only; the other 12 cells (marked `?`) can hold K, W and 0–9 in
any order without changing the ciphertext. Verify the folder (re-encryption of
`plaintext.txt` with the key found gives the ciphertext back) with

```bash
python -m src.adfgvx check assignment/03-OPGAVE-adfgvx.txt --result report/adfgvx-solve-20240228
```

### Install

```bash
pip install .[adfgvx]       # numpy (solve: phase 2, kernel K41) and wordninja (--split-words)
# or, without installing the project: pip install numpy wordninja
```

numpy is needed only by `solve` and the benchmark (the phase-2 kernel K41 uses it; the
phase-1 kernels K27–K29 may use it and today do not; decision S08); `encrypt`, `decrypt`,
`check` and `morse` run on the standard library. `solve` without numpy stops at once with exit 2
(`Error: solve needs the package numpy (pip install .[adfgvx])`). The language data are the
same as for Opgave 2 (§2 above; 1-grams and 4-grams are used).

### Run

```bash
SQ=KZWR1F9B6CL5Q7JPGXEVY3AN8ODH02U4ISTM      # the square of the course notes, Ex. 1.8
python -m src.adfgvx encrypt --square $SQ --keyword DEUTSCH PRODUCTCIPHERS
python -m src.adfgvx encrypt --square $SQ --order "2 3 7 6 5 1 4" -v "Attack at 1200!"
python -m src.adfgvx decrypt --square $SQ --keyword DEUTSCH DXGXFFDGGXGGVVVGVGFGGDFAAAXA
python -m src.adfgvx decrypt --square $SQ --keyword A "-.. -..- --. -..-"   # Morse input

python -m src.adfgvx check assignment/03-OPGAVE-adfgvx.txt              # facts, no key needed
python -m src.adfgvx check assignment/03-OPGAVE-adfgvx.txt --result results/adfgvx-…
python -m src.adfgvx morse -i assignment/03-OPGAVE-adfgvx.txt           # Morse → letters
python -m src.adfgvx morse DXGX                                         # letters → Morse

python -m src.adfgvx solve assignment/03-OPGAVE-adfgvx.txt --seed 12345
python -m src.adfgvx solve FILE --split-words      # also plaintext_words.txt (heuristic)
python -m src.adfgvx solve --help                  # all options and defaults
```

Input rules (SPEC_ADFGVX §10): a ciphertext is Morse if it consists only of `.`, `-`, `/`
and whitespace, otherwise ADFGVX letters. Morse with `/` separates codes only at `/`
(whitespace inside is removed with a warning, leading/trailing whitespace and a final `/`
are silent, `//` or a leading `/` give a warning); Morse without any `/` is separated by
whitespace. In ADFGVX letters, leading and trailing whitespace (such as the final newline of
a file written by `encrypt -o` or `morse -o`) is removed silently and whitespace between the
letters with a warning (decision S08). An unknown Morse code, a letter other than A D F G V X, or an odd number of
letters is an error (exit 3). Plaintext: letters, digits, whitespace and punctuation
(removed silently); keyword: 1–10 letters (lower case and inner spaces accepted with a
warning); `--order`: a permutation of 1..L; `--square`: repaired with a warning when a
symbol is missing or repeated. A Morse TEXT argument may start with `-` (it is passed on as
the text; `--` before it also works).

`solve` defaults (SPEC_ADFGVX §4.1): key lengths 1–10, 60 restarts each (600 climbs), λ = 1,
the best order of the 2 best key lengths goes to phase 2, rounds of 2 × 6 = 12 runs, at most
60 runs (5 rounds), temperature 20 → 0.2 in 100 steps of 600 iterations, digit penalty −60
nats per digit (`--digit-penalty`, ≤ 0; constant within a run, it separates the runs of
different candidates, decision S06),
"solved" at ≥ −10.5 nats per 4-gram position. Digits (decision S05, ASSUMPTIONS.md XA8 (b)):
the 26 most frequent symbols of the text are always letters, so a text with at most 26
different symbols is decrypted without digits, and a text with n > 26 different symbols gets
exactly n − 26 digit symbols, the rarest ones. It writes `key.json`,
`plaintext.txt`, `runs.csv`, `phase1.csv` (and `plaintext_words.txt` only with
`--split-words`) to `results/adfgvx-<timestamp>/` (or `--out DIR`) and prints a summary: all
key lengths of phase 1, every language with its score, the transposition key as positions
and as a keyword made of A, B, C, …, the square (cells marked `*` hold a digit whose value
cannot be identified, `?` a digram that does not occur in the ciphertext), the re-encryption
check and the plaintext as decrypted. With the same seed the results are identical for every
`--workers` value. Exit codes as for Opgave 2 (§3 above).

Ambiguities that are reported as found, not resolved (ASSUMPTIONS.md XB7, SPEC_ADFGVX §5.8,
§9.8): for an even key length every key `(s, p)` has an **equivalent key** `(sᵀ, p′)` (the
square transposed and the two columns of every pair swapped) that gives the same ciphertext
and plaintext, so `solve` may report either one; an order with the same phase-1 score may
give the plaintext **rotated by one symbol** (docs/ADFGVX_MODEL.md §8); and the values of the
digits are not identifiable from the score (a true digit among the 26 most frequent symbols
is shown as a letter, decision S05).

### Test

```bash
pytest -m "not kernel"                     # infrastructure only
pytest -m "kernel and not slow" tests/adfgvx tests/common/test_transposition.py tests/common/test_order_search.py
pytest -m "kernel and slow" tests/adfgvx   # synthetic phase-1 and end-to-end solves (long)
ruff check .
```

Measured on the development machine (12 logical CPUs, Python 3.14), 2026-12-02:
`pytest -m "not slow"` (both Opgaven) ≈ 31 s (638 passed); `pytest -m slow tests/adfgvx`
≈ 5.3 min (318 s, 32 passed: the synthetic phase-1 and end-to-end solves and the K41 tests); the
whole `pytest` ≈ 11.6 min (696 s, 677 passed; see §6).

Kernel tests name the SPEC_ADFGVX section they check; trap-case tests cite `[S XD#]`. Tests
that call K41 or run `solve` with the real kernels are skipped without numpy
(`pytest.importorskip`); the phase-1 tests (K27–K29) run without numpy.

Where the kernels are (SPEC_ADFGVX §1; `src/kernels.py`, `ADFGVX_KERNELS`): K21–K24
`src/common/transposition.py`, K25–K26 `src/adfgvx/square.py`, K27–K29
`src/adfgvx/phase1.py`, K30–K35 `src/common/order_search.py`, K36–K42
`src/adfgvx/phase2.py` (K42 is used by K37 and K41, decision S05). Each kernel's docstring
holds the contract, invariants, pseudocode, hints and references.

### Benchmark

```bash
python -m src.benchmarks.bench_adfgvx --quick         # extrapolates the full phase-2 run
python -m src.benchmarks.bench_adfgvx --workers 12    # includes one full 60 000-iteration run
```

It measures `untranspose` and the phase-1 statistic per second, one climb for L = 6–10,
decoding + scoring and the mutation per second, phase-2 iterations per second, the time of
one phase-2 run, the slowdown under parallel load, and projects phase 1 and the best and
worst full-solve time against the 20-minute target (SPEC_ADFGVX §13). It uses a synthetic
ciphertext (L = 10), never the Opgave 3 file. Results: table on stdout and
`src/benchmarks/results/bench-adfgvx-<timestamp>.json`.

### Expected runtime

Measured on the development machine (12 logical CPUs, Python 3.14), from the `timing` of
the result's `key.json`:

| What | Runs | Wall time | Source |
|---|---|---|---|
| `solve` of Opgave 3, best case (solved in round 0) | 600 climbs + 12 | ≈ 14 s (13.9 s: phase 1 6.2 s, phase 2 6.7 s; one run ≈ 3.6 s) | `report/adfgvx-solve-20240228/` |
| the same with `--workers 3` | 600 climbs + 12 | ≈ 20 s (20.1 s: phase 1 11.7 s, phase 2 7.3 s; one run ≈ 1.5 s) | `report/adfgvx-repro/` |

The worst case (no run solved: 5 rounds, 60 runs) is not measured; with the measured round
time it is ≈ 6.2 s + 5 × 6.7 s ≈ 40 s at 12 workers (≈ 48 s at 3 workers), far below the 20-minute target. The
planning prototype (docs/ADFGVX_MODEL.md §8, SPEC_ADFGVX §13.3) was slower (one phase-2
run ≈ 12–25 s). For other machines run the benchmark above.
