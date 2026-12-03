# ASSUMPTIONS.md — Opgave 2 (Playfair) and Opgave 3 (ADFGVX)

Author: Daniil Sukhovii

Fixed inputs that are not decisions: `docs/PLAYFAIR_MODEL.md` (the cipher),
`docs/ADFGVX_MODEL.md` and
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

Decision: (a). Final language determination = display options, the user will check them themselves.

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

Decision: (a). The scoring during the search uses only first 600 letters.

***
## B4 — Restarts, stopping and "solved"

Date: 2026-11-16; changed 2026-11-17 (DECISIONS S04)

Who: Daniil Sukhovii

Context: B. Attack design (student kernels)

Options: (c) Run until the average score per 4-gram
passes a threshold, with a maximum number of (60; originally 80, see DECISIONS S04) runs.

Decision: (c). A seed is set via a command-line flag and applies to the entire program.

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
## Opgave 3 (ADFGVX) — how to fill in these entries

Written as a template on 2026-11-30 (planning, Claude). The student fills in "Date", "Who"
and "Decision" (an option index, or an own variant described under "Analysis") and may add
"Analysis". The IDs start with X (XA = cipher and data, XB = attack design, XC = engineering,
XD = trap cases in `dev_notes/TRAPCASES.md`) and are cited as `[S XB3]`. "(lowest effort)"
marks the option that needs the least own code; "(prototype)" marks what was measured in
`docs/ADFGVX_MODEL.md §8`. The teacher will not be asked further questions: where the sources
are silent, the choice here is final.

***
## XA1 — Cipher model

Date: 2026-11-30

Who: Daniil Sukhovii

Context: XA. Cipher and data. `docs/ADFGVX_MODEL.md §2–§5` fixes the course model: digram =
row label then column label; one columnar transposition, rows filled from the left, empty
cells at the bottom right, columns read by position number, equal keyword letters numbered
from left to right.

Options: (a) The course model only (lowest effort). Writing the digram as column-then-row
needs no separate variant: it is the same as the transposed square, which the attack finds
anyway.
(b) The course model, plus variants (for example empty cells at the bottom left, or columns
read in reverse order), tried only if (a) does not give a readable text.

Decision: (a)

***
## XA2 — Plaintext for our own encryption

Date: 2026-11-30

Who: Daniil Sukhovii

Context: XA. Cipher and data. Needed for `encrypt`, tests and synthetic messages. The square
contains A–Z and 0–9; the Playfair rule [S D5] rejected accents, punctuation and digits.

Options: (a) Letters and digits are allowed; whitespace is removed; lower case a–z becomes
upper case; anything else (accents, punctuation) is an error, as in [S D5] (lowest effort:
reuses `src/common/text.py`).
(b) As (a), but punctuation is removed silently.
(c) Letters only; digits are an error.

Decision: (b), punctuation is removed silently.

***
## XA3 — Ciphertext format

Date: 2026-11-30

Who: Daniil Sukhovii

Context: XA. Cipher and data. The Opgave 3 file is Morse code (`docs/ADFGVX_MODEL.md §7`);
the course examples and our tests use the letters ADFGVX.

Options: (a) Detect the format automatically: an input that consists only of `.`, `-`, `/`
and whitespace is Morse; otherwise it must be ADFGVX letters (lowest effort for the user).
(b) Letters by default; Morse only with an explicit option (for example `--morse`).
(c) Letters only; a separate command converts Morse to letters.

Decision: (a)

***
## XA4 — Validating the ciphertext

Date: 2026-11-30; changed 2026-12-01 (SPEC_ADFGVX QX16)

Who: Daniil Sukhovii

Context: XA. Cipher and data. Compare [S A3] (Playfair: normalise and repair, then warn).
Possible defects: whitespace, lower case, an empty Morse token (`//`, or the `/` at the end
of the Opgave 3 file), an unknown Morse code, a letter other than ADFGVX, an odd number of
letters.

Options: (a) Strict: everything except whitespace and the single `/` at the end is an
error, with the position of the first defect.
(b) Normalise the harmless things (whitespace, case, empty tokens) silently or with a
warning; an unknown code, a foreign letter or an odd length is an error (lowest effort).
(c) As (b), but an odd length is repaired by dropping the last letter, with a warning.

Decision: (b) with a warning; an unknown code, a foreign letter or an odd length is an error.

Note (2026-12-01, answer QX16 of docs/SPEC_ADFGVX.md §16): Treat a single final `/` as a
terminator and accept it silently. Issue warnings only for `//`, a leading `/`, and spaces.
Trap XD11 still issues a warning in this case because it contains `//` and spaces.

Note (2026-12-01, decision E2 of prompts/07_adfgvx_infrastructure.md): leading and trailing
whitespace of a Morse input is ignored silently in both modes; whitespace inside the input
gives the warning.

Note (2026-12-02, prompt 12, decision S08 of dev_notes/DECISIONS.md, AUD3-11): the same holds
for a LETTERS ciphertext: leading and trailing whitespace is removed silently; whitespace
between the first and the last non-whitespace character still gives the warning.

***
## XA5 — Form of the transposition key

Date: 2026-11-30

Who: Daniil Sukhovii

Context: XA. Cipher and data. [N] gives the key as a keyword (`DEUTSCH`, `OSYMANDIAS`); the
attack finds only the column order (positions), never the keyword
(`docs/ADFGVX_MODEL.md §3`).

Options: (a) Input: a keyword of 1–10 letters A–Z (positions as in §3). Output of `solve`: the
positions, for example `2 3 7 6 5 1 4` (lowest effort).
(b) Input: a keyword or a list of positions. Output: the positions, plus one keyword with the
same order made of the letters A, B, C, … (for example `BCGFEAD` for `2 3 7 6 5 1 4`), so
that the found key can be given back to `decrypt`.
(c) As (b), and lower-case keywords are accepted.

Decision: (c) and display a warning about it.

***
## XA6 — Form of the square

Date: 2026-11-30

Who: Daniil Sukhovii

Context: XA. Cipher and data. A square is a string of the 36 symbols, row by row
(`docs/ADFGVX_MODEL.md §2`). Compare [S D12] (Playfair: repair an incomplete square).

Options: (a) Exactly 36 different symbols A–Z, 0–9 (case-insensitive); anything else is an
error (lowest effort).
(b) Repair as in [S D12]: keep the first occurrence of a repeated symbol, append the missing
symbols in the order A–Z then 0–9, and warn.

Decision: (b). Lowercase letters are converted to uppercase with a warning.

***
## XA7 — Language of the plaintext

Date: 2026-11-30

Who: Daniil Sukhovii

Context: XA. Cipher and data. Phase 1 (transposition) does not depend on the language;
phase 2 (substitution) needs a language table. Compare [S A5].

Options: (a) As [S A5]: one phase-2 search per language (six), keep the best, display all
(lowest effort: the Playfair orchestration does this already).
(b) Choose the language once from the letter frequencies of the phase-1 result, then search
only that language.

Decision: (a)

***
## XA8 — Digits in the plaintext and in the score

Date: 2026-11-30; changed 2026-12-01 (SPEC_ADFGVX QX03); changed 2026-12-02 (S05)

Who: Daniil Sukhovii

Context: XA. Cipher and data. [A]: digits can occur. The CT2 tables cover A–Z only. In the
prototype a weak penalty for digits let the search map letters to digits, which removes
4-grams from the score and makes it look better (`docs/ADFGVX_MODEL.md §8`). The shared
`ngram_score` (K08) accepts A–Z only.

Options: (a) A digit breaks the chain of 4-grams and costs a fixed penalty P per digit; P lies
between 4 × a typical 4-gram score of real text (≈ −40 nats) and 4 × the 4-gram floor
(≈ −80 nats; −74 … −93 per table) (prototype: −60 nats), so that the search uses digits
only for symbols that are really rare (prototype).
(b) Restrict the key: the 26 most frequent symbols of the text are always letters; digits can
only be given to the remaining symbols (no penalty needed).
(c) Assume that the plaintext has no digits: the key maps symbols to letters only; a 27th
symbol or more is reported as an error or as "?".
(d) Model digits in the language score (needs new tables; high effort).

Note (2026-12-02, prompt 12): option (b) says "(no penalty needed)"; the decision keeps a
penalty in (b) (default P = −60, decision S06): within a run P does not steer the search,
but it separates the runs of different candidates. The option text is kept as written.

Analysis: One isolated digit removes at most four 4-grams, so it pays off only where the
letter's four 4-grams sum to less than P.
With P ≥ 4 × the floor (P less negative than ≈ −80), digits are not forced out completely:
a really rare symbol can still become a digit. With P ≥ 4 × a typical 4-gram (P closer to 0 than ≈ −40),
ordinary letters would be hidden in digits.
Hence P must lie between the two bounds, 4 × the floor < P < 4 × a typical 4-gram (≈ −80 < P < −40); the default P = −60 does.
Confirmed consequence: the score depends only on the number of digits, so the values of the
digits cannot be identified (the digits in the output are an arbitrary permutation of the
true ones), and their positions only partly.
Not chosen: scoring every 4-gram that contains a digit as a constant c = −15 nats (= −60 / 4).

Decision: (b) with the default P = −60 (decisions S05 and S06, 2026-12-02).
Originally (2026-11-30): (a), The default value is P = -60;
the additional flag option allows users to specify their own value;
this is intended for cases where the assumed penalty value is incorrect.

Note (2026-12-02, decision S05 of dev_notes/DECISIONS.md): changed from (a) to (b); see S05.
Note (2026-12-02, decision S06 of dev_notes/DECISIONS.md): the penalty stays part of (b) with
the default P = −60 again; it does not steer the search but separates runs of different
candidates; see S06.

***
## XA9 — Padding

Date: 2026-11-30

Who: Daniil Sukhovii

Context: XA. Cipher and data. [N] mentions dummy letters up to a multiple of five or of the
key length. The Opgave 3 ciphertext has 3 466 letters: not a multiple of five, and for every
L ≥ 3 not a multiple of L (`docs/ADFGVX_MODEL.md §7`).

Options: (a) No padding model: incomplete last rows are normal (lowest effort).
(b) Allow a few dummy symbols at the end of the plaintext and leave them out of the score.

Decision: (a)

***
## XB1 — Search method

Date: 2026-11-30

Who: Daniil Sukhovii

Context: XB. Attack design (student kernels). The key has two parts: the column order
(≤ 4 037 913 possibilities) and the square (36! possibilities).

Options: (a) Two phases: first the order with a statistic that does not depend on the square,
then the square per language with simulated annealing and 4-gram scores, reusing the shared
kernels K08 and K16–K18 (prototype; lowest effort for phase 2).
(b) One joint search over order and square (much slower: every change of the order needs a
new phase-2 search).

Decision: (a)

***
## XB2 — Phase-1 score (transposition)

Date: 2026-11-30

Who: Daniil Sukhovii

Context: XB. Attack design. With the right order the digrams form a monoalphabetic
substitution of real text ([N] p. 17), so statistics that do not depend on the square can be
used. The IoC of the digrams finds the key length and which columns form pairs, but not the
order of the pairs of columns (`docs/ADFGVX_MODEL.md §8`).

Options: (a) IoC of the digrams + λ × IoC of consecutive digram pairs (bigrams of symbols),
λ = 1 (prototype).
(b) IoC of the digrams only, and try all orders of the column pairs in phase 2 (for even L at
most (L/2)! = 120 candidates, each a phase-2 search; slow).
(c) Another statistic (for example the sum of squared digram frequencies, or a chi-square
against the language's letter frequencies); state it under Analysis.

Decision: (a)

***
## XB3 — Phase-1 search

Date: 2026-11-30

Who: Daniil Sukhovii

Context: XB. Attack design. Search over the orders of one key length L.

Options: (a) Greedy hill climbing with restarts; moves: swap two columns, move one column,
swap two adjacent blocks of two columns, move a block of two columns; R restarts per L
(prototype: R = 40 reached the true score 48/48 for L = 7–10; R = 5 was not enough).
(b) Simulated annealing with the shared loop K18 (prototype: worse at L = 10).
(c) Exhaustive for small L (8! = 40 320 orders), hill climbing as (a) for L = 9 and 10.

Decision: (a), R = 60.

***
## XB4 — Key lengths and candidates for phase 2

Date: 2026-11-30

Who: Daniil Sukhovii

Context: XB. Attack design. [A]: keyword length ≤ 10. L = 1 means no transposition.

Options: (a) Search L = 1 … 10; the best (L, order) goes to phase 2 (lowest effort;
prototype: the right L had the best score 18/18).
(b) As (a), but the best order of each of the k best key lengths goes to phase 2 (more
robust, k times slower phase 2).
(c) L = 2 … 10 only.

Decision: (b). round = one pass for each pair (candidate, language), that is, k × 6 passes

***
## XB5 — Phase-2 search (substitution)

Date: 2026-11-30

Who: Daniil Sukhovii

Context: XB. Attack design. The square is a substitution of 36 symbols. Score units differ
from Playfair: the score is summed over the whole text (≈ 1 730 4-grams) instead of 600
letters, so the temperature scale differs too.

Options: (a) Simulated annealing with the shared K18; mutation: swap two symbols of the key;
score: sum of natural-log 4-gram probabilities over the whole text; linear schedule
T = 20 → 0 in 100 steps of 600 iterations; initial key by frequency rank (prototype: ≈ 12 s
per run, 11/12 runs complete).
(b) As (a), but scoring only the first S symbols during the search (faster; choose S).
(c) Hill climbing with restarts instead of annealing.

Decision: (a)

***
## XB6 — Restarts, stopping and "solved"

Date: 2026-11-30

Who: Daniil Sukhovii

Context: XB. Attack design. Compare [S B4] (Playfair: threshold −11.5, rounds of one run per
language, max 60 runs, one seed for the whole program). Prototype: right text −9.2 … −9.8,
right text with a wrong table −11.2 … −12.9, wrong transposition −11.5 … −14.3: the Playfair
threshold is too loose here.

Options: (a) Phase 1 once (with the restarts of XB3); then phase-2 rounds of one run per
language, as in Playfair: stop at the end of the first round with a run above a threshold T
(prototype suggests T ≈ −10.5), at most M runs; one seed for the whole program (lowest
effort: reuses the round-based orchestration).
(b) As (a), and if no run is solved after M runs, repeat phase 1 with the next-best key length
or new restarts.
(c) Use the Playfair value −11.5 unchanged.

Decision: (a). T −10.5, M = 60.

***
## XB7 — Equivalent keys and a rotated plaintext

Date: 2026-11-30

Who: Daniil Sukhovii

Context: XB. Attack design. For even L two keys give the same ciphertext and the same
plaintext (`docs/ADFGVX_MODEL.md §5`). Once, the prototype found an order with the same score
whose plaintext is rotated by one symbol (first symbol at the end).

Options: (a) Report the key as found; say in the README and the report that an equivalent
key exists for even L (lowest effort).
(b) Choose one of the two equivalent keys by a fixed rule (for example the order whose first
position is in an even grid column) so that every run reports the same key.
(c) Also try the rotations of the found order and keep the one with the best full score;
otherwise show the result as is and mark the first and last symbol as uncertain.

Decision: (a)

***
## XB8 — Presenting the plaintext

Date: 2026-11-30

Who: Daniil Sukhovii

Context: XB. Attack design. ADFGVX inserts nothing (no filler) and keeps I and J apart.

Options: (a) Output the plaintext as decrypted, digits included; no clean-up (lowest
effort).
(b) As (a), plus the square as a 6 × 6 table with the labels A D F G V X and the positions of
the transposition key.

Decision: (b). “clean-up” as a separate file version, solely for the user's convenience; not intended to be accurate.

***
## XC1 — Dependencies

Date: 2026-11-30

Who: Daniil Sukhovii

Context: XC. Engineering. Compare [S C1].

Options: (a) Standard library only, as [S C1] (lowest effort).
(b) numpy for the phase-1 statistic.

Analysis: numpy is only required for Phase 1 statistics as an optional dependency; Assignment 2 has no dependencies.
wordninja is a flag option (disabled by default); wordninja: English model only, used for every language; its purpose is to attempt—even if not perfectly—to split the text into words that can theoretically be read.

Decision: (b) + wordninja.

Note (2026-12-02, prompt 12, decision S08 of dev_notes/DECISIONS.md, AUD3-4): numpy is used
by the phase-2 kernel K41 (`search_substitution`), not by the phase-1 statistic; numpy is
allowed in the `solve` kernels K27–K29 and K41 (imported inside the function body, D30);
today only K41 uses it.

***
## XC2 — Performance target

Date: 2026-11-30

Who: Daniil Sukhovii

Context: XC. Engineering. Compare [S C2] (≤ 20 minutes). Prototype, one process in a slower
sandbox: phase 1 for all L with 40 restarts at the best L ≈ 1 minute; phase 2 ≈ 12 s per
language and run.

Options: (a) ≤ 20 minutes for a full solve, with parallel processes, as [S C2].
(b) ≤ 10 minutes.
(c) No target; measure and report.

Decision: (a)

***
## XC3 — Command line and output files

Date: 2026-11-30

Who: Daniil Sukhovii

Context: XC. Engineering. Compare [S C3]. The Playfair program is `python -m src.playfair`.

Options: (a) A separate package `src/adfgvx/` run with `python -m src.adfgvx`, commands
`encrypt`, `decrypt`, `solve`, `check`; `solve` writes `key.json`, `plaintext.txt`,
`runs.csv` and a short summary, as Playfair (lowest effort: same conventions).
(b) As (a), plus a command `morse` that converts between Morse and letters.

Decision: (b)

***
## XC4 — Where the new code goes

Date: 2026-11-30

Who: Daniil Sukhovii

Context: XC. Engineering. Compare [S C4]. Opgave 1 (also a columnar transposition) is not
planned, because only two Opgaven are done.

Options: (a) Everything new in `src/adfgvx/`; reuse `src/common/` as it is (scoring,
annealing, orchestration, language data, CLI conventions) (lowest effort).
(b) The columnar transposition and its search in `src/common/`, so that they could serve
Opgave 1 later.

Decision: (b)

***
## XC5 — Independent verification

Date: 2026-11-30

Who: Daniil Sukhovii

Context: XC. Engineering. Compare [S C5].

Options: (a) Golden vectors only (`docs/ADFGVX_MODEL.md §6`), plus the check that
re-encrypting the found plaintext with the found key gives the ciphertext back exactly, as
[S C5] (lowest effort).

Decision: (a)

Note (2026-12-02, prompt 12, decision S08 of dev_notes/DECISIONS.md, AUD3-9): three
validators in tests/adfgvx/test_phase2.py are allowed as independent validators: the digram
counts (`digram_counts`), the K37 forbidden-pair condition, and the K38 letter order.

***
## XD. Trap cases

The trap cases of Opgave 3 are XD1–XD15 in `dev_notes/TRAPCASES.md`.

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
