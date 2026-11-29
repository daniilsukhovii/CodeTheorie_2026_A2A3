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

***
## A1 — Cipher rules

Date: 2026-11-16

Who: Daniil Sukhovii

Context: A. Cipher and data

Options: (b) The course variant (PLAYFAIR_MODEL.md §4–5) plus optional
variants (for example the rectangle order swapped), used only if the course variant
fails on the real ciphertext.

Decision: (b)

***
## A2 — Preparing a plaintext (our own encryption)

Date: 2026-11-16

Who: Daniil Sukhovii

Context: A. Cipher and data

Options: (a) Use Q as the filler whenever X
would create `XX`, both for a doubled X inside a pair and for an odd-length text that
ends in X.

Decision: (a)

***
## A3 — Validating the ciphertext

Date: 2026-11-16

Who: Daniil Sukhovii

Context: A. Cipher and data

Options: (b) Normalise harmless things (case, whitespace),
repair what can be repaired (J → I; drop a last odd letter) and warn.

Decision: (b)

***
## A4 — Form of the key and how the result is shown

Date: 2026-11-16

Who: Daniil Sukhovii

Context: A. Cipher and data

Options: (c) Canonical form (always rotate
the square so that a fixed rule holds, so different runs give the same output)
(alphabetically from left to right, top to bottom, with A in the top-left corner) plus
keyword recognition (check the 25 equivalent shifts for a tail of unused letters in
alphabetical order).

Decision: (c)

***
## A5 — Language of the plaintext

Date: 2026-11-16

Who: Daniil Sukhovii

Context: A. Cipher and data

Options: (a) One search per language (6 runs), keep the best.

Analysis: Final language determination = display options, the user will check them themselves.

Decision: (a)

***
## A6 — Language tables versus Playfair text

Date: 2026-11-16

Who: Daniil Sukhovii

Context: A. Cipher and data

Options: (a) Use the CT2 tables as they are
(projected to A–Z, LANGUAGE_DATA.md §1.2); no J folding, no modelling of inserted X's.

Decision: (a)

***
## B1 — Search method

Date: 2026-11-16

Who: Daniil Sukhovii

Context: B. Attack design (student kernels)

Options: (a) Simulated annealing.

Decision: (a)

***
## B2 — Mutations

Date: 2026-11-16

Who: Daniil Sukhovii

Context: B. Attack design (student kernels)

Options: (b) Letter swap + row swap + column swap.

Decision: (b)

***
## B3 — Temperature schedule

Date: 2026-11-16

Who: Daniil Sukhovii

Context: B. Attack design (student kernels)

Options: (a) Linear schedule like the reference point in
PLAYFAIR_MODEL.md §8.

Analysis: The scoring during the search uses only first 600 letters.

Decision: (a)

***
## B4 — Restarts, stopping and "solved"

Date: 2026-11-16; changed 2026-11-17 (DECISIONS S04)

Who: Daniil Sukhovii

Context: B. Attack design (student kernels)

Options: (c) Run until the average score per 4-gram
passes a threshold, with a maximum number of (60; originally 80, see DECISIONS S04) runs.

Analysis: A seed is set via a command-line flag
and applies to the entire program.

Decision: (c)

***
## B5 — Presenting the plaintext (X and J)

Date: 2026-11-16

Who: Daniil Sukhovii

Context: B. Attack design (student kernels)

Options: (b) Output the prepared plaintext and also a
cleaned version with simple rules (remove X between equal letters of consecutive pairs;
remove a final X), clearly labelled as heuristic.

Decision: (b)

***
## C1 — Dependencies

Date: 2026-11-16

Who: Daniil Sukhovii

Context: C. Engineering

Options: (a) Standard library only.

Decision: (a)

***
## C2 — Performance target

Date: 2026-11-16

Who: Daniil Sukhovii

Context: C. Engineering

Options: —

Decision: ≤ 20 minutes for the full solve (all languages and
restarts), with parallel processes.

***
## C3 — Command line and output files

Date: 2026-11-16

Who: Daniil Sukhovii

Context: C. Engineering

Options: (b) All commands: `encrypt`, `decrypt`, `solve`,
`check`, with the `solve` outputs `key.json`, `plaintext.txt`, `plaintext_clean.txt`,
`runs.csv` and a short summary on the screen.

Decision: (b)

***
## C4 — Reuse for the other Opgaven

Date: 2026-11-16

Who: Daniil Sukhovii

Context: C. Engineering

Options: (a) Shared package from the start (for example
`codetheorie/common/` next to `codetheorie/playfair/`), with a generic annealing loop.

Decision: (a)

***
## C5 — Independent verification

Date: 2026-11-16

Who: Daniil Sukhovii

Context: C. Engineering

Options: (a) Golden vectors only (PLAYFAIR_MODEL.md §6), plus
the check that re-encrypting the found plaintext with the found square gives the
ciphertext back exactly.

Decision: (a)

***
## D. Trap cases

Moved to `dev_notes/TRAPCASES.md` on 2026-11-29 (WDD-A1 template); the IDs D1–D15
and the references `[S D#]` are unchanged.

***
## A-999 — <Short name>

<This is a template and should remain at the bottom of the file, but not be presented in tables.>

Date: <Last modified date.>

Who: <The name of the person or persons filling this out.>

Context: <The context in which assumptions and choices occur.>

Options: <Description of possible solutions and assumptions.
Should be indexed for quick reference.>

Analysis: <Optional.
An explanation of why a particular option was chosen.
You can also describe an option that was not named here.>

Decision: <Quick confirmation: option index, or custom variant from Analysis.>

***
