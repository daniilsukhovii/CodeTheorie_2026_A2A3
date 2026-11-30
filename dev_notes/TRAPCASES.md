# Trap cases

Trap cases D1–D15, moved from ASSUMPTIONS.md §D on 2026-11-29 (WDD-A1 template). They
keep their IDs and are cited as `[S D#]` (source [S], CLAUDE.md). Context lines are the
short descriptions of SPEC.md §14.

Unless stated otherwise, the key is the course square from keyword `PALMERSTON`
(`PALMERSTONBCDFGHIKQUVWXYZ`).

***
## D1 — Encrypt `BALLOON`

Date: 2026-11-16

Who: Daniil Sukhovii

Context: encryption traps (D1–D4)

In/Precondition: Encrypt the plaintext `BALLOON`.

Out/Postcondition: `CPTLMTNR`

***
## D2 — Encrypt `TAXXI`

Date: 2026-11-16

Who: Daniil Sukhovii

Context: encryption traps (D1–D4)

In/Precondition: Encrypt the plaintext `TAXXI` (doubled X inside one pair).

Out/Postcondition: `SLYKWK`

***
## D3 — Encrypt `BOX`

Date: 2026-11-16

Who: Daniil Sukhovii

Context: encryption traps (D1–D4)

In/Precondition: Encrypt the plaintext `BOX` (odd length, ends in X: `BOX` → `BOXQ`).

Out/Postcondition: `FRYK`

***
## D4 — Encrypt `JIJ`

Date: 2026-11-16

Who: Daniil Sukhovii

Context: encryption traps (D1–D4)

In/Precondition: Encrypt the plaintext `JIJ` (J becomes I: `III`).

Out/Postcondition: `KWKWKW`

***
## D5 — Encrypt `Één ijsje, a.u.b.!`

Date: 2026-11-16

Who: Daniil Sukhovii

Context: plaintext character rules and exact error

In/Precondition: Encrypt the plaintext `Één ijsje, a.u.b.!` (accents, lower case, punctuation).

Out/Postcondition: Error: `Error: accents, punctuation, numbers are not allowed in plaintext`.
- Spaces are removed and do not cause an error. Lowercase letters should be replaced with uppercase. Accents, punctuation, numbers = error.

***
## D6 — Encrypt the empty plaintext

Date: 2026-11-16

Who: Daniil Sukhovii

Context: empty plaintext

In/Precondition: Encrypt the empty plaintext `""`.

Out/Postcondition: `""`

***
## D7 — Decrypt `HERHM`

Date: 2026-11-16

Who: Daniil Sukhovii

Context: ciphertext traps (D7–D10)

In/Precondition: Decrypt the ciphertext `HERHM` (odd length).

Out/Postcondition: `UPPB` + warning

***
## D8 — Decrypt `HEJA`

Date: 2026-11-16

Who: Daniil Sukhovii

Context: ciphertext traps (D7–D10)

In/Precondition: Decrypt the ciphertext `HEJA` (contains J, `HEJA` → `HEIA`).

Out/Postcondition: `UPCW`

***
## D9 — Decrypt `EEHE`

Date: 2026-11-16

Who: Daniil Sukhovii

Context: ciphertext traps (D7–D10)

In/Precondition: Decrypt the ciphertext `EEHE` (pair `EE`).

Out/Postcondition: Error

***
## D10 — Decrypt `he rh ma`

Date: 2026-11-16

Who: Daniil Sukhovii

Context: ciphertext traps (D7–D10)

In/Precondition: Decrypt the ciphertext `he rh ma` (lower case with spaces, `he rh ma` → `HERHMA`).

Out/Postcondition: `UPPBLP`

***
## D11 — Square from the keyword `JUPITERJ`

Date: 2026-11-16

Who: Daniil Sukhovii

Context: keyword / key normalisation (D11–D12)

In/Precondition: Build a square from the keyword `JUPITERJ` (J and repeated letters).

Out/Postcondition: `IUPTERABCDFGHKLMNOQSVWXYZ`

***
## D12 — Square of 24 letters, a repeated letter or J

Date: 2026-11-16

Who: Daniil Sukhovii

Context: keyword / key normalisation (D11–D12)

In/Precondition: Use a square given as 24 letters, or with a letter twice, or containing J.

Out/Postcondition: If a
letter appears more than once, keep only the first occurrence of that letter and
remove the rest, shifting the text accordingly. If there are fewer than 25
characters, add the required number of characters from those not yet used, in
alphabetical order. `J` → `I`.

***
## D13 — Decrypt with an equivalent square

Date: 2026-11-16

Who: Daniil Sukhovii

Context: equivalent square decrypts

In/Precondition: Decrypt `MTTBBNESWHTLMPTCUSGNBRPSOX` with the `PALMERSTON` square shifted one row
down (an equivalent square).

Out/Postcondition: `LORDGRANVILXLESDINNERPARTY`

***
## D14 — `solve` shows all six languages

Date: 2026-11-16

Who: Daniil Sukhovii

Context: `solve` shows all six languages

In/Precondition: Run `solve`

Out/Postcondition: display the result of each of the six languages (score and the beginning of the plaintext).

***
## D15 — Similar non-equivalent results

Date: 2026-11-16

Who: Daniil Sukhovii

Context: similar non-equivalent results listed alphabetically

In/Precondition: Run `solve` where all restarts end in non-equivalent squares with similar scores.

Out/Postcondition: Show all options in alphabetical order of squares.

***
## Opgave 3 (ADFGVX) — trap cases XD1–XD15

Inputs written during planning (2026-11-30, Claude); the expected behaviour
("Out/Postcondition") is filled in by the student. Cited as `[S XD#]`. Unless stated
otherwise, the square is the one of [N] Example 1.8 (`docs/ADFGVX_MODEL.md §2`,
`KZWR1F9B6CL5Q7JPGXEVY3AN8ODH02U4ISTM`) and the keyword is `DEUTSCH`.

***
## XD1 — Encrypt a plaintext with digits

Date: 2026-11-30

Who: Daniil Sukhovii

Context: plaintext alphabet with digits [S XA2]

In/Precondition: Encrypt the plaintext `ATTACK AT 1200`.

Out/Postcondition: `VGXGVXVVDVVGVVXAVVAVXGAV`.
The space is removed and the digits are encrypted like letters [S XA2]: `ATTACKAT1200` → intermediate `GVXVXVGVDGAAGVXVAVVXVVVV` (24 letters, L = 7).

***
## XD2 — Keyword with repeated letters, incomplete last row

Date: 2026-11-30

Who: Daniil Sukhovii

Context: position numbers of equal letters; L = 10 with 28 letters (two empty cells)

In/Precondition: Encrypt the plaintext `PRODUCTCIPHERS` with the keyword `OSYMANDIAS`.

Out/Postcondition: `VDAXFVXXFFGGVADGGFDVGGGAGAXG`.
Positions of `OSYMANDIAS`: `7 8 10 5 1 6 3 4 2 9` (the two A's are numbered from left to right).
Intermediate text as in `docs/ADFGVX_MODEL.md` §6 (28 letters); the columns with grid positions 8 and 9 have 2 letters, the others 3.

***
## XD3 — Encrypt the empty plaintext

Date: 2026-11-30

Who: Daniil Sukhovii

Context: empty input

In/Precondition: Encrypt the empty plaintext `""`.

Out/Postcondition: `""` (empty ciphertext, no error), as in [S D6].

***
## XD4 — Plaintext with lower case and punctuation

Date: 2026-11-30

Who: Daniil Sukhovii

Context: plaintext character rules [S XA2]

In/Precondition: Encrypt the plaintext `Product ciphers!`.

Out/Postcondition: Same as `PRODUCTCIPHERS`: `DXGXFFDGGXGGVVVGVGFGGDFAAAXA`.
Lower case → upper case, the space is removed, `!` is removed silently [S XA2].

***
## XD5 — Keyword of length 1

Date: 2026-11-30

Who: Daniil Sukhovii

Context: L = 1 (no transposition)

In/Precondition: Encrypt the plaintext `PRODUCTCIPHERS` with the keyword `A`.

Out/Postcondition: `FGAGVDVFXADGXVDGXFFGVGGAAGXG` (= the intermediate text; L = 1 does no transposition).

***
## XD6 — Keyword longer than 10

Date: 2026-11-30

Who: Daniil Sukhovii

Context: key length limit of [A] [S XA5]

In/Precondition: Encrypt the plaintext `PRODUCTCIPHERS` with the keyword `CRYPTOGRAPHY`
(12 letters).

Out/Postcondition: Error: the keyword is longer than 10 letters [S XA5]. No ciphertext.

***
## XD7 — Keyword in lower case or with a digit

Date: 2026-11-30

Who: Daniil Sukhovii

Context: keyword normalisation [S XA5]

In/Precondition: Encrypt the plaintext `PRODUCTCIPHERS` with the keyword `deutsch`, and
with the keyword `DEUTSCH1`.

Out/Postcondition: - `deutsch`: changed to upper case (`DEUTSCH`) with a warning; result `DXGXFFDGGXGGVVVGVGFGGDFAAAXA`.
- `DEUTSCH1`: error, a keyword may contain only the letters A–Z [S XA5]. No ciphertext.

***
## XD8 — Defective square

Date: 2026-11-30

Who: Daniil Sukhovii

Context: square normalisation [S XA6]

In/Precondition: Encrypt `PRODUCTCIPHERS` with a square given as 35 symbols (the square of
§2 without the last `M`), with a square in which one symbol occurs twice
(`KZWR1F9B6CL5Q7JPGXEVY3AN8ODH02U4ISTK`), and with the square of §2 in lower case.

Out/Postcondition: All three cases are repaired with a warning, and the result is `DXGXFFDGGXGGVVVGVGFGGDFAAAXA` [S XA6]:
- 35 symbols: the missing `M` is appended → the square of §2.
- `K` twice: the second `K` is removed, and the missing `M` is appended → the square of §2.
- Lower case: changed to upper case → the square of §2.

***
## XD9 — The misprinted ciphertext of the course notes

Date: 2026-11-30

Who: Daniil Sukhovii

Context: a letter outside ADFGVX [S XA4]; [N] p. 26 prints `CDFA` instead of `GDFA`

In/Precondition: Decrypt `DXGX FFDG GXGG VVVG VGFG CDFA AAXA`.

Out/Postcondition: Error: `C` is not an ADFGVX letter [S XA4]. No plaintext. (The spaces alone would only give a warning.)

***
## XD10 — Ciphertext of odd length

Date: 2026-11-30

Who: Daniil Sukhovii

Context: odd number of letters [S XA4]

In/Precondition: Decrypt `DXGXF`.

Out/Postcondition: Error: the ciphertext has an odd number of letters (5) [S XA4]. No plaintext.

***
## XD11 — Morse input with spaces, an empty token and a final separator

Date: 2026-11-30

Who: Daniil Sukhovii

Context: Morse format [S XA3, XA4]

In/Precondition: Decrypt the Morse input `-.. / -..- / --. / -..-` (spaces around the
separators), and `-..//-..-/--./-..-/` (an empty token in the middle and a `/` at the end).
Both stand for `DXGX`; use the keyword `A` (L = 1).

Out/Postcondition: Both inputs: `5N` + warning (spaces, empty token and/or the final `/` are removed) [S XA3, XA4].
`DX` → row D, column X = `5`; `GX` → row G, column X = `N`.

***
## XD12 — Morse code of a letter that is not ADFGVX

Date: 2026-11-30

Who: Daniil Sukhovii

Context: unknown Morse code [S XA4]

In/Precondition: Decrypt the Morse input `-../-..-/.../-..-/` (the third code `...` is the
letter S).

Out/Postcondition: Error: unknown Morse code `...` (token 3) [S XA4]. No plaintext.

***
## XD13 — Decrypt with a key of the wrong length

Date: 2026-11-30

Who: Daniil Sukhovii

Context: a wrong key still gives some output

In/Precondition: Decrypt `DXGXFFDGGXGGVVVGVGFGGDFAAAXA` (the corrected ciphertext of
[N] Example 1.8) with the keyword `DEUTSC` (L = 6) instead of `DEUTSCH`.

Out/Postcondition: `XWOPRNCRHA4NAW` (14 symbols, no error and no warning): a wrong key still gives some output.

***
## XD14 — `solve` shows every language and the transposition key

Date: 2026-11-30

Who: Daniil Sukhovii

Context: display of the result [S XA7, XB8]

In/Precondition: Run `solve` on a ciphertext.

Out/Postcondition: The screen shows:
- for each of the six languages, the score (average nats per 4-gram) and the beginning of the plaintext [S XA7];
- for the best result, the transposition key as positions, plus a keyword with the same order made of A, B, C, … [S XA5];
- the square as a 6 × 6 table with the labels A D F G V X;
- the plaintext as decrypted, digits included, no clean-up [S XB8].

In addition, `key.json`, `plaintext.txt` and `runs.csv` are written [S XC3].

***
## XD15 — `solve` with an equivalent key or a rotated plaintext

Date: 2026-11-30

Who: Daniil Sukhovii

Context: ambiguous results [S XB7]

In/Precondition: Run `solve` on a synthetic ciphertext made with an even key length (two
equivalent keys), and on one where an order with the same phase-1 score gives the plaintext
rotated by one symbol.

Out/Postcondition: [S XB7] (a):
- Even L: the key is reported as found; it may be either of the two equivalent keys (depending on the seed), and the plaintext is the same. The README and the report say that an equivalent key exists.
- Rotated plaintext: shown as found; no extra search over rotations and no marking.

***
## T-999 — <Short name>

<This is a template and should remain at the bottom of the file, but not be presented in tables.>

Date: <Last modified date.>

Who: <The name of the person or persons filling this out.>

Context: <What this Trap case is about: what it has to show, what it relies on, what it depends on.>

In/Precondition: <A description or direct record of the data that was passed to a component or system.>

Where/Section: <Optional.
Which component's behavior is being evaluated, which component is being passed input data.>

Out/Postcondition: <A description or direct record of the data to be received from the component.>

***