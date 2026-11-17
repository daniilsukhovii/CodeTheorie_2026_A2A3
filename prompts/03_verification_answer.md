# 03 — Independent verification of the Opgave 2 result

Reviewer: coding agent (Claude Code), fresh session, 2026-11-17. I did not read any
source code (`codetheorie/`, `tests/`, `benchmarks/`, `scripts/`) and did not run `solve`.
I used only the documents named in the prompt, the result directories
`results/playfair-20261117-211140/` (called **R1** below) and `results/repro/` (**R2**),
and the CLI commands `check`, `encrypt` and `decrypt`. The throw-away helpers (in the
session scratchpad, not in the repository) only do non-cryptographic work: they call the
CLI through `subprocess` and compare strings, compute the 25 cyclic shifts, check
permutations, count letters and compare JSON and CSV.

Environment: Python 3.14.7, `nproc` = 12.

## Summary

| # | Check | Verdict | One-line evidence |
|---|---|---|---|
| 1 | Inputs | **PASS** | sha256 `f1a54c45…b1d2fb67` and CT2 commit `4c8f2bb2…7fef45` match; `check` prints exactly the facts of M §7 |
| 2 | Key | **PASS** | all three keys are permutations of the 25 letters; canonical key starts with A and is the smallest of the 25 shifts; all three keys are in the same shift class; `square` = rows of `key_canonical` |
| 3 | Keyword | **PASS** | `HERBTGOWLSIMACN` + `DFKPQUVXYZ` = `shifted_key`; the tail is exactly the unused letters; dedupe(HERBERTGEORGEWELLS+TIMEMACHINE) = `HERBTGOWLSIMACN` |
| 4 | Cipher checks via the CLI | **PASS** (one sub-item NOT CHECKED) | 65 of 65 cases pass (golden vectors, single digraphs, D1–D13, F1–F3); F3 for `solve` not run (the prompt forbids running `solve`) |
| 5 | Result | **PASS** | `check --result` gives `re-encryption: OK` for R1 and R2; the 3 keys (and the keyword itself) decrypt to exactly `plaintext.txt`; `--clean --filler Q` gives exactly line 2 |
| 6 | Plaintext | **PASS** | 3 404 / 3 350 letters; 53 + 1 Q removed; 1 Q left (A **Q**UITE), 14 X left, all in real words; text = H. G. Wells, *The Time Machine*, opening of ch. I; 4 deviations from the published text (+ the expected J→I) |
| 7 | Scores and language | **PASS** | full_avg −10.025 ≥ −11.5, inside the real-text band −8.72 … −10.48 of D §1.3; language table consistent with runs.csv in every field |
| 8 | Output format | **PASS** | key.json keys and order = SPEC §10.2.1 incl. `parameters.filler = "Q"`; runs.csv header, 6-decimal floats, 40-letter previews; clean-up header with filler Q |
| 9 | Reproducibility | **FAIL** (strict reading) | plaintexts and all scores, keys and seeds identical, but besides timings `parameters.max_runs` (80/60), `runs.planned` (80/60) and `runs.terminated` (9/11) differ |
| 10 | Performance | **NOT CHECKED** (worst case) | actual solve 244.5 s / 236.8 s wall (well within C2); the worst case (60 runs) was never measured; projected from the measured runs it is 1 168–1 204 s, right at the 1 200 s limit |

---

## 1. Inputs — PASS

```
$ sha256sum assignment/02-OPGAVE-playfair.txt
f1a54c4588f6165eb6e14f5e811300f42d1c89fb93e2d639356390e6b1d2fb67
key.json (R1 and R2): "sha256": "f1a54c4588f6165eb6e14f5e811300f42d1c89fb93e2d639356390e6b1d2fb67"
key.json environment.ct2_commit: 4c8f2bb2794e2263a0fd11bf1425f4badd7fef45
data/ct2/SOURCE.json commit:     4c8f2bb2794e2263a0fd11bf1425f4badd7fef45
```

Extra check: the sha256 of all 30 files in `data/ct2/` matches `SOURCE.json` (0 mismatches).
The file is a single line of 3 404 bytes with no final newline (`wc -l` = 0), so the
"one line" of M §7 holds.

```
$ python -m codetheorie.playfair check assignment/02-OPGAVE-playfair.txt     (exit 0)
letters: 3404
digraphs: 1702
alphabet: ABCDEFGHIKLMNOPQRSTUVWXYZ (25 letters) (= the 25 Playfair letters)
J present: no
equal pairs: 0
distinct digraphs: 298 of 600
index of coincidence: 0.0537
```

Every value equals M §7 (3 404 letters, 1 702 digraphs, 25 letters without J, 0 equal
pairs, 298 of 600, IC 0.0537).

## 2. The key — PASS

Helper `structural.py` (shifts by SPEC §5.6: `shifted[5r+c] = key[5((r−dr) mod 5) + ((c−dc) mod 5)]`):

```
key_found      BTHERLSGOWCNIMAPQDFKYZUVX permutation of A25: True  len=25  J in: False
key_canonical  ACNIMKPQDFXYZUVRBTHEWLSGO permutation of A25: True  len=25  J in: False
shifted_key    HERBTGOWLSIMACNDFKPQUVXYZ permutation of A25: True  len=25  J in: False
canonical A at (0,0): True
number of distinct shifts of key_found: 25
key_canonical in shifts(key_found): True | shifted_key in shifts(key_found): True
key_canonical == min(shifts): True
square == rows(key_canonical): True ['A C N I M', 'K P Q D F', 'X Y Z U V', 'R B T H E', 'W L S G O']
```

R2 gives the same output.

## 3. The keyword — PASS

```
shifted_key == keyword + tail: True | tail_length field: 10 10
tail == unused letters alphabetical: True DFKPQUVXYZ
dedupe(HERBERTGEORGEWELLS+TIMEMACHINE) = HERBTGOWLSIMACN == keyword: True
max tail over 25 shifts: 10 | shifts with that tail: ['HERBTGOWLSIMACNDFKPQUVXYZ']
```

So the reported shift is the only one with the longest tail (SPEC §5.8), and the verdict
`keyword` is correct (tail 10 ≥ 8). Black-box confirmation:
`decrypt --keyword HERBERTGEORGEWELLSTIMEMACHINE -i assignment/02-OPGAVE-playfair.txt`
gives a result byte-identical to `plaintext.txt`. The keyword is HERBERT GEORGE WELLS + TIME
MACHINE: author and title of the plaintext (§6). The square has no J, so J → I has no
effect here.

Limitation (SPEC §5.8): the recognised keyword is the minimal one. Here it is exactly the
claimed keyword, because N (its last letter) is followed by D in the tail.

## 4. Black-box cipher checks — PASS (F3-`solve` NOT CHECKED)

Helper `run_cli.py` runs `python -m codetheorie.playfair …` and compares stdout (exact),
exit code (exact) and stderr (a required substring, or must be empty). Key:
`--keyword PALMERSTON` unless stated otherwise. Result: **65 of 65 PASS**. Excerpt:

| Case | Command (abridged) | stdout | stderr | exit |
|---|---|---|---|---|
| [N] p.20 | `encrypt LORDGRANVILLESDINNERPARTY` | `MTTBBNESWHTLMPTCUSGNBRPSOX` | — | 0 |
| [L] 17 | `encrypt WISKUNDEISLEUK` | `AWTIZGGLWCMPHQ` | — | 0 |
| [L] 18 | `encrypt AARDRIJKSKUNDEOOK` | `LWPSBTKWKQTIZGGLTYTQ` | — | 0 |
| decrypt ×3 | the three ciphertexts | `LORDGRANVILXLESDINNERPARTY`, `WISKUNDEISLEUK`, `AXARDRIXIKSKUNDEOXOK` | — | 0 |
| digraphs | `encrypt SN / DK / ZL`; `decrypt TR / KX / XE` | `TR`, `KX`, `XE`; `SN`, `DK`, `ZL` | — | 0 |
| D1 | `encrypt BALLOON` | `CPTLMTNR` | — | 0 |
| D2 | `encrypt TAXXI` | `SLYKWK` | — | 0 |
| D3 | `encrypt BOX` | `FRYK` | — | 0 |
| D4 | `encrypt JIJ` | `KWKWKW` | — | 0 |
| D5 | `encrypt "Één ijsje, a.u.b.!"` | — | `Error: accents, punctuation, numbers are not allowed in plaintext` | 3 |
| D5 extra | `balloon`, `BAL LOON`, `BAL\tLO\nON` / `Lord Granville's dinner party`, `AB1` | `CPTLMTNR` ×3 / — | — / D5 message | 0 / 3 |
| D6 | `encrypt ""` | empty | — | 0 |
| D7 | `decrypt HERHM` | `UPPB` | `Warning: ciphertext has odd length (5 letters); dropped the last letter 'M'` | 0 |
| D8 | `decrypt HEJA` | `UPCW` | `Warning: ciphertext contains 1 J; replaced by I` | 0 |
| D9 | `decrypt EEHE` | — | `Error: ciphertext digraph 1 ('EE', letters 1–2) has two equal letters; not a Playfair ciphertext` | 3 |
| D10 | `decrypt "he rh ma"` | `UPPBLP` | — | 0 |
| D11 | `encrypt --keyword JUPITERJ -v AB` | `BC` | `key: IUPTERABCDFGHKLMNOQSVWXYZ` + square + `prepared: AB` | 0 |
| D12 | `--key` `…VWXY` (24), `…VWXYP` (repeat), `…GHJKQ…` (J); encrypt `BALLOON` and decrypt [N] | `CPTLMTNR`, `LORDGRANVILXLESDINNERPARTY` | `Warning: key normalised to PALMERSTONBCDFGHIKQUVWXYZ (J→I, repeated letters removed, missing letters appended)` | 0 |
| D12 extra | full key (no warning); `--key PALMERSTON1` | `CPTLMTNR` / — | — / `Error: key may contain only letters` | 0 / 3 |
| D13 | `decrypt --key VWXYZPALMERSTONBCDFGHIKQU MTTB…PSOX` (and encrypt back) | `LORDGRANVILXLESDINNERPARTY` (`MTTB…PSOX`) | — | 0 |
| F1 | `encrypt --filler q` `BALLOON`, `TAQQI`, `BOQ`, `CAT`, `LORDGRANVILLESDINNERPARTY`, `balloon` | `CPMKMTNR`, `SLKYUK`, `FRKY`, `ISOK`, `MTTBBNESWHMKMPTCUSGNBRPSOX`, `CPMKMTNR` | — | 0 |
| F2 | `decrypt --clean --filler Q` `CPMKMTNR`, `ISOK`, `SLKYUK`, `MTTB…MKMP…` | `BALQLOON`/`clean (heuristic): BALLOON`; `CATQ`/`CAT`; `TAQXQI`/`TAQXQI`; `LORDGRANVILQLESDINNERPARTY`/`LORDGRANVILLESDINNERPARTY` | — | 0 |
| X clean | `decrypt --clean` of [N] and [L] 18 (default filler X) | `…clean (heuristic): LORDGRANVILLESDINNERPARTY`, `…: AARDRIIKSKUNDEOOK` | — | 0 |
| F3 | `encrypt`/`decrypt --filler=` `J`, `j`, `XY`, `1`, empty, `-`, `Ä`, `ı` | — | `Error: --filler must be one letter A-Z except J` | 2 (16 cases) |

**NOT CHECKED:** F3 for `solve` (SPEC §11.11). The prompt forbids running `solve`, even
with an invalid flag. Note: D11 is checked through the `-v` output only (the stdout `BC`
was not compared against an expected value; none is given).

## 5. The result — PASS

```
$ python -m codetheorie.playfair check assignment/02-OPGAVE-playfair.txt --result results/playfair-20261117-211140
… (M §7 facts as in check 1) …
re-encryption: OK            (exit 0)
$ … --result results/repro
re-encryption: OK            (exit 0)
```

```
decrypt --key BTHERLSGOWCNIMAPQDFKYZUVX -i <ct>   → exit 0, no stderr, == plaintext.txt   (key_found)
decrypt --key ACNIMKPQDFXYZUVRBTHEWLSGO -i <ct>   → exit 0, no stderr, == plaintext.txt   (key_canonical)
decrypt --key HERBTGOWLSIMACNDFKPQUVXYZ -i <ct>   → exit 0, no stderr, == plaintext.txt   (keyword.shifted_key)
decrypt --key ACNIMKPQDFXYZUVRBTHEWLSGO -i <ct> --clean --filler Q
   line 2 minus the prefix "clean (heuristic): " == line 2 of plaintext_clean.txt (cmp: identical)
```

(The comparison used `cmp`, after removing newlines for the three `-o` files.) The three
keys decrypting identically is also a black-box confirmation of the 25-shift equivalence
of M §2.

## 6. The plaintext — PASS

```
prepared length: 3404 | clean length: 3350 | removed: 54
pairs (a,Q) followed by pair starting with a: 53 | final Q: True
pt minus those letters == clean line 2: True
doubled letters filled: L 13, E 13, T 8, S 8, O 5, N 2, Y 1, C 1, P 1, F 1
letter counts in plaintext.txt Q/X/J: 55 14 0
equal letters inside one prepared pair: 0
```

So exactly 53 Q between equal letters of consecutive pairs plus one final Q (`…MANQNERQ`)
are removed, as stated in DECISIONS S02. Nothing else was removed: the plaintext minus
those 54 positions equals the clean text.

Q and X that remain in the clean text (0-based position, context):

```
Q  3329 ENINGINAQUITETRAN        → "in a QUITE transitory"
X    55 FHIMWASEXPOUNDING        → EXPOUNDING
X   374 ASTHATLUXURIOUSAF        → LUXURIOUS
X   568 EWPARADOXASWETHOU        → PARADOX
X   785 THINGTOEXPECTUSTO        → EXPECT
X  1007 / 1179 / 1230 / 1301 / 1375  → EXISTENCE, EXISTENCE, EXIST, EXIST, EXISTENCE
X  1456 USTHAVEEXTENSIONI        → EXTENSION
X  1571 CHIWILLEXPLAINTOY        → EXPLAIN
X  2029 HISISSOEXTENSIVEL        → EXTENSIVELY
X  2315 OFSPACEEXCEPTTHAT        → EXCEPT
X  2880 COMBWASEXPOUNDING        → EXPOUNDING
```

Every remaining Q and X is part of a real word. The clean text reads fluently from
`THETIMETRAVELLERFORSOITWILLBECONVENIENTTOSPEAKOFHIM…` to `…BRIGHTENINGINAQUITETRANSITORYMANNER`.

**Source:** H. G. Wells, *The Time Machine* (1895), chapter I ("Introduction"), from "The
Time Traveller (for so it will be convenient to speak of him) was expounding a recondite
matter to us." to "…he said after some time, brightening in a quite transitory manner."
(This fits the keyword HERBERTGEORGEWELLS + TIMEMACHINE.)

**Deviations from the published text.** I compared against the Project Gutenberg wording
of this passage **from memory**: I did not download a published edition, because it is not
among the allowed sources. Treat this list as likely but not certified. Positions are
1-based, in the clean text (C) and in the prepared `plaintext.txt` (P).

| # | Published | Decrypted | Kind | Position |
|---|---|---|---|---|
| 0 | "There I ob**j**ect" | `THEREIOBIECT` | J → I (expected from the cipher, I=J; not a deviation in the text) | `OBIECT` at C 1194 / P 1212 |
| 1 | "Filby became pensive. 'Clearly,' the Time Traveller proceeded" | `PENSIVE`**`THE`**`CLEARLYTHETIMETRAVELLER` | extra word THE | C 1402–1404 / P 1422–1424 |
| 2 | "do not know they mean it. It is only another way" | `THEYMEANIT`**`IS`**`ITISONLY` | extra word IS | C 2217–2218 / P 2256–2257 |
| 3 | "only a month or **so** ago" | `MONTHORSAGO` | missing O (`OR SO` → `ORS`) | between C 2936–2937 / P 2985–2986 |
| 4 | "by models of th**r**ee dimensions" | `MODELSOFTHEEDIMENSIONS` (P: `…OFTHEQEDIMENSIONS…`) | missing R | between C 3071–3072 / P 3120–3121 |

Each of deviations 1–4 changes the text length, and a wrong key letter cannot do that
(Playfair maps each digraph to one digraph). Together with `re-encryption: OK` this
shows they come from the teacher's plaintext, not from the attack. For #4 there is direct
evidence: the encrypter inserted a filler between the two E's (`THEQE`), so `THEE` was in
the plaintext before encryption. The passage ends exactly at the end of the paragraph
("…transitory manner."), so the text was cut at a paragraph boundary.

## 7. Scores and language — PASS

- Threshold (SPEC §7.5/§7.6): −11.5. Best run (index 7, en, restart 1): full_avg
  **−10.025136** ≥ −11.5 → solved. `full_sum / full_ngrams` = −34 095.486 / 3 401 = −10.025136,
  and 3 401 = 3 404 − 3.
- Real-text range (D §1.3, 200-letter excerpts): −8.72 (de) … −10.48 (es), en −9.30;
  random letters −17.46 … −19.26. The score −10.025 is inside the real-text band and
  9.2 nats above en random. It is 0.73 below the en reference −9.30. That is expected: the
  scored text keeps the 54 Q fillers (each touches up to four 4-grams, ≈ 6 % of the 3 401
  4-grams). See also D §1.4 and SPEC §7.6.
- key.json `languages` vs `runs.csv` (helper output):

```
en: runs=2 solved=1 best=run 7  -10.025136 consistent=True
de: runs=2 solved=0 best=run 8  -12.219771 consistent=True
nl: runs=2 solved=0 best=run 0  -12.660491 consistent=True
fr: runs=2 solved=0 best=run 3  -15.134152 consistent=True
it: runs=2 solved=0 best=run 11 -15.205728 consistent=True
es: runs=2 solved=0 best=run 4  -15.231486 consistent=True
languages ordered by best_avg desc: True ['en', 'de', 'nl', 'fr', 'it', 'es']
rounds present: [0, 1] | rounds with a solved run: [1] | stop_round: 1
solved flag mismatches vs threshold: []      equivalent_to_best mismatches: []
key_canonical != canonical(key_found) rows: []
```

  "consistent" means: the number of runs, the number of solved runs, best_avg, the best
  canonical key and the first 40 letters of the preview all agree. `runs.completed` = 12 =
  rows in runs.csv; stop round 1 is correct (round 0 has no run ≥ −11.5, round 1 has run 7).
  `runs.terminated` (9) cannot be checked against runs.csv, because terminated tasks have
  no row. `alternatives: []` is correct: no other run is within 0.05 of −10.025.
  `equivalent_to_best = true` for exactly runs 7 (en) and 8 (de).

- **Why de reaches the same canonical key with a lower score.** The de run 8 found
  `ACNIMKPQDFXYZUVRBTHEWLSGO`, the en key. It therefore decrypts to the identical English
  text, but `full_avg` is always computed with the run's own table (SPEC §7.6). Scored with
  the German 4-gram table, English text is less probable (−12.22) than under the English
  table (−10.03), so the run stays below −11.5. The score measures "how much does this
  text look like language L", not "how good is the key". Meanwhile the search only needs
  the right key to be the best key under the de table among those it visits. English and
  German share enough frequent 4-grams for that, as M §8 found for related tables. The nl
  run 0 got very close too: `…DFXZYUV…` is the correct key with Y and Z swapped, which
  gives `…CONVENIENLY…` in its preview, at −12.66.

## 8. Output format — PASS

Helper output (identical for R1 and R2):

```
top-level keys == SPEC order: True      (schema … interrupted, SPEC §10.2.1)
nested keys ok (ciphertext, parameters incl. filler, keyword, score, runs, timing, environment)
languages entry keys: (language, runs, solved_runs, best_avg, best_key_canonical, preview)
schema: codetheorie.playfair.solve/1 | filler: Q | verdict: keyword | alternatives: []
language previews 60 letters: True
CRLF in any file: False
runs.csv header == SPEC: True | rows: 12
floats 6 decimals: True | booleans: {'true','false'} | status: {'done'}
plaintext.txt lines: 1 only A-Z: True
```

`plaintext_clean.txt` line 1 =
`# HEURISTIC clean-up (SPEC 5.10, filler Q): Q between equal letters of consecutive pairs and a final Q removed; I may stand for J`.
This is the SPEC §10.2.3 template with F = Q. Line 2 is the K20 output, and the file has
exactly 2 newline-terminated lines. runs.csv previews are 40 letters, and for the best key
they equal the first 40 letters of `plaintext.txt`. **Not checked:** the screen summary
(§10.2.5), because it was not saved and `solve` may not be run.

## 9. Reproducibility — FAIL (strict reading of the criterion)

```
$ diff R1/key.json R2/key.json
21c21   "max_runs": 80,     →  "max_runs": 60,
111c111 "planned": 80,      →  "planned": 60,
114c114 "terminated": 9     →  "terminated": 11
117-119 wall_seconds 244.499 → 236.797; cpu_seconds 2665.676 → 2584.806; mean_run_seconds 237.583 → 228.55
$ cmp plaintext.txt / plaintext_clean.txt   → identical
$ diff runs.csv   → only column `seconds` differs (all 12 rows); every other column identical
```

All the fields that differ:

| File | Field | R1 | R2 | Kind |
|---|---|---|---|---|
| key.json | `parameters.max_runs` | 80 | 60 | **parameter**: the default changed between the runs (DECISIONS S04) |
| key.json | `runs.planned` | 80 | 60 | follows from `max_runs` |
| key.json | `runs.terminated` | 9 | 11 | **scheduling counter**: how many speculative tasks were already running when the sequence was complete (SPEC §8.4); depends on timing and possibly on `max_runs` |
| key.json | `timing.wall_seconds`, `cpu_seconds`, `mean_run_seconds` | 244.499 / 2665.676 / 237.583 | 236.797 / 2584.806 / 228.55 | timing |
| runs.csv | `seconds` (12 rows) | 234.09–239.92 | 223.08–232.91 | timing |

No timestamps or output paths are stored in the files. `ciphertext.file` is the same in
both, and the output directory is not recorded. Everything that matters for the result is
bit-identical: seed, all 12 run seeds, accepted counts, search/full scores, keys, flags,
previews, both plaintext files.

Why FAIL: the criterion "identical except for timings, timestamps and output paths" does
not hold literally. The repetition was not the same configuration: the same command line
picked up the new default `max_runs = 60`. `runs.terminated` is a non-timing field that is
not reproducible. Whether it would also differ with equal `max_runs` cannot be decided
from these two directories. The **solution** itself is reproduced.

## 10. Performance — NOT CHECKED (worst case); actual solve within target

| Quantity | R1 | R2 |
|---|---|---|
| wall time of the solve (12 runs completed + terminated) | 244.5 s (4.1 min) | 236.8 s (3.9 min) |
| mean seconds per run (runs.csv = key.json) | 237.583 | 228.550 |
| min / max seconds per run | 234.09 / 239.92 | 223.08 / 232.91 |
| overhead = wall − slowest run | 4.6 s | 3.9 s |
| projected worst case, 60 runs, 12 workers = ⌈60/12⌉ = 5 batches | 5 × 237.6 = 1 188 s; 5 × 239.9 + 4.6 ≈ **1 204 s** | 5 × 228.6 = 1 143 s; 5 × 232.9 + 3.9 ≈ 1 168 s |

Comparison:

- ASSUMPTIONS C2: ≤ 20 min (1 200 s) for the full solve. The **actual** solve takes ≈ 4 min:
  PASS.
- SPEC §12.3: "t_run ≈ 238 s … worst case 5 rounds ≈ 1 190 s ≈ 19.8 min … required t_run at
  W = 12 is ≤ 240 s". This matches R1 (mean 237.6 s, max 239.9 s). The margin is under 1 %,
  and once the measured overhead is added, R1's projection is slightly over 1 200 s.
- README §6: "≈ 5 × 238 s ≈ 20 min". This matches the data. The best case "≈ 2–4 min (one
  round)" is also consistent: this solve needed 2 rounds, but with 12 workers both rounds
  ran together in one batch.

Why NOT CHECKED: a 60-run solve was never measured. The benchmark of SPEC §12.4 has no
results (`benchmarks/results/` does not exist), and I may not run `solve`. The projection
assumes all 12 slots stay equally fast for 5 consecutive batches and that every batch is
exactly 12 runs. That holds for 60 = 5 × 12, but speculative tasks and termination add
overhead. With these numbers the worst case cannot be called safely within C2.

---

## Open points for the student

1. **Conflict between the sources of truth (report it).** `assignment/instructions.txt`
   (source #1) says "een x is toegevoegd", but the data show Q as the filler (DECISIONS
   S02; check 6 confirms 53 + 1 Q and no X filler). ASSUMPTIONS A2/§D and SPEC still use X as
   the course default. This is documented in S01–S03, but the report should say explicitly
   that the teacher's text and the ciphertext disagree.
2. **Reproducibility run was not like-for-like.** R1 used `max_runs = 80`, R2 used 60 (the
   default changed with S04). For the report, either re-run with `--max-runs 80`, or cite R2
   as the final result (its parameters match the current SPEC/README), or explain the
   difference. Also decide whether `runs.terminated` should be documented as
   timing-dependent, like the timings (SPEC §8.4 promises output identical "except
   timings").
3. **Worst-case performance is unproven and at the limit.** The projection is 1 168–1 204 s
   against 1 200 s. Run the benchmark (`python -m benchmarks.bench_playfair --workers 12`)
   or one `--exhaustive`/never-solving 60-run solve on a synthetic ciphertext, and report
   the measured number. If it is over the limit, consider 48 runs (4 batches) or faster
   kernels.
4. **Stale numbers in SPEC.md:** §7.5 still lists `MAX_RUNS` = 80 (§8.2 and §12.3 say 60);
   §15.2 Q03 mentions "a limit of 80 runs" and Q17 "≤ 171 s". §12.3 calls the 5 batches of
   12 runs "rounds", while §8.2 defines a round as one run per language (60 runs = 10
   rounds). Also the D03 amendment says SPEC §6.1/§6.2 must still be updated (not checked
   here).
5. **Plaintext deviations** (check 6): extra THE (C 1402), extra IS (C 2217), missing O in
   "or so" (C 2937), missing R in "three" (C 3072), plus OBIECT for OBJECT (I=J). Verify them
   against a published edition before you cite them; my comparison is from memory.
6. **`check` 4 gaps:** F3 with `solve` and the screen summary of §10.2.5 were not checked.
   Run `solve --filler J` on a synthetic file yourself, and keep the stdout of the final
   solve for the report.
7. **Third result directory** `results/playfair-20261117-010922/` (the first solve,
   without a `filler` parameter, X clean-up header, same key and score) is still there.
   Decide whether to keep it as evidence for S02 or remove it.
8. **Prompt file:** this verification prompt was pasted into the session and is not
   saved under `prompts/`. Save it (for example as `prompts/03_verification.md`) so that
   AI_USAGE.md can point to it.
