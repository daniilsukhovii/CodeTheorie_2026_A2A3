I've built all the Opgave 3 infrastructure from `docs/SPEC_ADFGVX.md`, plus the 21 kernel stubs (K21–K41) and the tests. Nothing is committed. Your kernels are not written, so `encrypt`, `decrypt` and `solve` currently stop with exit 5, naming the first missing kernel. `check` and `morse` already work.

Before starting I confirmed that XA4 in `dev_notes/ASSUMPTIONS.md` records answer QX16 (it also already had the E2 note).

Checks against your done-when list:
- **Opgave 2:** `python -m src.playfair check` prints byte-identical output before and after. No existing module in `src/common/` was edited; the only existing test file changed is `tests/test_guard.py`.
- **Opgave 3 file:** `check` on `assignment/03-OPGAVE-adfgvx.txt` prints the facts of ADFGVX_MODEL §7 with no warning. Converting it with `morse` to letters and back gives the file content exactly. I ran nothing key-dependent on it.
- **numpy:** no module imports numpy or wordninja at module level. With numpy blocked in a subprocess, `check`, `morse`, `encrypt` and `decrypt` succeed (tested with fake kernels), and `solve` exits 2 before reading the ciphertext. The variant with your real kernels is a kernel test.
- **`--workers`:** with fake kernels, the results for a seed are identical for 1, 3 and 12 workers.

## 1. The E2 edit of `docs/SPEC_ADFGVX.md`

The SPEC has no other edits.

**§10.2, slash mode step 1**
- Old: "Trailing whitespace after the final `/` is removed silently and not counted (clarification C2: …). All other whitespace (leading, inner, or trailing when the input does not end with `/` plus optional whitespace) is removed with one warning: …"
- New: "Leading and trailing whitespace of the input (before the first and after the last non-whitespace character) is removed silently and not counted, whether or not the input ends with `/` (decision E2, 2026-12-01; includes clarification C2: …). Whitespace between the first and the last non-whitespace character is removed with one warning: … (…; decision E2, 2026-12-01)."

**§10.2 examples (added)**
- ``-../-..-`` + `"\n"` → `DX`, no warning.
- `"  -../-..-/"` → `DX`, no warning.
- `-../ -..-` → `DX` plus a whitespace warning for the 1 inner whitespace character.

**§12.10 Morse tests**
- Old: "inner or leading whitespace → one whitespace warning with the count … trailing whitespace without a final `/` → whitespace warning"
- New: "inner whitespace → one whitespace warning with the count of the inner whitespace only; leading whitespace → silent (decision E2) … trailing whitespace without a final `/` (e.g. `-../-..-` + `"\n"`) → silent (decision E2)"

## 2. Points where I had to interpret the SPEC

1. **D35 in SPEC §14 still has the old wording** ("trailing whitespace after the final `/` is not counted"). I could not edit §14, so the D35 entry in `dev_notes/DECISIONS.md` carries a dated E2 note instead. E1 and E3 notes are on D20 and D34.
2. **Morse text that starts with `-`:** argparse would read `-.. -..-` as an option. `cli.morse_argv` moves such an argument behind `--`. Option names and negative numbers can never match it, and an explicit `--` still works.
3. **A letter ciphertext with a trailing newline gives a whitespace warning.** This follows §10.2 literally, as E2 asked (for example `decrypt -i file`, or piping one `morse` call into another).
4. **Wording I chose:**
   - Square repair: "removed repeats: none; appended: M" when one of the two lists is empty.
   - Keyword whitespace warning: names the final upper-case word, for example `DEUTSCH` for `deut sch`.
   - `check` facts: lines like `format: morse (slash mode)` and `N mod L (L = 1..10): …`.
5. **Preflight inputs that §9.10 leaves open:**
   - "`ADADFG…`" became `ADADFG` with order `(2, 1)`.
   - K30–K33 run on `(1, 2, 3, 4)` with arguments `(0,1)`, `(0,3)`, `(0)` and `(0,2)`.
   - K38 runs on `ADADFG`.
6. **Re-encryption check:** if your kernels raise `ValueError` on the plaintext, it counts as a mismatch at letter 1.
7. **CPU time:** `Phase1Run` has no CPU field in the SPEC. With more than 1 worker, `cpu_seconds` therefore counts each phase-1 climb's wall time as its CPU time.
8. **Order of parameter checks:** numeric flag checks run inside `solve()` after the ciphertext is read (§9.1 step 3). So a missing file plus a bad `--t0` gives exit 3. Checks done by argparse itself (`positive_int`, `--key-lengths`) still give exit 2 first.
9. **`key.json` and summary details:**
   - `runs.planned` is M.
   - `phase1.key_lengths[].rank` is the rank among the ranked key lengths; it is `null` for a key length whose climbs all failed.
   - Key lengths are listed ranked first, then the failed ones.
10. **Benchmark:** §13.4 asks to measure climbs only for L = 6–10. For the projected phase-1 time I bound L = 1–5 by the time of L = 6, and use the §13.3 formula R·Σt₁/W without a load factor.
11. **Test switch:** `cli.REQUIRE_NUMPY`, like `PREFLIGHT`, lets the fake-kernel CLI tests run without numpy.
12. **Fakes:** the ADFGVX fakes are in the new file `tests/adfgvx/fakes.py`; `tests/fakes.py` is unchanged.
13. **`morse` and odd lengths:** `validate_ciphertext` takes `require_even=False` for `morse`, so an odd number of letters is not an error there.

## 3. Kernels to write, in this order

| ID  | File                          | Function               |
| --- | ----------------------------- | ---------------------- |
| K21 | `src/common/transposition.py` | `keyword_positions`    |
| K22 | `src/common/transposition.py` | `column_lengths`       |
| K23 | `src/common/transposition.py` | `transpose`            |
| K24 | `src/common/transposition.py` | `untranspose`          |
| K25 | `src/adfgvx/square.py`        | `polybius_encode`      |
| K26 | `src/adfgvx/square.py`        | `polybius_decode`      |
| K27 | `src/adfgvx/phase1.py`        | `digram_ioc`           |
| K28 | `src/adfgvx/phase1.py`        | `digram_pair_ioc`      |
| K29 | `src/adfgvx/phase1.py`        | `transposition_score`  |
| K30 | `src/common/order_search.py`  | `swap_two_columns`     |
| K31 | `src/common/order_search.py`  | `move_one_column`      |
| K32 | `src/common/order_search.py`  | `swap_column_blocks`   |
| K33 | `src/common/order_search.py`  | `move_column_block`    |
| K34 | `src/common/order_search.py`  | `order_neighbours`     |
| K35 | `src/common/order_search.py`  | `climb_order`          |
| K36 | `src/adfgvx/phase2.py`        | `swap_symbols`         |
| K37 | `src/adfgvx/phase2.py`        | `mutate_substitution`  |
| K38 | `src/adfgvx/phase2.py`        | `frequency_rank_key`   |
| K39 | `src/adfgvx/phase2.py`        | `symbol_score`         |
| K40 | `src/adfgvx/phase2.py`        | `symbol_average_score` |
| K41 | `src/adfgvx/phase2.py`        | `search_substitution`  |

## 4. Test command outputs

- **`pytest -m "not kernel"`:** 357 passed, 269 deselected in 27.8 s.
- **`pytest -m kernel`:** 163 failed, 106 passed in 390 s.
  - All 106 Playfair and shared kernel tests pass, including the slow ones.
  - I parsed the JUnit report for the 163 failures: every one is `NotImplementedError: student kernel: …`; none fails any other way. The largest groups name `polybius_encode` (69) and `keyword_positions` (24).
- **Opgave 2 acceptance check** (`tests/common tests/playfair tests/test_guard.py`, not slow, new kernel tests excluded): 306 passed.
- **`tests/test_guard.py`:** 44 passed. It covers K01–K41; K01–K20 are unchanged, and for K21–K41 it requires an Invariants section and checks that the pseudocode does not parse as Python.
- **`ruff check .`:** All checks passed.
- **`python -m src.benchmarks.bench_adfgvx --quick`:** exits 5 at `polybius_encode` (K25), the first kernel it calls, as expected for now.

Also updated: `pyproject.toml` (`adfgvx` extra and console script), the Opgave 3 section of `README.md`, DECISIONS D15–D35 in the template format, and `AI_USAGE.md` (the E4 row for the SPEC plus one row per generated file).