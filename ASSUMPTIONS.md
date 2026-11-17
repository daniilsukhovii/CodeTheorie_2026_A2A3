# ASSUMPTIONS.md — Opgave 2 (Playfair)

Author: Daniil Sukhovii

Fixed inputs that are not decisions: `docs/PLAYFAIR_MODEL.md` (the cipher) and
`docs/LANGUAGE_DATA.md` (the language statistics).

## Short glossary

| Term | Meaning in this project |
|---|---|
| key square | the 5 × 5 grid of 25 letters (no J) that is the Playfair key |
| digraph | a pair of letters; Playfair encrypts pair by pair |
| prepared plaintext | the plaintext after J → I, X between equal letters of a pair, X at the end if needed |
| equivalent squares | squares that encrypt every text identically (the 25 cyclic row/column shifts) |
| n-gram | a group of n consecutive letters; a 4-gram is also called a quadgram |
| score | how much a letter string looks like real text in a given language (higher = more like text) |
| mutation | a small random change of the key square (for example swapping two letters) |
| simulated annealing | a random search that usually keeps improvements but sometimes accepts a worse key, less often as it "cools down" |
| temperature T | the number that controls how often a worse key is accepted |
| restart | a new, independent run of the search from another random square |

---

## A. Cipher and data

**A1. Cipher rules.** (b) The course variant (PLAYFAIR_MODEL.md §4–5) plus optional
variants (for example the rectangle order swapped), used only if the course variant
fails on the real ciphertext.

**A2. Preparing a plaintext (our own encryption).** (a) Use Q as the filler whenever X
would create `XX`, both for a doubled X inside a pair and for an odd-length text that
ends in X.

**A3. Validating the ciphertext.** (b) Normalise harmless things (case, whitespace),
repair what can be repaired (J → I; drop a last odd letter) and warn.

**A4. Form of the key and how the result is shown.** (c) Canonical form (always rotate
the square so that a fixed rule holds, so different runs give the same output)
(alphabetically from left to right, top to bottom, with A in the top-left corner) plus
keyword recognition (check the 25 equivalent shifts for a tail of unused letters in
alphabetical order).

**A5. Language of the plaintext.** (a) One search per language (6 runs), keep the best.
Final language determination = display options, the user will check them themselves.

**A6. Language tables versus Playfair text.** (a) Use the CT2 tables as they are
(projected to A–Z, LANGUAGE_DATA.md §1.2); no J folding, no modelling of inserted X's.

---

## B. Attack design (student kernels)

**B1. Search method.** (a) Simulated annealing.

**B2. Mutations.** (b) Letter swap + row swap + column swap.

**B3. Temperature schedule.** (a) Linear schedule like the reference point in
PLAYFAIR_MODEL.md §8. The scoring during the search uses only first 600 letters.

**B4. Restarts, stopping and "solved".** (c) Run until the average score per 4-gram
passes a threshold, with a maximum number of (60; originally 80, see DECISIONS S04) runs. A seed is set via a command-line flag
and applies to the entire program.

**B5. Presenting the plaintext (X and J).** (b) Output the prepared plaintext and also a
cleaned version with simple rules (remove X between equal letters of consecutive pairs;
remove a final X), clearly labelled as heuristic.

---

## C. Engineering

**C1. Dependencies.** (a) Standard library only.

**C2. Performance target.** ≤ 20 minutes for the full solve (all languages and
restarts), with parallel processes.

**C3. Command line and output files.** (b) All commands: `encrypt`, `decrypt`, `solve`,
`check`, with the `solve` outputs `key.json`, `plaintext.txt`, `plaintext_clean.txt`,
`runs.csv` and a short summary on the screen.

**C4. Reuse for the other Opgaven.** (a) Shared package from the start (for example
`codetheorie/common/` next to `codetheorie/playfair/`), with a generic annealing loop.

**C5. Independent verification.** (a) Golden vectors only (PLAYFAIR_MODEL.md §6), plus
the check that re-encrypting the found plaintext with the found square gives the
ciphertext back exactly.

---

## D. Trap cases

Unless stated otherwise, the key is the course square from keyword `PALMERSTON`
(`PALMERSTONBCDFGHIKQUVWXYZ`).

1. Encrypt the plaintext `BALLOON`. → `CPTLMTNR`
2. Encrypt the plaintext `TAXXI` (doubled X inside one pair). → `SLYKWK`
3. Encrypt the plaintext `BOX` (odd length, ends in X: `BOX` → `BOXQ`). → `FRYK`
4. Encrypt the plaintext `JIJ` (J becomes I: `III`). → `KWKWKW`
5. Encrypt the plaintext `Één ijsje, a.u.b.!` (accents, lower case, punctuation). →
   Error: `Error: accents, punctuation, numbers are not allowed in plaintext`. 
- Spaces are removed and do not cause an error. Lowercase letters should be replaced with uppercase. Accents, punctuation, numbers = error.

6. Encrypt the empty plaintext `""`. → `""`
7. Decrypt the ciphertext `HERHM` (odd length). → `UPPB` + warning
8. Decrypt the ciphertext `HEJA` (contains J, `HEJA` → `HEIA`). → `UPCW`
9. Decrypt the ciphertext `EEHE` (pair `EE`). → Error
10. Decrypt the ciphertext `he rh ma` (lower case with spaces, `he rh ma` → `HERHMA`). →
    `UPPBLP`
11. Build a square from the keyword `JUPITERJ` (J and repeated letters). →
    `IUPTERABCDFGHKLMNOQSVWXYZ`
12. Use a square given as 24 letters, or with a letter twice, or containing J. → If a
    letter appears more than once, keep only the first occurrence of that letter and
    remove the rest, shifting the text accordingly. If there are fewer than 25
    characters, add the required number of characters from those not yet used, in
    alphabetical order. `J` → `I`.
13. Decrypt `MTTBBNESWHTLMPTCUSGNBRPSOX` with the `PALMERSTON` square shifted one row
    down (an equivalent square). → `LORDGRANVILXLESDINNERPARTY`
14. Run `solve` → display the result of each of the six languages (score and the beginning of the plaintext).
15. Run `solve` where all restarts end in non-equivalent squares with similar scores. →
    Show all options in alphabetical order of squares.
