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
down (an equivalent square). → `L

Out/Postcondition: RDGRANVILXLESDINNERPARTY`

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