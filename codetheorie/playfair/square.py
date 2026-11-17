"""The 5 x 5 key square — student kernels K01, K02 and infrastructure (SPEC.md §4.1, §5).

A key is a 25-letter string of PLAYFAIR25 (no J) read row by row: letter number n is at
row n div 5, column n mod 5 (docs/PLAYFAIR_MODEL.md §2).
"""

import random
from collections.abc import Mapping
from dataclasses import dataclass

from codetheorie.common.alphabet import PLAYFAIR25, AZ
from codetheorie.common.errors import InputError
from codetheorie.playfair.config import KEYWORD_MIN_TAIL, KEYWORD_POSSIBLE_TAIL

SIZE = 5


@dataclass(frozen=True, slots=True)
class Square:
    """A validated key and its letter positions (from K02)."""

    key: str
    pos: Mapping[str, tuple[int, int]]


def is_permutation_key(key: str) -> bool:
    return len(key) == 25 and set(key) == set(PLAYFAIR25)


def make_square(key: str) -> Square:
    """Infra: InputError unless ``key`` is a permutation of PLAYFAIR25; then a Square."""
    if not is_permutation_key(key):
        raise InputError(f"not a Playfair key (25 distinct letters without J): {key!r}")
    return Square(key, letter_positions(key))


# STUDENT KERNEL
def square_from_keyword(keyword: str) -> str:
    """K01 — build the 25-letter key from a keyword; also normalises a given key.

    Contract
        keyword : string of upper-case A-Z (the CLI already removed whitespace and
                  upper-cased, SPEC §9.3); may contain J, repeated letters, may be empty,
                  may be a full or partial key.
        returns : a 25-letter permutation of PLAYFAIR25 ("ABCDEFGHIKLMNOPQRSTUVWXYZ").
    Rules (in this order) [M §2, S D11, S D12]
        1. replace every J by I;
        2. keep the FIRST occurrence of each letter, drop later repeats (order preserved);
        3. append the letters of PLAYFAIR25 not yet used, in alphabetical order.
    Examples
        PALMERSTON                 → PALMERSTONBCDFGHIKQUVWXYZ   (rows PALME/RSTON/BCDFG/…)
        JUPITERJ                   → IUPTERABCDFGHKLMNOQSVWXYZ   [S D11]
        PALMERSTONBCDFGHIKQUVWXY   → PALMERSTONBCDFGHIKQUVWXYZ   (24 letters, [S D12])
        PALMERSTONBCDFGHIKQUVWXYP  → PALMERSTONBCDFGHIKQUVWXYZ   (repeat, [S D12])
        PALMERSTONBCDFGHJKQUVWXYZ  → PALMERSTONBCDFGHIKQUVWXYZ   (J, [S D12])
        "" (empty)                 → ABCDEFGHIKLMNOPQRSTUVWXYZ
    Invariants
        - output has 25 distinct letters and no J, for every input;
        - a key that already is a permutation of PLAYFAIR25 is returned unchanged.

    Pseudocode
        used ← empty set ; key ← empty list
        FOR EACH letter c OF keyword DO
            IF c = 'J' THEN c ← 'I' END
            IF c NOT IN used THEN append c to key ; add c to used END
        END
        FOR EACH letter c OF "ABCDEFGHIKLMNOPQRSTUVWXYZ" (alphabetical, no J) DO
            IF c NOT IN used THEN append c to key ; add c to used END
        END
        RETURN key joined into one string

    Hints
        - J → I must happen BEFORE the duplicate check: in JUPITERJ the J and the I are the
          same letter, so only the first (the J, written as I) is kept.
        - Iterate over PLAYFAIR25 for the tail (it has no J), not over A-Z.
        - Use a set for "used" (O(1) membership); the order comes from the list.
        - The function never fails for A-Z input; non-letters are rejected by the CLI.

    Complexity: O(len(keyword) + 25).
    References: SPEC.md §4.1, §5.2, §9.3, §11.1; docs/PLAYFAIR_MODEL.md §2; course notes [N]
    ch. 1, Example 1.3 "Playfair", pp. 19-21; slides [L] les 1, slides 15-18;
    ASSUMPTIONS.md D11, D12.
    """
    used = set()
    key = []
    for c in keyword:
        s = c
        if c == 'J':
            s = 'I'
        if s not in used:
            key.append(s)
            used.add(s)

    for c in PLAYFAIR25:
        if c not in used:
            key.append(c)
            used.add(c)

    return ''.join(key)



# STUDENT KERNEL
def letter_positions(key: str) -> dict[str, tuple[int, int]]:
    """K02 — map every letter of the key to its (row, column) in the 5 x 5 square.

    Contract
        key     : 25-letter permutation of PLAYFAIR25, read row by row.
        returns : {letter: (row, column)} with 25 entries, row and column in 0..4, where
                  letter key[n] is at (n div 5, n mod 5).
    Examples (key PALMERSTONBCDFGHIKQUVWXYZ)
        P → (0, 0)   E → (0, 4)   N → (1, 4)   I → (3, 1)   Z → (4, 4)
    Invariants
        - the inverse map is n = 5·row + column: key[5·row + column] is the letter at
          (row, column) — the cipher kernels need both directions;
        - J never occurs as a key of the result.

    Pseudocode
        positions ← empty map
        FOR n FROM 0 TO 24 DO
            positions[key[n]] ← ( n div 5 , n mod 5 )          ⟵ integer division / remainder
        END
        RETURN positions

    Hints
        - "row = n div 5" is integer division (floor), not n / 5.
        - Rows come first: (row, column), not (x, y). Mixing them up silently transposes the
          square, and the transposed square is NOT equivalent (it changes the rectangle
          order, [M §2]) — the golden vectors of SPEC §11.3 will catch it.
        - For speed in the search (SPEC §12.2) the cipher kernels may additionally use flat
          arrays (letter index → row, letter index → column, 5·row + column → letter)
          built once per key; this function is the reference map.

    Complexity: O(25).
    References: SPEC.md §4.1, §5.1, §11.1; docs/PLAYFAIR_MODEL.md §2; course notes [N]
    pp. 19-21.
    """
    positions = {}
    for n in range(25):
        positions[key[n]] = (n // 5, n % 5)
    return positions




def shift_key(key: str, dr: int, dc: int) -> str:
    """Move the letter at (r, c) to ((r + dr) mod 5, (c + dc) mod 5) (SPEC §5.6)."""
    return "".join(
        key[SIZE * ((r - dr) % SIZE) + ((c - dc) % SIZE)]
        for r in range(SIZE)
        for c in range(SIZE)
    )


def equivalent_keys(key: str) -> list[str]:
    """The 25 cyclic shifts, in (dr, dc) row-major order; ``key`` itself is first."""
    return [shift_key(key, dr, dc) for dr in range(SIZE) for dc in range(SIZE)]


def canonical_key(key: str) -> str:
    """The shift with A at (0, 0) — the alphabetically smallest shift (SPEC §5.7)."""
    n = key.index("A")
    r_a, c_a = divmod(n, SIZE)
    return shift_key(key, (-r_a) % SIZE, (-c_a) % SIZE)


def transpose_key(key: str) -> str:
    """new[5c + r] = old[5r + c]; NOT equivalent to the key (docs/PLAYFAIR_MODEL.md §2)."""
    return "".join(key[SIZE * r + c] for c in range(SIZE) for r in range(SIZE))


@dataclass(frozen=True, slots=True)
class KeywordGuess:
    shifted_key: str  # == keyword + tail
    keyword: str
    tail: str
    verdict: str  # "keyword" | "possible" | "none" (answer Q05)


def _alphabetical_tail(s: str) -> str:
    i = len(s) - 1
    while i > 0 and s[i - 1] < s[i]:
        i -= 1
    return s[i:]


def keyword_verdict(tail_length: int) -> str:
    """>= KEYWORD_MIN_TAIL: keyword; >= KEYWORD_POSSIBLE_TAIL: possible; else none."""
    if tail_length >= KEYWORD_MIN_TAIL:
        return "keyword"
    if tail_length >= KEYWORD_POSSIBLE_TAIL:
        return "possible"
    return "none"


def recognise_keyword(key: str) -> KeywordGuess:
    """Shift with the longest strictly increasing suffix; ties -> smallest shift (SPEC §5.8)."""
    best: tuple[int, str] | None = None
    for s in equivalent_keys(key):
        tail_len = len(_alphabetical_tail(s))
        if best is None or tail_len > best[0] or (tail_len == best[0] and s < best[1]):
            best = (tail_len, s)
    assert best is not None
    tail_len, shifted = best
    return KeywordGuess(shifted, shifted[: 25 - tail_len], shifted[25 - tail_len:],
                        keyword_verdict(tail_len))


def random_key(rng: random.Random) -> str:
    """A uniformly random square: ``rng.shuffle`` of PLAYFAIR25."""
    letters = list(PLAYFAIR25)
    rng.shuffle(letters)
    return "".join(letters)


def format_square(key: str) -> list[str]:
    """Five rows such as ``"P A L M E"``."""
    return [" ".join(key[SIZE * r: SIZE * r + SIZE]) for r in range(SIZE)]
