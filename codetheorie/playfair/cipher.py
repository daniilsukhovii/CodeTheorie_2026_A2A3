"""Digraph encryption and decryption — student kernels K04-K07 (SPEC.md §4.3, §5.4-5.5).

All row/column arithmetic is modulo 5 with a NON-NEGATIVE result.
"""

from enum import StrEnum

from codetheorie.common.alphabet import AZ, from_indices
from codetheorie.common.text import strip_and_upper
from codetheorie.playfair.config import FILLER
from codetheorie.playfair.prepare import prepare_plaintext
from codetheorie.playfair.square import Square

PLAINTEXT_ERROR = "accents, punctuation, numbers are not allowed in plaintext"  # [S D5]


class Variant(StrEnum):
    COURSE = "course"  # [M §4-5]; the only variant (answer Q06, answer T1)


# STUDENT KERNEL
def encrypt_digraph(square: Square, a: str, b: str, variant: Variant = Variant.COURSE) -> str:
    """K04 — encrypt one digraph (a, b) with the three Playfair rules [M §4].

    Contract
        square  : Square(key, pos) — square.key is the 25-letter key read row by row,
                  square.pos[letter] = (row, column) (from K02).
        a, b    : two DIFFERENT letters of the square (a ≠ b; no J).
        variant : only Variant.COURSE exists (answer Q06); you may ignore it.
        returns : the 2-letter ciphertext a'b'.
    Rules (positions (r_a, c_a), (r_b, c_b); all coordinates mod 5)
        same row     r_a = r_b : a' = (r_a, c_a + 1)   b' = (r_b, c_b + 1)    letter to the RIGHT
        same column  c_a = c_b : a' = (r_a + 1, c_a)   b' = (r_b + 1, c_b)    letter BELOW
        rectangle    otherwise : a' = (r_a, c_b)       b' = (r_b, c_a)
        Rectangle order: the FIRST output letter is the corner in the row of the FIRST
        input letter (it keeps a's row and takes b's column).
    Examples (key PALMERSTONBCDFGHIKQUVWXYZ, rows PALME/RSTON/BCDFG/HIKQU/VWXYZ)
        SN → TR (row)   DK → KX (column)   ZL → XE (rectangle)
        ON → NR (row, wraps around: N is in the last column)
        LX → TL (column, wraps around: X is in the last row)
    Invariants
        - the two output letters differ; decrypt_digraph(encrypt_digraph(a, b)) = ab;
        - reverse-pair property: if ab → xy then ba → yx.

    Pseudocode
        (ra, ca) ← position of a ; (rb, cb) ← position of b
        IF ra = rb THEN
            RETURN letter at (ra, (ca + 1) mod 5) , letter at (rb, (cb + 1) mod 5)
        ELSE IF ca = cb THEN
            RETURN letter at ((ra + 1) mod 5, ca) , letter at ((rb + 1) mod 5, cb)
        ELSE
            RETURN letter at (ra, cb) , letter at (rb, ca)
        END
        where "letter at (r, c)" = key[5·r + c]


    Hints
        - Check "same row" BEFORE "rectangle"; "same row" and "same column" cannot both hold
          because a ≠ b.
        - The rectangle rule is the classic trap: (r_a, c_b) first, not (r_b, c_a). A swapped
          order gives the encryption of the TRANSPOSED square, which is not equivalent
          [M §2]; the golden vector ZL → XE catches it.
        - (c + 1) mod 5 wraps 4 → 0.
        - Speed (SPEC §12.2): position look-ups dominate; flat lists indexed by letter code
          (row of letter, column of letter, letter at 5·r + c), or a precomputed table of
          all 600 ordered pairs per key, avoid dict and tuple work in the inner loop.

    Complexity: O(1).
    References: SPEC.md §4.3, §5.4, §11.3-11.4; docs/PLAYFAIR_MODEL.md §4, §6; course notes [N]
    ch. 1, Example 1.3, pp. 19-21; slides [L] les 1, slides 15-17.
    """

    ra, ca = square.pos[a]
    rb, cb = square.pos[b]

    if ra == rb:
        ia = ra * 5 + (ca + 1) % 5
        ib = rb * 5 + (cb + 1) % 5

    elif ca == cb:
        ia = ((ra + 1) % 5) * 5 + ca
        ib = ((rb + 1) % 5) * 5 + cb

    else:
        ia = ra * 5 + cb
        ib = rb * 5 + ca

    return square.key[ia] + square.key[ib]





# STUDENT KERNEL
def decrypt_digraph(square: Square, a: str, b: str, variant: Variant = Variant.COURSE) -> str:
    """K05 — decrypt one ciphertext digraph (a, b) [M §5].

    Contract
        as K04; a ≠ b (a valid ciphertext never has a pair of equal letters).
        returns the 2-letter plaintext digraph.
    Rules (all coordinates mod 5, NON-NEGATIVE result)
        same row     : each letter → the letter to its LEFT   (r, c − 1)
        same column  : each letter → the letter ABOVE it     (r − 1, c)
        rectangle    : identical to encryption: (r_a, c_b), (r_b, c_a)  (self-inverse)
    Examples (PALMERSTON square)
        TR → SN (row)   KX → DK (column)   XE → ZL (rectangle)
    Invariants
        - encrypt_digraph(decrypt_digraph(a, b)) = ab for every a ≠ b;
        - reverse-pair property as for K04.

    Pseudocode
        (ra, ca) ← position of a ; (rb, cb) ← position of b
        IF ra = rb THEN
            RETURN letter at (ra, (ca − 1) mod 5) , letter at (rb, (cb − 1) mod 5)
        ELSE IF ca = cb THEN
            RETURN letter at ((ra − 1) mod 5, ca) , letter at ((rb − 1) mod 5, cb)
        ELSE
            RETURN letter at (ra, cb) , letter at (rb, ca)
        END

    Hints
        - Modulo of a negative number: (0 − 1) mod 5 must be 4. Python's % already returns a
          non-negative result for a positive modulus; in C/Java you would write (c + 4) % 5.
          Using (c + 4) mod 5 avoids the question altogether.
        - Do not remove fillers or restore J here [M §5]: that is K20's (heuristic) job.
        - This is the hot path of the search (300 digraphs × 300 000 iterations): see the
          speed hints of K04 and SPEC §12.2.

    Complexity: O(1).
    References: SPEC.md §4.3, §5.5, §11.3-11.4; docs/PLAYFAIR_MODEL.md §5, §6; course notes [N]
    pp. 19-21 ("dezelfde regels, maar dan omgekeerd"); slides [L] les 1, slides 15-17.
    """

    ra, ca = square.pos[a]
    rb, cb = square.pos[b]

    if ra == rb:
        ia = ra * 5 + (ca - 1) % 5
        ib = rb * 5 + (cb - 1) % 5

    elif ca == cb:
        ia = ((ra - 1) % 5) * 5 + ca
        ib = ((rb - 1) % 5) * 5 + cb

    else:
        ia = ra * 5 + cb
        ib = rb * 5 + ca

    return square.key[ia] + square.key[ib]



# STUDENT KERNEL
def encrypt_prepared(square: Square, prepared: str, variant: Variant = Variant.COURSE) -> str:
    """K06 — encrypt a prepared plaintext digraph by digraph.

    Contract
        prepared : output of K03 — even length, no J, no pair (a, a). ValueError otherwise
                   (odd length, a J, or an equal pair).
        returns  : ciphertext of the same length: K04 applied to prepared[0:2],
                   prepared[2:4], … (consecutive, NON-overlapping pairs), concatenated.
    Examples (PALMERSTON square, SPEC §11.3)
        LORDGRANVILXLESDINNERPARTY → MTTBBNESWHTLMPTCUSGNBRPSOX
        WISKUNDEISLEUK             → AWTIZGGLWCMPHQ
        AXARDRIXIKSKUNDEOXOK       → LWPSBTKWKQTIZGGLTYTQ
        ""                         → ""
    Invariants
        - decrypt_text(encrypt_prepared(p)) = p; no ciphertext pair has equal letters.

    Pseudocode
        IF length(prepared) is odd OR prepared contains 'J' THEN FAIL with ValueError END
        out ← empty list
        FOR k FROM 0 STEP 2 WHILE k < length(prepared) DO
            IF prepared[k] = prepared[k + 1] THEN FAIL with ValueError END
            append encrypt_digraph(square, prepared[k], prepared[k + 1]) to out
        END
        RETURN out joined into one string


    Hints
        - Pairs, not letters: step 2, and never let a pair straddle two digraphs.
        - Validate before encrypting so that a bad input never produces half a ciphertext.

    Complexity: O(len(prepared)).
    References: SPEC.md §4.3, §5.5, §11.3-11.5; docs/PLAYFAIR_MODEL.md §4, §6; [N] p. 20.
    """

    if len(prepared) % 2 != 0 or 'J' in prepared:
        raise ValueError

    out = []

    for k in range(0, len(prepared), 2):
        if prepared[k] == prepared[k + 1]:
            raise ValueError
        out.append(encrypt_digraph(square, prepared[k], prepared[k + 1]))

    return ''.join(out)


# STUDENT KERNEL
def decrypt_text(square: Square, ciphertext: str, variant: Variant = Variant.COURSE) -> str:
    """K07 — decrypt a whole (validated) ciphertext digraph by digraph.

    Contract
        ciphertext : validated by SPEC §9.2 — A-Z without J, even length, no equal pair
                     (the caller guarantees this; no need to re-validate in the hot path).
        returns    : the prepared plaintext (fillers kept, I for J), same length:
                     K05 applied to ciphertext[0:2], ciphertext[2:4], …
    Examples (PALMERSTON square)
        MTTBBNESWHTLMPTCUSGNBRPSOX → LORDGRANVILXLESDINNERPARTY
        with the equivalent square VWXYZPALMERSTONBCDFGHIKQU the same result [S D13].
    Invariants
        - encrypt_prepared(decrypt_text(c)) = c for every valid c;
        - all 25 shifted squares give the same output (SPEC §5.6).

    Pseudocode
        out ← empty list
        FOR k FROM 0 STEP 2 WHILE k < length(ciphertext) DO
            append decrypt_digraph(square, ciphertext[k], ciphertext[k + 1]) to out
        END
        RETURN out joined into one string

    Hints
        - This is THE inner loop of the attack: the search calls it once per iteration on
          the first 600 letters (SPEC §12.1-12.2, ≈ 2 600 iterations/s target). Speed-ups:
          convert the ciphertext to letter indices once per run (not per iteration); per
          key, build flat position arrays or a 25 × 25 → digraph lookup table; collect
          output pieces in a list and join once, avoiding string concatenation in the loop.
          A faster form may live in K19 or a helper, as long as this function keeps its
          contract.
        - The search scores the decryption of c[:600]; slicing BEFORE decrypting (600 is
          even, so no pair is cut) saves ≈ 80 % of the work for Opgave 2.

    Complexity: O(len(ciphertext)).
    References: SPEC.md §4.3, §5.5, §8.5, §12.2; docs/PLAYFAIR_MODEL.md §5, §6; [N] p. 20;
    ASSUMPTIONS.md D13.
    """

    out = []
    for k in range(0, len(ciphertext), 2):
        out.append(decrypt_digraph(square, ciphertext[k], ciphertext[k + 1]))

    return ''.join(out)




def normalise_plaintext(raw: str) -> str:
    """SPEC §9.1: remove whitespace, upper-case a-z; InputError for anything outside A-Z."""
    return strip_and_upper(raw, AZ, error_message=PLAINTEXT_ERROR).text


def encrypt_text(square: Square, raw_plaintext: str, variant: Variant = Variant.COURSE,
                 filler: str = FILLER) -> str:
    """Infra pipeline: normalise_plaintext (§9.1) → prepare_plaintext (K03, with the filler
    letter, change 02b) → K06."""
    return encrypt_prepared(square, prepare_plaintext(normalise_plaintext(raw_plaintext),
                                                      filler), variant)
