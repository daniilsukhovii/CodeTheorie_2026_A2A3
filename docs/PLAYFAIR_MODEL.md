# PLAYFAIR_MODEL.md — Cipher definition for Opgave 2

Status: **fixed input document** (like the assignment text). SPEC.md must implement
this model exactly. Anything this document does not define is an open question,
not something to invent.

Sources:

- [N] Course notes *Codetheorie 2026–2027*, chapter 1, Example 1.3 "Playfair"
  (pp. 19–21).
- [L] Slides of lesson 1 (`crypto-slides-les1.pdf`), slides 15–18 "Playfair".
- [A] `assignment/instructions.txt` ("Versleuteld met een 5x5 vierkant (I=J), waarbij
  in de tekst een x is toegevoegd als het nodig is omdat na het splitsen dubbele
  letters samen zouden staan") and `assignment/02-OPGAVE-playfair.txt`.

Everything marked **(verified)** was checked during planning with a throw-away
prototype that is **not** part of the repository.

---

## 1. Alphabet

- Playfair uses **25 letters**: `A..Z` without `J`. `J` is treated as `I` ([N], [A]: "I=J").
- Canonical form is upper case. Plaintext and ciphertext contain no other characters.
- Consequence: after decryption every `I` may originally have been an `I` or a `J`.

## 2. The key: a 5 × 5 square

- The key is a permutation of the 25 letters, written row by row into a 5 × 5 grid.
  Row and column indices are 0–4; letter number `n` of the 25-letter key string is at
  row `n div 5`, column `n mod 5`.
- **Keyword construction** ([N]): write the keyword, drop repeated letters (keep the
  first occurrence), replace J by I, then append the remaining letters in alphabetical
  order. Example: keyword `PALMERSTON` → `PALMERSTONBCDFGHIKQUVWXYZ` **(verified)**:

  ```
  P A L M E
  R S T O N
  B C D F G
  H I K Q U
  V W X Y Z
  ```

- The assignment only says "a 5x5 square"; it does **not** say that the square comes
  from a keyword. The attack must therefore work for any of the 25! squares.

### Equivalent squares **(verified)**

Shifting all rows cyclically (row r → row r+1 mod 5) and/or all columns cyclically
gives a square that encrypts **every** text identically, so each key belongs to a group
of **25 equivalent squares**. A solver may legitimately return any of them.
Transposing the square (rows ↔ columns) is **not** equivalent, because the order of
the rectangle rule changes.

| Number | Value |
|---|---|
| All squares, 25! | 15 511 210 043 330 985 984 000 000 ≈ 1.55 × 10²⁵ |
| Different ciphers, 25!/25 | ≈ 6.2 × 10²³ |

Exhaustive search is impossible; the attack is a stochastic search (PLAN.md, ASSUMPTIONS B1).

## 3. Preparing a plaintext for encryption

Needed for our own encryption (tests, synthetic messages, demo). The teacher's
ciphertext was prepared by the teacher; §6 lists what we know about that.

1. Keep letters only, upper case; replace `J` by `I`.
2. Split from left to right into digraphs (pairs). If the two letters of a pair would
   be equal, insert `X` after the first letter and continue from the second one
   ([N]: "dubbele letters wel scheiden van elkaar, vaak door een x tussen te plakken").
3. If one letter is left at the end, append `X` ([N]; [L] slide 18: "Bij oneven aantal
   letters: extra X achteraan").

Only equal letters that fall **inside the same pair** are separated. In the [N] example
`…VILLESDINNERPARTY` the double L falls into one pair (`LL` → `LX`, then `LE`), but the
double N does not: the split is `SD IN NE RP AR TY`, so no X is inserted there
**(verified)**.

Cases the sources do not define (open questions / ASSUMPTIONS A2): a doubled `X`
inside a pair (`XX` — inserting X does not help), and an odd-length text that ends in
`X` (padding gives `XX`).

## 4. Encryption of one digraph **(verified)**

Let the pair be (a, b) with a ≠ b, at positions (r_a, c_a) and (r_b, c_b).

| Case | Rule ([N]) | Formula (all mod 5) |
|---|---|---|
| same row, r_a = r_b | each letter → the letter to its **right** (cyclic) | (r_a, c_a + 1), (r_b, c_b + 1) |
| same column, c_a = c_b | each letter → the letter **below** it (cyclic) | (r_a + 1, c_a), (r_b + 1, c_b) |
| rectangle | the other corners; **first** the corner in the row of the **first** letter | (r_a, c_b), (r_b, c_a) |

## 5. Decryption of one digraph **(verified)**

The inverse rules ([N]: "dezelfde regels, maar dan omgekeerd"):

| Case | Rule | Formula (mod 5) |
|---|---|---|
| same row | letter to the **left** | (r, c − 1) |
| same column | letter **above** | (r − 1, c) |
| rectangle | identical to encryption (the rule is its own inverse) | (r_a, c_b), (r_b, c_a) |

Decryption does **not** remove the inserted X's or restore J's; that is a separate,
optional presentation step (ASSUMPTIONS B5).

### Properties (hold for every square)

- A ciphertext digraph never consists of two equal letters (the rules map different
  positions to different positions).
- `decrypt(encrypt(p)) = p` for every prepared plaintext p (§3), and
  `encrypt(decrypt(c)) = c` for every valid ciphertext c.
- A digraph and its reverse are encrypted to reverses of each other:
  if `ab → xy` then `ba → yx`.

## 6. Golden test vectors (all with the `PALMERSTON` square) **(verified)**

| Source | Plaintext | Digraphs after §3 | Ciphertext |
|---|---|---|---|
| [N] p. 20 | `Lord Granville's dinner party` | `LO RD GR AN VI LX LE SD IN NE RP AR TY` | `MTTBBNESWHTLMPTCUSGNBRPSOX` |
| [L] slide 17 | `WISKUNDE IS LEUK` | `WI SK UN DE IS LE UK` | `AWTIZGGLWCMPHQ` |
| [L] slide 18 | `AARDRIJKSKUNDE OOK` | `AX AR DR IX IK SK UN DE OX OK` | `LWPSBTKWKQTIZGGLTYTQ` |

Notes:

- Slide 18 shows that after J → I the pair `I J` counts as a **doubled letter**
  (`RIJK` → `… IX IK …`; the slide writes `IX JK`, the J becoming I).
- Decrypting the first vector gives `LORDGRANVILXLESDINNERPARTY`: the inserted X stays.
- Single-digraph examples of [N]: `SN → TR` (row), `DK → KX` (column), `ZL → XE`
  (rectangle).

## 7. Facts about the Opgave 2 data **(verified)**

| Item | Value |
|---|---|
| File content | one line, ciphertext only, upper case |
| Length | 3 404 letters = 1 702 digraphs (even) |
| Alphabet | 25 letters, **no J** |
| Digraphs with two equal letters | 0 (consistent with Playfair) |
| Distinct digraphs | 298 of the 600 possible (25 · 24) |
| Index of coincidence | 0.0537 (uniform random 25 letters: 0.040) |
| Language | unknown; one of nl, en, de, fr, es, it ([A]) |
| Key | any 5 × 5 square; not stated to be keyword-based |

## 8. Feasibility measurements (planning prototype, not repository code)

Synthetic messages: ≈ 3 400 letters of Project Gutenberg text (see
LANGUAGE_DATA.md §2), prepared as in §3, encrypted with a random square. The real
ciphertext was **not** attacked.

Search: simulated annealing; mutation = 90 % swap two letters, 5 % swap two rows,
5 % swap two columns; acceptance `exp(Δ/T)`; score = sum of natural-log 4-gram
probabilities (CT2 tables) over the **first 600 letters** only; best key re-scored on
the full text.

| Experiment | Result |
|---|---|
| Geometric schedule, T = 10 → 0.05 (× 0.97 per 2 000 iterations) | **0/3** solved — the search froze in a wrong key |
| Linear schedule, T = 46 → 0 in steps of 0.46, 3 000 iterations per step (300 000 total) | **4/4** solved, 100 % of letters; ≈ 115 s each, one process, Python 3.13 |
| Same, table language ≠ text language (one run each) | de text + nl table, it + fr, es + it: 100 %; nl + en: 94.8 %; fr + en: 18.6 %; de + en: 16.6 % |

Lessons for the design:

- The temperature schedule is the main pitfall; its scale depends on the score units
  (natural log vs log₁₀, sum vs average, number of letters scored).
- Using a related language's table often still works, an unrelated one does not:
  run the search per candidate language (or with restarts) and compare.
- These numbers set expectations only; the student's implementation must be measured
  again (benchmark in the repository).

## 9. Open questions for the teacher (copy to SPEC.md)

1. Is the cipher exactly the course version (right / down / rectangle with the first
   letter's row first; X as separator and as padding)?
2. What was done with a doubled X or with an odd-length text ending in X?
3. Is the plaintext language one of the six, and is it the same for the whole text?
4. Is it acceptable to report the plaintext with the inserted X's and with I for J,
   or is a cleaned-up text expected?
