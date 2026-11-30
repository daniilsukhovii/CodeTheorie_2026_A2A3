# ADFGVX_MODEL.md — Cipher definition for Opgave 3

Status: **fixed input document** (like the assignment text). `docs/SPEC_ADFGVX.md` must
implement this model exactly. Anything this document does not define is listed in §9 as a
point for `dev_notes/ASSUMPTIONS.md`, not something to invent. The teacher will not be asked
further questions; every open point is decided by the student.

Sources:

- [N] Course notes *Codetheorie 2026–2027*, chapter 1: p. 15 (history: ADFGVX = substitution
  followed by a transposition), p. 17 (frequency analysis of a monoalphabetic substitution),
  Example 1.6 "Enkele-kolom-transpositie" (pp. 24–25), Example 1.7 "Dubbele-kolom-transpositie"
  (pp. 25–26), Example 1.8 "ADFGVX product cipher" (p. 26).
- [A] `assignment/instructions.txt` ("OPGAVE 3 (ADFGVX): Eerst versleuteld met een totaal
  willekeurig polyibus-vierkant. Er kunnen dus in deze tekst cijfers voorkomen. Daarna een
  enkele kolomtranspositie met een sleutelwoord met lengte <= 10.") and
  `assignment/03-OPGAVE-adfgvx.txt`.
- [M] International Morse code, Recommendation ITU-R M.1677-1 (2009), for the six codes of §1.

Everything marked **(verified)** was checked during planning with a throw-away prototype that
is **not** part of the repository.

---

## 1. Alphabets and the Morse layer

- **Plaintext symbols:** 36 = the 26 letters `A..Z` and the 10 digits `0..9` ([N]: "elke letter
  of cijfer"; [A]: "Er kunnen dus in deze tekst cijfers voorkomen"). Unlike Playfair, `I` and
  `J` are different symbols; nothing is inserted or padded.
- **Ciphertext letters:** `A D F G V X`, in this order; they label the rows and the columns of
  the square ([N]). [N] notes that these six were chosen because their Morse codes differ
  strongly.
- **Morse codes** ([M]): `A .-`, `D -..`, `F ..-.`, `G --.`, `V ...-`, `X -..-`.
- The Opgave 3 file is written in Morse (§7): codes separated by `/`. Converting Morse to the
  six letters is input handling, not part of the cipher.

## 2. Key part 1: the substitution square (Polybius square, 6 × 6)

- The square is a permutation of the 36 symbols, written row by row; row and column labels are
  `A D F G V X` (index 0–5). Symbol number `n` of the 36-symbol key string is at row
  `n div 6`, column `n mod 6`.
- Each plaintext symbol is replaced by a **digram: first the row label, then the column label**
  ([N]: "digram (rij-kolom-index)").
- Square of [N] Example 1.8, key string `KZWR1F9B6CL5Q7JPGXEVY3AN8ODH02U4ISTM`:

  ```
      A D F G V X
  A   K Z W R 1 F
  D   9 B 6 C L 5
  F   Q 7 J P G X
  G   E V Y 3 A N
  V   8 O D H 0 2
  X   U 4 I S T M
  ```

- [N] uses a fixed agreed table; [A] says the square is "totaal willekeurig" (random). The attack
  must therefore work for any of the 36! ≈ 3.72 × 10⁴¹ squares; there is no keyword for the
  square.

## 3. Key part 2: the transposition key (column order)

- A keyword of length L (1 ≤ L ≤ 10, [A]) gives each column a **position number** ("Plaats"):
  the columns are numbered in the alphabetical order of their keyword letters; **equal letters
  are numbered from left to right** ([N] Example 1.6: "de eerste keer dat de A voorkomt is dit
  plaats 1, de tweede keer plaats 2"). **(verified)**

  | Keyword | Positions |
  |---|---|
  | `OSYMANDIAS` | 7 8 10 5 1 6 3 4 2 9 |
  | `DEUTSCH` | 2 3 7 6 5 1 4 |
  | `AGAMEMNON` | 1 4 2 5 3 6 7 9 8 |
  | `MYCENAE` | 5 7 2 3 6 1 4 |

- Only the order matters: every keyword with the same positions gives the same cipher. The
  attack can recover the order (a permutation of L columns), **not** the keyword itself.
- Number of orders: Σ_{L=1}^{10} L! = 4 037 913.

## 4. Encryption **(verified)**

1. Substitution: replace every plaintext symbol by its digram (§2). The intermediate text
   ("tijdelijke tekst") has length N = 2 × (number of plaintext symbols).
2. Single columnar transposition ([N] Examples 1.6, 1.8): write the intermediate text **row by
   row** under the L columns of the keyword; the last row may be incomplete — it is filled
   from the left, so the empty cells are at the **bottom right** ([N] p. 24: "verschillende
   vakjes rechtsonder leeg"). Then read the columns **from top to bottom**, first the column
   with position 1, then position 2, and so on. The concatenation is the ciphertext.

Column lengths: with N = q·L + r (0 ≤ r < L), the r leftmost columns of the grid (grid
positions 0 … r − 1, **not** position numbers) have q + 1 letters, the others q.

[N] also mentions padding the plaintext with dummy letters to a multiple of five or of the key
length (p. 25). [A] says nothing about padding; §7 shows that the Opgave 3 data are not padded
to either.

## 5. Decryption **(verified)**

1. From N and L compute the column lengths (§4) ([N] p. 24–25: "eerst even tellen hoeveel
   letters de ciphertext heeft zodat we weten hoeveel vakjes er leeg zijn gebleven").
2. Cut the ciphertext into L pieces in the order of the position numbers, each piece as long
   as its column; put each piece in its grid column; read the grid row by row.
3. Split the intermediate text into digrams (row label, column label) and look each up in the
   square.

### Properties (hold for every key)

- `decrypt(encrypt(p)) = p` for every plaintext p over the 36 symbols, and for every L, N
  (including N < L and N a multiple of L).
- The ciphertext is a permutation of the intermediate text: the letter counts are the same.
  The ciphertext length is even.
- The transposition alone is a permutation of positions that depends only on N and the order:
  `untranspose(transpose(t)) = t` for any string t.
- L = 1 (and the identity order) leaves the intermediate text unchanged.

### Equivalent keys **(verified)**

- **Even L:** transposing the square (rows ↔ columns) and at the same time swapping the grid
  columns 2j ↔ 2j + 1 in the order gives **identical** ciphertexts for every plaintext: each
  key belongs to a pair of equivalent keys. (Checked on 300 random keys with L ∈ {2, 4, 6, 8,
  10} and several lengths.)
- **Odd L:** a digram can straddle two rows; no such equivalence (checked for L = 5).

## 6. Golden test vectors **(verified)**

| Source | Plaintext / input | Key | Result |
|---|---|---|---|
| [N] Ex. 1.8 substitution | `PRODUCTCIPHERS` | square of §2 | intermediate `FGAGVDVFXADGXVDGXFFGVGGAAGXG` |
| [N] Ex. 1.8 full | `PRODUCTCIPHERS` | square of §2, keyword `DEUTSCH` | `DXGXFFDGGXGGVVVGVGFGGDFAAAXA` (see note) |
| [N] Ex. 1.6 transposition only, irregular (28 letters, L = 10) | `COMPANYHASREACHEDPRIMARYGOAL` | `OSYMANDIAS` | `AHGARYDAHPLPCYNEOCRMOEASIMAR` |
| [N] Ex. 1.7 two transpositions (for the transposition kernels only) | `SENDARMOUREDCARTOHEADQUARTERSJ` | `AGAMEMNON`, then `MYCENAE` | after the first: `SRERNDDJAAUEEASDCQRRAMTRUHEOOT`; final `DEREEACRRUQUDAAOSJSMONERHRADTT` |

Notes:

- **Misprint in [N] p. 26:** the printed ciphertext of Example 1.8 is
  `DXGX FFDG GXGG VVVG VGFG CDFA AAXA`. The sixth group must be `GDFA` (the column with
  position 6, keyword letter T, reads G D F A from top to bottom); `C` is not an ADFGVX letter.
  The table above uses the corrected value.
- [N] groups ciphertexts in blocks of five (1.6, 1.7) or four (1.8); the groups carry no
  meaning.
- Example 1.6 has L = 10 and two empty cells at the bottom right: the columns with grid
  positions 8 and 9 (positions 2 and 9) have 2 letters, the others 3.

## 7. Facts about the Opgave 3 data **(verified)**

| Item | Value |
|---|---|
| File content | one line, 14 096 characters: only `.`, `-`, `/`; no whitespace |
| Morse tokens | separated by `/`; the file ends with `/` (one empty token at the end) |
| Tokens | 3 466, every one of them one of the six codes of §1 |
| Ciphertext length N | 3 466 letters → **1 733** plaintext symbols |
| Letter counts | A 1 196, D 650, F 621, V 423, X 384, G 192 |
| N mod 5 | 1 (not padded to a multiple of five) |
| N mod L for L = 1 … 10 | 0, 0, 1, 2, 1, 4, 1, 2, 1, 6 → for every L ≥ 3 the last row is incomplete |
| Language | unknown; one of nl, en, de, fr, es, it ([A]) |
| Digits in the plaintext | unknown ([A]: "kunnen … voorkomen") |

The ciphertext was **not** attacked during planning, and no key-dependent statistic (key
length, digram counts) was computed on it.

## 8. Feasibility measurements (planning prototype, not repository code)

Synthetic messages: 1 733 letters of the committed fixtures (`tests/fixtures/text_*.txt`,
no digits), random square, random order with L = 5 … 10, encrypted as in §4. One process,
Python 3.14, the planning sandbox (slower than the development machine).

**Phase 1 — the transposition, without knowing the square.** A wrong order breaks the digrams;
the right order restores the digrams of a monoalphabetic substitution of real text ([N] p. 17).
Statistics that do not depend on the square:

| Score | Result |
|---|---|
| IoC of the digrams (36 symbols), `Σ n_i(n_i − 1) / (n(n − 1))` | right order 0.061 – 0.094, best wrong L ≤ 0.05: **finds L every time** (18/18), but not the order of the pairs of columns (for even L any order of the column pairs keeps the digrams) |
| same + 1.0 × IoC of consecutive digram pairs (bigrams of symbols) | also fixes the order of the pairs |

Search over orders (greedy hill climbing, first improvement; moves: swap two columns, move one
column, swap two adjacent blocks of two columns, move a block of two columns):

| Restarts | Reached the true score |
|---|---|
| 5 | L = 6: 12/12; L = 8: 6/12; L = 9: 3/12; L = 10: 4/12 |
| 40 | L = 7, 8, 9, 10: 12/12 each; mean 5.8 / 8.8 / 13.9 / 20.8 s |
| simulated annealing, 10 000 – 30 000 iterations, one run | L = 10: 0 – 2 of 8 — worse than restarts |

With even L the second key of §5 "Equivalent keys" has the same score (same plaintext). Once
(es, L = 6) another order with the same score gave the plaintext **rotated by one symbol** (the
first symbol at the end); the 4-gram score cannot tell them apart.

**Phase 2 — the square (a substitution of 36 symbols), per language.** Simulated annealing;
mutation = swap two symbols of the key; score = sum of natural-log 4-gram probabilities (CT2,
A–Z) over the whole text; linear schedule T = 20 → 0 in 100 steps, 60 000 iterations; initial
key by frequency rank; ≈ 12 s per run.

| Experiment | Result (average nats per 4-gram) |
|---|---|
| right transposition, right language | −9.2 … −9.8; 100 % of the letters in 11 of 12 runs; once 84 % (−10.3, not converged) |
| wrong transposition, right language | −11.5 … −14.3 |
| right transposition, wrong language table | −11.2 … −12.9 |
| digits scored with a penalty of −12 per digit | the search hid letters in digits (5–27 % correct) |
| digits scored with a penalty of −60 per digit | no digits used, as above |

End to end (phase 1 for every L with 3 restarts, 40 more restarts at the best L, then phase 2
in the right language): 10/12 exact, 1 rotated by one symbol, 1 partial. ≈ 6 – 23 s for phase 1
and ≈ 12 s per language for phase 2.

Lessons for the design:

- Two phases work and need only the shared scorer and annealing loop for phase 2.
- The order needs a statistic that sees the order of the digrams, not only the digrams.
- Restarts are cheap and necessary for L ≥ 8; a run can be judged by the phase-2 score.
- The Playfair threshold −11.5 is too loose here: correct text scored with a wrong table
  reached −11.2. In these samples a value near −10.5 separates.
- Digits need an explicit rule, or the search exploits them.
- These numbers set expectations only; the student's implementation must be measured again.

## 9. Points the sources leave open (decide in `dev_notes/ASSUMPTIONS.md`, Opgave 3)

1. Digits in the plaintext: allowed in our own encryption? How are they scored in phase 2?
2. Form of a transposition key on the command line (keyword and/or position numbers) and how a
   found order is shown (positions; a keyword cannot be recovered).
3. Validation of the input: Morse format details (separator, trailing `/`, whitespace,
   unknown codes), letters other than ADFGVX, odd length, lower case.
4. Range of L searched (1 … 10 or 2 … 10) and whether several candidate orders go to phase 2.
5. "Solved" threshold and stopping for Opgave 3.
6. What to do with the equivalent key (even L) and with a plaintext rotated by one symbol.
7. Whether the plaintext is cleaned up or shown as is (there is no filler).
