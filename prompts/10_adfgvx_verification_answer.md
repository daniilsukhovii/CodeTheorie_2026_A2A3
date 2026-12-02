# Answer to `prompts/10_adfgvx_verification.md` — independent verification of the Opgave 3 result

Date: 2026-12-02. Reviewer: Claude (fresh session, Claude Code). Method: black box. No file
under `src/` or `tests/` was read, and `solve` was not run. Evidence comes from the CLI
(`encrypt`, `decrypt`, `check`, `morse`), the documents named in the prompt, the result
folders `results/adfgvx-solve-20240228/` (called **A** below) and `results/adfgvx-repro/`
(called **B**), and throw-away scripts in the session scratchpad. Those scripts only compare
files and JSON, count letters and digrams, and check permutations; they contain no cipher or
scorer. One web page (fr.wikipedia.org, "Appel du 18 Juin") was read for check 5.

## Summary

| # | Check | Verdict | Evidence (one line) |
|---|---|---|---|
| 1 | Inputs | **PASS** | sha256 `c8b6a620…285f` and CT2 commit `4c8f2bb2…7fef45` match. `check` prints 14 096 chars, 3 466 tokens and letters, 1 733 symbols, A 1196 D 650 F 621 G 192 V 423 X 384, mod 5 = 1, mod L `0 0 1 2 1 4 1 2 1 6`, and nothing key-dependent. |
| 2 | The key | **PASS** | Positions `2 4 1 6 5 3 7` are a permutation of 1…7. `--keyword BDAFECG` and `--order` give identical ciphertexts. The square is a permutation of the 36 symbols and its table rows equal the key. The 12 `unused_digrams` equal the digrams missing from the `encrypt -v` intermediate text. The 10 `digit_cells` equal the digit positions. |
| 3 | Black-box cipher checks | **PASS** (Ex. 1.6 and 1.7: **NOT CHECKED**) | The [N] Ex. 1.8 vectors pass as letters and as Morse, and XD1–XD13 give the expected outputs, warnings and exit codes. The CLI has no command for a transposition on its own, so the Ex. 1.6 and 1.7 vectors cannot be run. |
| 4 | The result | **PASS** | `check --result` reports `re-encryption: OK` (exit 0) for A and B. `decrypt` output is byte-identical to plaintext.txt. `encrypt(plaintext.txt)` is byte-identical to `morse -i`. Four swaps of unused cells stay OK; three swaps of used cells give MISMATCH (exit 1). |
| 5 | The plaintext | **PASS** | 1 733 symbols, 0 digits, no K and no W, readable French. It is de Gaulle's *Appel du 18 juin* (1940). Three deviations from the fr.wikipedia text were found; none of them can come from the decryption. |
| 6 | Scores and language | **PASS** | full_avg −9.0714 ≥ −10.5. This is above the [M §8] range −9.2…−9.8 (explained in §6). The language table agrees with runs.csv, `parameters` equal the defaults (P = −60), and phase1.csv ranks the key lengths exactly as key.json. The L 7 → L 9 margin is 0.03694 (ratio 1.68). |
| 7 | Output format | **PASS** | key.json keys and their order, the runs.csv and phase1.csv headers, 6-decimal floats, `true`/`false`, 40-symbol previews and the one-line plaintext.txt all follow SPEC_ADFGVX §11.2. |
| 8 | Reproducibility | **PASS** | A and B differ only in `parameters.workers`, the timing fields, `phase1.seconds`, the `seconds` column of both CSVs, and `runs.terminated` (3 → 0, explicitly allowed by SPEC_ADFGVX §13.2). |
| 9 | Performance | **PASS** | A: wall 13.9 s (phase 1 6.2 s, phase 2 6.7 s), 3.63 s per run. Projected worst case for 60 runs ≈ 40 s at 12 workers and ≈ 48 s at 3 workers, far below the 20 min of XC2. README cites A but quotes the numbers of another folder (open point 1). |

No check FAILED. Within check 3, two golden vectors are NOT CHECKED (see §3).

---

## 1. Inputs — PASS

```
$ sha256sum assignment/03-OPGAVE-adfgvx.txt
c8b6a6205bf75d9869336fcca510e0c8cd517335699a178ee6d7ce90dcab285f
key.json  ciphertext.sha256   = c8b6a6205bf75d9869336fcca510e0c8cd517335699a178ee6d7ce90dcab285f
key.json  environment.ct2_commit = 4c8f2bb2794e2263a0fd11bf1425f4badd7fef45
data/ct2/SOURCE.json  "commit": "4c8f2bb2794e2263a0fd11bf1425f4badd7fef45"

$ python -m src.adfgvx check assignment/03-OPGAVE-adfgvx.txt      (exit 0)
format: morse (slash mode)
characters: 14096
Morse tokens: 3466
empty tokens removed: 0
final '/' terminator: yes
letters: 3466
symbols: 1733
counts: A 1196  D 650  F 621  G 192  V 423  X 384
N mod 5: 1
N mod L (L = 1..10): 0 0 1 2 1 4 1 2 1 6
```

Every line agrees with [M §7]: one line of 14 096 characters, 3 466 tokens, a final `/`, the
same letter counts, mod 5 = 1, and the same N mod L. The output contains no digram counts, IoC,
key length or other key-dependent value. `morse -i` of the file followed by `morse` of the
result reproduces the file content exactly.

## 2. The key — PASS

- `transposition.positions = [2,4,1,6,5,3,7]` is a permutation of 1…7, and L = 7 ≤ 10.
  `keyword_abc = "BDAFECG"` gives B=2 D=4 A=1 F=6 E=5 C=3 G=7, which are the same positions.
- Test text `"THEQUICKBROWNFOX JUMPS OVER 13 LAZY DOGS 2026"` with the square found:
  `--keyword BDAFECG` and `--order "2 4 1 6 5 3 7"` both give
  `DVVDFXAXGFDGDVFFVFVXXGGAXVVVAAADADAFXVFAFDFFDDADAGADVDVGGVFAGFGAXXFXXFGFDDFFDG`
  (identical). `decrypt` returns `THEQUICKBROWNFOXJUMPSOVER13LAZYDOGS2026`. Encrypting
  plaintext.txt with `--order 2,4,1,6,5,3,7` and with `--keyword BDAFECG` also gives
  identical output.
- `square.key = NSLV3MEY0HR1P5OXUDT286JZIWBF7K9QA4GC`: sorted, it equals A–Z plus 0–9 (36
  distinct symbols). The 6 rows of `square.table` (labels removed) concatenate to the key.
- `encrypt -v --order "2 4 1 6 5 3 7" -i plaintext.txt` gives an intermediate text of 3 466
  letters with 24 distinct digrams. The missing digrams are
  `AV DF DX FD GD GF GG VD VV VX XA XG`, which equals `square.unused_digrams` in the same
  order. Their cells hold `3 0 1 5 2 8 6 W 7 K 9 4`, i.e. all 10 digits plus W and K.
- The digits sit at `AV DF DX FD GD GF GG VV XA XG`, which equals `square.digit_cells`.
  Every digit cell is also an unused digram, so the plaintext has no digit.

## 3. Black-box cipher checks — PASS; Ex. 1.6 and 1.7 NOT CHECKED

SQ = `KZWR1F9B6CL5Q7JPGXEVY3AN8ODH02U4ISTM`. In every command below, stdout is in
brackets.

| Case | Command (abbreviated) | Output | Expected | ✓ |
|---|---|---|---|---|
| [N] 1.8 substitution | `encrypt -v --keyword A PRODUCTCIPHERS` | `intermediate: FGAGVDVFXADGXVDGXFFGVGGAAGXG`, exit 0 | [M §6] | ✓ |
| [N] 1.8 full | `encrypt --keyword DEUTSCH PRODUCTCIPHERS` | `[DXGXFFDGGXGGVVVGVGFGGDFAAAXA]` | [M §6] (corrected `GDFA`) | ✓ |
| 1.8 decrypt | `decrypt --keyword DEUTSCH DXGX…AXA` | `[PRODUCTCIPHERS]` | | ✓ |
| 1.8 Morse | `morse DXGX…AXA` → `-../-..-/--./…/.-/`; `decrypt` of that Morse | `[PRODUCTCIPHERS]`; `morse` back gives the letters | | ✓ |
| [N] 1.6 transposition only | — | — | `AHGARYDAHPLPCYNEOCRMOEASIMAR` | **NOT CHECKED** |
| [N] 1.7 double transposition | — | — | `DEREEACRRUQUDAAOSJSMONERHRADTT` | **NOT CHECKED** |
| XD1 | `encrypt -v --keyword DEUTSCH "ATTACK AT 1200"` | `[VGXGVXVVDVVGVVXAVVAVXGAV]`, intermediate `GVXVXVGVDGAAGVXVAVVXVVVV`, exit 0 | same | ✓ |
| XD2 | `encrypt -v --keyword OSYMANDIAS PRODUCTCIPHERS` | `positions: 7 8 10 5 1 6 3 4 2 9`, `[VDAXFVXXFFGGVADGGFDVGGGAGAXG]` | same | ✓ |
| XD3 | `encrypt … ""` | `[]`, no message, exit 0 | `""`, no error | ✓ |
| XD4 | `encrypt … "Product ciphers!"` | `[DXGXFFDGGXGGVVVGVGFGGDFAAAXA]`, no message, exit 0 | same; `!` removed silently | ✓ |
| XD5 | `encrypt --keyword A PRODUCTCIPHERS` | `[FGAGVDVFXADGXVDGXFFGVGGAAGXG]` | = intermediate | ✓ |
| XD6 | `--keyword CRYPTOGRAPHY` | `Error: the keyword is longer than 10 letters (12)`, exit 3, no output | error | ✓ |
| XD7 | `--keyword deutsch` / `--keyword DEUTSCH1` | `Warning: keyword converted to upper case: DEUTSCH` + `[DXGX…AXA]`, exit 0 / `Error: a keyword may contain only the letters A-Z; found '1'`, exit 3 | warning + result / error | ✓ |
| XD8 | 35 symbols / `…ISTK` / lower case | `Warning: square normalised to KZWR…ISTM (removed repeats: none; appended: M)` / `(removed repeats: K; appended: M)` / `Warning: square converted to upper case`; all three `[DXGX…AXA]`, exit 0 | repaired with a warning | ✓ |
| XD9 | `decrypt "DXGX FFDG GXGG VVVG VGFG CDFA AAXA"` | `Error: 'C' at position 26 is not an ADFGVX letter (A D F G V X) or Morse code`, exit 3, no output | error | ✓ |
| XD9 (control) | same input with `GDFA` | `Warning: removed 6 whitespace characters from the ciphertext`, `[PRODUCTCIPHERS]` | spaces alone give only a warning | ✓ |
| XD10 | `decrypt DXGXF` | `Error: the ciphertext has an odd number of letters (5); an ADFGVX ciphertext has even length`, exit 3 | error | ✓ |
| XD11 a | `decrypt --keyword A "-.. / -..- / --. / -..-"` | `Warning: removed 6 whitespace characters from the Morse input`, `[5N]`, exit 0 | `5N` + warning | ✓ |
| XD11 b | `decrypt --keyword A "-..//-..-/--./-..-/"` | `Warning: removed 1 empty Morse token(s) ('//' or a leading '/')`, `[5N]`, exit 0 | `5N` + warning (final `/` silent, QX16) | ✓ |
| XD12 | `decrypt --keyword A -- "-../-..-/.../-..-/"` | `Error: unknown Morse code '...' (token 3); allowed: …`, exit 3 | error with token 3 | ✓ |
| XD13 | `decrypt --keyword DEUTSC DXGX…AXA` | `[XWOPRNCRHA4NAW]`, no message, exit 0 | same, no warning | ✓ |

**NOT CHECKED: Ex. 1.6 and 1.7.** These are transposition-only vectors on plaintext letters
that are not ADFGVX letters. The CLI always applies the substitution first and accepts only
ADFGVX letters as ciphertext, so these vectors cannot be fed through it. Writing my own
transposition is forbidden (XC5 (a)), and reading the tests is out of scope. Partial
evidence: XD2 uses the same grid shape as Ex. 1.6 (28 letters, L = 10, `OSYMANDIAS`, two
short columns) and passes.

## 4. The result — PASS

```
$ python -m src.adfgvx check assignment/03-OPGAVE-adfgvx.txt --result results/adfgvx-solve-20240228
re-encryption: OK          (exit 0)
$ python -m src.adfgvx check assignment/03-OPGAVE-adfgvx.txt --result results/adfgvx-repro
re-encryption: OK          (exit 0)
$ python -m src.adfgvx decrypt --square NSLV3MEY0HR1P5OXUDT286JZIWBF7K9QA4GC --order "2 4 1 6 5 3 7" \
      -i assignment/03-OPGAVE-adfgvx.txt > dec.txt ; cmp dec.txt plaintext.txt   → identical (exit 0)
$ encrypt --square … --order "2 4 1 6 5 3 7" -i plaintext.txt  vs  morse -i assignment/03-OPGAVE-adfgvx.txt
  → byte-identical (3 466 letters + newline)
```

Swap tests (`check … --square S′ --order "2 4 1 6 5 3 7" --plaintext plaintext.txt`):

| Swap | Kind | Result |
|---|---|---|
| DF ↔ DX (0 ↔ 1) | two digit cells | `re-encryption: OK`, exit 0 |
| GG ↔ VX (6 ↔ K) | digit cell ↔ cell of K | `re-encryption: OK`, exit 0 |
| VD ↔ VX (W ↔ K) | the two unused letter cells | `re-encryption: OK`, exit 0 |
| AV ↔ XA (3 ↔ 9) | two digit cells | `re-encryption: OK`, exit 0 |
| AA ↔ AD (N ↔ S) | two used cells | `re-encryption: MISMATCH at letter 22`, exit 1 |
| DA ↔ FX (E ↔ D) | two used cells | `re-encryption: MISMATCH at letter 1`, exit 1 |
| XX ↔ VA (C ↔ I) | two used cells | `re-encryption: MISMATCH at letter 5`, exit 1 |

The ciphertext determines only the 24 used cells. The other 12 cells (K, W, 0–9) are free,
as README and SPEC_ADFGVX §8.1 and §9.8 state.

## 5. The plaintext — PASS

- 1 733 symbols, which equals key.json `ciphertext.symbols`; 0 digits (`score.digits = 0`);
  24 distinct letters. **K and W do not occur**, and no digit occurs. Frequencies:
  E 310, S 154, R 137, N 135, A 134, I 122, T 116, U 109, L 100, O 89, M 56, C 53, D 52, P 38,
  V 30, F 26, Q 23, G 12, H 10, B 9, J 8, Y 8, Z 1, X 1. This is a typical French profile.
- The text is fully readable French. It starts `LESCHEFSQUIDEPUISDENOMBREUSESANNEES…` and ends
  `…DEMAINCOMMEAUJOURDHUIJEPARLERAIALARADIODELONDRES`, so it is not rotated (L = 7 is odd,
  so there is no equivalent key either).
- **Source:** Charles de Gaulle, *Appel du 18 juin* (BBC, 18 June 1940), the written text
  ("Les chefs qui, depuis de nombreuses années, …"). This is not the press version, which
  begins "Le Gouvernement français a demandé à l'ennemi…".
- Comparison with the text on https://fr.wikipedia.org/wiki/Appel_du_18_Juin (the written
  original, as in the *Journal officiel de la France libre*). The page was read through a
  fetch agent with a quote limit: the specific sentences were checked, not the full text
  word for word. Positions are 1-based symbol positions in plaintext.txt.

  | # | Position | Decrypted | Published (fr.wikipedia) | Kind |
  |---|---|---|---|---|
  | 1 | 1134–1139 / 1140 | `…TOUSLESMOYENS` `POURECRASERUNJOURNOSENNEMIS` | "tous les moyens **nécessaires** pour écraser un jour nos ennemis" | word missing (`NECESSAIRES`, 11 letters, would be inserted before position 1140) |
  | 2 | 938–968 | `TERRITOIREDENOTREMALHEUREUXPAYS` ("au territoire de notre malheureux pays") | "au territoire malheureux de notre pays" | word order. Same letters, different arrangement. Other editions print "de notre malheureux pays"; that is my recollection only, NOT CHECKED against a second source. |
  | 3 | 1487–1497 | `OUVRIERSSPECIALISES` ("spécialisés") | "ouvriers **spécialistes**" | letter missing (`T` between `SPECIALIS` (1487–1495) and `ES`) |

  Every other sentence checked matches, including the second sentence "Ce gouvernement,
  alléguant la défaite…" (position 88), the doubled "Ce sont les chars…" (287 and 350),
  "…n'est pas seule" three times ("la France n'est pas seule", then `ELLENESTPASSEULE` at 708 and 724), "Cette guerre" three times (911, 969, 1016),
  the doubled "qui se trouvent en territoire britannique…" (1362 and 1520), and the last
  sentence (1707).
- **Could a deviation come from the decryption?** No. A wrong cell of the square replaces
  **every** occurrence of one symbol by another, and the ciphertext fixes the length at
  1 733 symbols. Such an error cannot delete letters (#1, #3) or reorder words (#2). It would
  also show up all over the text, e.g. as E→D in every E, which does not happen: the text is
  clean everywhere. A wrong transposition would scramble the text, which does not happen
  either. All three deviations therefore come from the version of the text that was
  encrypted (or from editing by the teacher), not from the attack.

## 6. Scores and language — PASS

- `score.full_avg = −9.071433` ≥ threshold `−10.5` (SPEC_ADFGVX §4.1, §8.6), so the run is
  solved. Also `full_sum / full_ngrams = −15693.578994 / 1730 = −9.071433`, and
  `full_ngrams = 1733 − 3`.
- **Reference range** [M §8] for the right transposition and language is −9.2 … −9.8. The
  value −9.07 is **above** (better than) that range. Explanation: the range was measured on
  12 synthetic runs from the fixture texts. This text is highly repetitive (whole sentences
  occur 2–3 times, see §5) and is formal French prose, so its 4-grams are more probable under
  the fr table. It has no digits, so the −60 penalty costs nothing, and all 24 used cells are
  right. A value above the range is the harmless direction.
- **Second language:** `it` scores −10.789 with a key that differs from the fr key **only in
  unused cells**. Its decryption is byte-identical to plaintext.txt (checked with `decrypt`).
  So it is the same correct text scored with the Italian table. −10.79 is above the [M §8]
  range for a wrong language (−11.2 … −12.9) and only 0.29 nats below the threshold (open
  point 3). The other languages (es −11.12, en −11.32, de −11.36, nl −11.68) fall in or near
  that range; their previews are partly wrong substitutions.
- **Language table vs runs.csv** (script): for each language, `runs` = 2, `solved_runs`
  equals the number of `solved=true` rows, and `best_avg`, `best_key_length` and the first 40
  symbols of `preview` equal the best row. In every row, `solved` ⇔ `full_avg ≥ −10.5`. The
  languages are sorted by `best_avg` descending: fr, it, es, en, de, nl. runs.csv has 12 rows
  (round 0 only, status `done`, 60 000 iterations each). The first solved round is 0, which
  matches `stop_round = 0`, `completed = 12` and `planned = 60`. `terminated = 3` (A) / 0 (B)
  counts speculative runs discarded by the pool, not rows. The best row's `key` equals
  `square.key`, and its positions equal `transposition.positions`.
- **parameters** equal the defaults of SPEC_ADFGVX §4.1: languages nl,en,de,fr,es,it,
  key_lengths 1–10, restarts 60, pair_weight 1.0, candidates 2, max_runs 60, threshold −10.5,
  **digit_penalty −60.0** (S06), t0 20.0, t_step 0.2, iterations_per_step 600, ngram_n 4,
  split_words false (workers 12 / 3).
- **phase1.csv** has 600 rows (60 per L), all `done`, ordered by (L, restart). The best climb
  per L (ties go to the lower restart) has the same restart, positions and score as key.json.
  The ranking from phase1.csv is `7, 9, 5, 10, 8, 6, 1, 4, 2, 3`, the same as key.json
  (`rank` 0…9). The candidates are L = 7 and L = 9.
- **Margin:** L 7 scores 0.090915 and L 9 scores 0.053975, a difference of **0.036940**
  (ratio 1.68). The next differences are tiny (L 9 − L 5 = 0.001955; all wrong L lie at
  0.0498–0.0540, near the value of L = 1, 0.050287). 48 of the 60 L = 7 restarts reached the
  same best order `2 4 1 6 5 3 7`. The second candidate (L = 9) gave decryptions with 132
  digits and full_avg ≈ −15.3 … −15.7, as SPEC §8.1 predicts for a wrong order with P = −60.

## 7. Output format — PASS

Checked for A and B with a script against SPEC_ADFGVX §11.2:

- `key.json`: the top-level keys, and the keys of `ciphertext`, `parameters`,
  `transposition`, `square`, `score`, `phase1`, `runs`, `timing` and `environment`, equal the
  SPEC example, in the same order. The entries of `languages`, `phase1.key_lengths` and
  `phase1.candidates` have the SPEC fields. `square.table[0] = "    A D F G V X"` plus 6 rows.
  `unused_digrams` and `digit_cells` are digram strings in digram-index order. `schema` is
  `codetheorie.adfgvx.solve/1`.
- `runs.csv`: header identical to SPEC; floats with exactly 6 decimals; `true`/`false`;
  `positions` space-separated; `preview` 40 symbols; rows in index order; `\n` line ends.
- `phase1.csv`: header identical to the SPEC header (D25); scores and seconds with 6
  decimals; `initial` and `positions` are permutations of 1…L.
- `plaintext.txt`: one line, no header, 1 733 symbols over A–Z0–9, ending in `\n`.

## 8. Reproducibility — PASS

Recursive JSON diff of A against B, and a cell-by-cell diff of the CSVs:

| Field | A (`--workers` 12) | B (`--workers 3`) |
|---|---|---|
| `parameters.workers` | 12 | 3 |
| `phase1.seconds` | 6.172 | 11.731 |
| `runs.terminated` | 3 | 0 |
| `timing.phase1_seconds` | 6.172 | 11.731 |
| `timing.phase2_seconds` | 6.726 | 7.266 |
| `timing.wall_seconds` | 13.909 | 20.144 |
| `timing.cpu_seconds` | 115.062 | 55.629 |
| `timing.mean_run_seconds` | 3.633 | 1.512 |
| runs.csv column `seconds` | — | differs (12 rows) |
| phase1.csv column `seconds` | — | differs (600 rows) |

Everything else is identical: seed, the key, the square, every score to the last digit, the
seeds in both CSVs, all 600 phase-1 orders and scores, all 12 phase-2 keys, and plaintext.txt
(byte-identical). key.json does not record the output path, so `--out` causes no
difference. The only non-timing difference is `runs.terminated`. It counts speculative runs
the pool started and discarded, so it depends on the number of workers. SPEC_ADFGVX §13.2
names it explicitly as an allowed difference ("identical (except timings and
`terminated`)").

The third folder `results/adfgvx-20261202-180254/` (seed 20240228, 12 workers,
`--split-words`) has the same key and a byte-identical plaintext.txt.

## 9. Performance — PASS

| Measure | A (12 workers) | B (3 workers) |
|---|---|---|
| wall | 13.9 s | 20.1 s |
| phase 1 (600 climbs) | 6.2 s (sum of climb times 69.5 s) | 11.7 s |
| phase 2 (one round, 12 runs) | 6.7 s | 7.3 s |
| mean s per phase-2 run | 3.63 s | 1.51 s |
| CPU | 115 s | 56 s |

- **Projected worst case** (no run solved: 5 rounds = 60 runs, SPEC §9.4). At 12 workers:
  6.2 + 5 × 6.7 ≈ **40 s**. At 3 workers: 11.7 + 5 × 7.3 ≈ **48 s**. A pessimistic
  alternative is 60 runs × 3.63 s / 12 workers ≈ 18 s plus pool overhead. Both are far below
  the **≤ 20 min** of ASSUMPTIONS XC2 (a) and SPEC §13.3, and below the bound
  `t_run ≤ 216 s` of SPEC §13.3.
- SPEC §13.3 estimated, from the prototype, 12–25 s per run, a best case of ≈ 20–45 s and a
  worst case of ≈ 70–145 s. The measured values are 3–7× faster.
- At 12 workers a run takes 2.4× longer than at 3 workers (3.63 s vs 1.51 s). This is CPU
  contention (12 logical CPUs, probably 6 physical cores), as SPEC §13.3 anticipates with its
  "load slowdown".
- **README** ("Expected runtime") gives "≈ 14 s (14.0 s: phase 1 6.5 s, phase 2 6.4 s; one
  run ≈ 3.6 s)" and names `results/adfgvx-solve-20240228/` as the source. Those exact numbers
  (13.988 / 6.491 / 6.445 / 3.59) belong to `results/adfgvx-20261202-180254/`. Folder A
  has 13.9 / 6.2 / 6.7 / 3.63. The conclusion (≈ 14 s, worst case ≈ 40 s) holds, but the
  source attribution is wrong (open point 1).
- No ADFGVX benchmark result (`bench-adfgvx-*.json`) exists, so the benchmark of
  SPEC §13.4 has evidently not been run. NOT CHECKED; not required for this check (open
  point 2).

---

## Open points for the student

1. **README runtime source.** The row "solve of Opgave 3, best case" quotes 14.0 / 6.5 /
   6.4 s from `results/adfgvx-20261202-180254/` but names `results/adfgvx-solve-20240228/`
   (13.9 / 6.2 / 6.7 s). Either change the source or the numbers. The worst-case sentence
   "6.5 s + 5 × 6.4 s ≈ 40 s" stays ≈ 40 s with the numbers of A (6.2 + 5 × 6.7).
2. **Benchmark not run.** There is no `bench-adfgvx-*.json`. Run
   `python -m src.benchmarks.bench_adfgvx --workers 12` once if the report should cite
   SPEC §13.4 figures.
3. **Language margin.** The Italian table scores the (identical, correct) plaintext at
   −10.79, only 0.29 nats below the threshold −10.5 and above the [M §8] wrong-language range
   −11.2 … −12.9. The language choice is still clear (fr −9.07), but a different text could
   make a second language "solved" too. It is worth one sentence in the report: −10.5 is not
   a strong language discriminator, while the ranking (K10) is.
4. **Deviations from the published text** (§5): `NECESSAIRES` missing at position 1140,
   `SPECIALISES` instead of `SPECIALISTES` at 1487, and "de notre malheureux pays" at 938.
   These come from the version that was encrypted, not from the attack. Name the version or
   mention the deviations in the report, with the argument that a wrong cell changes every
   occurrence of one symbol.
5. **Undetermined cells.** 12 of the 36 cells (K, W, 0–9) cannot be determined from the
   ciphertext; any permutation of them re-encrypts correctly (§4). The report should present
   the square as determined on 24 cells only, as README already does.
6. **Golden vectors 1.6 and 1.7** cannot be run through the CLI (transposition only). If
   the report claims they pass, cite the kernel test run (`pytest -m kernel`) instead. This
   reviewer did not run or read the tests.
7. Minor: `morse -i FILE` on a letters file with a trailing newline prints
   `Warning: removed 1 whitespace characters from the ciphertext`. A final newline in a file
   might deserve no warning. Cosmetic.
