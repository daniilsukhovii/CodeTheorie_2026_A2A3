"""The 6 × 6 Polybius square — student kernels K25, K26 and square helpers.

SPEC_ADFGVX.md §4.2, §5.3, §9.8, §10.4. A square is a string of the 36 symbols A-Z 0-9,
row by row: symbol ``s[n]`` is in row ``n div 6`` and column ``n mod 6``; its digram is
``LABELS[row] + LABELS[column]`` (row label first). The **digram index** of a digram ``ab``
is ``6·idx(a) + idx(b)``, so ``s[d]`` is the symbol of digram ``d``.

Infrastructure here (D20): normalisation and repair of a square [S XA6], formatting,
``transpose_square`` (equivalent key, §5.8), ``unused_digrams`` and ``digit_cells``
(presentation and key.json only; they decide nothing in the attack, decision E1),
``random_square`` (tests and benchmark).
"""

import random
from collections.abc import Collection
from dataclasses import dataclass
from typing import Final

from src.adfgvx.config import DIGITS, LABELS, SYMBOLS
from src.common.errors import InputError

type Square = str

MARK_LEGEND: Final[str] = ("(* digit cell: digit value not identifiable; ? digram not in the "
                           "ciphertext: symbol undetermined)")
SQUARE_CHARS_ERROR: Final[str] = "the square may contain only A-Z and 0-9"

__all__ = ["MARK_LEGEND", "NormalisedSquare", "Square", "digit_cells", "digram_of_index",
           "format_square", "format_square_marked", "index_of_digram", "is_square",
           "normalise_square", "polybius_decode", "polybius_encode", "random_square",
           "transpose_square", "unused_digrams"]


# ----------------------------------------------------------------- infrastructure

@dataclass(frozen=True, slots=True)
class NormalisedSquare:
    square: str  # 36 distinct symbols of SYMBOLS
    removed: str  # repeated symbols that were dropped, in input order
    appended: str  # missing symbols that were appended
    lowercased: int
    warnings: tuple[str, ...]


def normalise_square(raw: str) -> NormalisedSquare:
    """SPEC §10.4 [S XA6 (b), XD8]: whitespace removed silently; a character outside A-Z,
    a-z, 0-9 is an error (exit 3, 1-based position in ``raw``); lower case -> upper case
    with a warning; first occurrences kept, missing symbols appended (A-Z, then 0-9) with
    a warning."""
    allowed = set(SYMBOLS)
    chars: list[str] = []
    lowered = 0
    for position, c in enumerate(raw, start=1):
        if c.isspace():
            continue
        u = c.upper() if "a" <= c <= "z" else c
        if u not in allowed:
            raise InputError(f"{SQUARE_CHARS_ERROR}; found '{c}' at position {position}")
        lowered += u != c
        chars.append(u)
    kept: list[str] = []
    removed: list[str] = []
    for c in chars:
        (removed if c in kept else kept).append(c)
    appended = [c for c in SYMBOLS if c not in kept]
    square = "".join(kept + appended)
    warnings: list[str] = []
    if lowered:
        warnings.append("square converted to upper case")
    if removed or appended:
        warnings.append(f"square normalised to {square} (removed repeats: "
                        f"{''.join(removed) or 'none'}; appended: {''.join(appended) or 'none'})")
    return NormalisedSquare(square, "".join(removed), "".join(appended), lowered,
                            tuple(warnings))


def is_square(s: str) -> bool:
    """36 distinct symbols of SYMBOLS."""
    return len(s) == len(SYMBOLS) and set(s) == set(SYMBOLS)


def digram_of_index(d: int) -> str:
    """Digram index 0..35 -> digram, row label first (``11`` -> ``"DX"``)."""
    if not 0 <= d < 36:
        raise ValueError(f"digram index out of range: {d}")
    return LABELS[d // 6] + LABELS[d % 6]


def index_of_digram(dg: str) -> int:
    """Digram -> digram index ``6·idx(row label) + idx(column label)``."""
    if len(dg) != 2 or dg[0] not in LABELS or dg[1] not in LABELS:
        raise ValueError(f"not an ADFGVX digram: {dg!r}")
    return 6 * LABELS.index(dg[0]) + LABELS.index(dg[1])


def transpose_square(s: str) -> str:
    """Rows <-> columns: ``new[6c + r] = s[6r + c]`` (equivalent key of even L, §5.8)."""
    return "".join(s[6 * r + c] for c in range(6) for r in range(6))


def format_square(s: str) -> list[str]:
    """7 lines: ``"    A D F G V X"``, ``"A   K Z W R 1 F"``, ..."""
    lines = ["    " + " ".join(LABELS)]
    lines += [f"{LABELS[r]}   " + " ".join(s[6 * r:6 * r + 6]) for r in range(6)]
    return lines


def format_square_marked(s: str, unused: Collection[str],
                         digit_cells: Collection[str]) -> list[str]:
    """Screen table of ``solve`` (§9.8, D34; answer QX17): each cell is the symbol followed
    by ``*`` (digit cell) and/or ``?`` (digram not in the ciphertext), left-aligned in a
    field of 3, fields separated by one space; 7 table lines plus the legend line."""
    unused_set = set(unused)
    digit_set = set(digit_cells)

    def cell(d: int) -> str:
        dg = digram_of_index(d)
        return s[d] + ("*" if dg in digit_set else "") + ("?" if dg in unused_set else "")

    lines = [("    " + " ".join(f"{label:<3}" for label in LABELS)).rstrip()]
    for r in range(6):
        fields = " ".join(f"{cell(6 * r + c):<3}" for c in range(6))
        lines.append(f"{LABELS[r]}   {fields}".rstrip())
    lines.append(MARK_LEGEND)
    return lines


def unused_digrams(intermediate: str) -> tuple[str, ...]:
    """The digrams that do not occur in ``intermediate`` (pairs at even offsets), in
    digram-index order (answer QX17; presentation only, decision E1)."""
    present = {intermediate[i:i + 2] for i in range(0, len(intermediate) - 1, 2)}
    return tuple(dg for dg in map(digram_of_index, range(36)) if dg not in present)


def digit_cells(s: str) -> tuple[str, ...]:
    """The digrams of the cells of ``s`` that hold a digit, in digram-index order
    (answer QX17; presentation only, decision E1)."""
    return tuple(digram_of_index(d) for d, c in enumerate(s) if c in DIGITS)


def random_square(rng: random.Random) -> str:
    """A uniformly random square (tests and benchmark): rng.shuffle of SYMBOLS."""
    symbols = list(SYMBOLS)
    rng.shuffle(symbols)
    return "".join(symbols)


# ------------------------------------------------------------------ student kernels

# STUDENT KERNEL
def polybius_encode(plaintext: str, square: str) -> str:
    """K25 — substitution step: every plaintext symbol → its digram (row label first).

    Contract
        plaintext : string over SYMBOLS = A–Z 0–9 (normalised by the infrastructure,
                    SPEC_ADFGVX §10.1); may be empty.
        square    : 36 distinct symbols of SYMBOLS, row by row (is_square(square)).
        returns   : the intermediate text of length 2·len(plaintext) over LABELS =
                    "ADFGVX": for a symbol at index n of the square, the digram
                    LABELS[n div 6] + LABELS[n mod 6].
                  ValueError if plaintext contains a character outside SYMBOLS or the
                  square is not a square.
    Invariants
        - polybius_decode(polybius_encode(t, s), s) = t for every t over SYMBOLS;
        - the 36 symbols get 36 different digrams;
        - golden vector (docs/ADFGVX_MODEL.md §6, square KZWR1F9B6CL5Q7JPGXEVY3AN8ODH02U4ISTM):
          PRODUCTCIPHERS → FGAGVDVFXADGXVDGXFFGVGGAAGXG; K → AA, 1 → AV, P → FG,
          0 → VV, M → XX.

    Pseudocode
        IF square is not 36 distinct symbols of SYMBOLS THEN FAIL with ValueError
        where ← map symbol → index n in square   ⟵ build once per call
        out ← empty list
        FOR EACH symbol c OF plaintext DO
            IF c NOT IN where THEN FAIL with ValueError
            n ← where[c]
            append LABELS[n div 6] then LABELS[n mod 6] to out   ⟵ ROW label first
        END
        RETURN concatenation of out

    Hints
        - Row label FIRST, then column label ([N] p. 26: "digram (rij-kolom-index)"):
          in the example square P is in row F, column G → "FG", not "GF". The reversed
          convention gives a cipher that still round-trips, so only the golden vector
          catches it.
        - Digits are ordinary symbols here (ATTACKAT1200 [S XD1]); nothing is inserted or
          padded, I and J are different symbols (unlike Playfair).
        - A dictionary from symbol to its digram (36 entries) makes the loop a lookup.

    Complexity: O(len(plaintext)) time and memory.
    References: docs/ADFGVX_MODEL.md §1, §2, §4 step 1, §6; course notes [N] p. 15
    (history), Ex. 1.8 (p. 26); SPEC_ADFGVX.md §4.2, §5.3, §12.3; ASSUMPTIONS.md XA2;
    TRAPCASES.md XD1.
    """

    if not is_square(square):
        raise ValueError("invalid Polybius square")

    where = {c: i for i, c in enumerate(square)}
    out: list[str] = []

    for c in plaintext:

        if c not in where:
            raise ValueError(f"invalid plaintext symbol: {c!r}")

        n = where[c]

        out.append(LABELS[n // 6])
        out.append(LABELS[n % 6])

    return "".join(out)


# STUDENT KERNEL
def polybius_decode(intermediate: str, square: str) -> str:
    """K26 — inverse substitution: every digram → the symbol of its cell.

    Contract
        intermediate : string over LABELS of EVEN length (the untransposed ciphertext).
        square       : 36 distinct symbols of SYMBOLS (in phase 2 this is the current
                       substitution key, SPEC_ADFGVX §4.6: the key IS the square).
        returns      : len(intermediate)/2 symbols: for the digram ab at offsets 2k, 2k+1,
                       square[6·idx(a) + idx(b)] with idx the index in LABELS.
                       ValueError for an odd length, a character outside LABELS or a
                       square that is not a square.
    Invariants
        - polybius_decode(polybius_encode(t, s), s) = t;
        - DX → 5 and GX → N in the example square: polybius_decode("DXGX", SQ) = "5N"
          [S XD11]; FGAGVDVFXADGXVDGXFFGVGGAAGXG → PRODUCTCIPHERS.

    Pseudocode
        IF length(intermediate) is odd THEN FAIL with ValueError
        out ← empty list
        FOR k FROM 0 TO length(intermediate) ÷ 2 − 1 DO
            a ← intermediate[2k] ;  b ← intermediate[2k + 1]
            IF a or b NOT IN LABELS THEN FAIL with ValueError
            d ← 6 · (index of a in LABELS) + (index of b in LABELS)
            append square[d] to out
        END
        RETURN concatenation of out

    Hints
        - Decoding is one lookup per digram once d is known. Phase 2 (K41) decodes the
          whole ≈ 1 733-digram text up to 60 000 times per run with a different square
          each time; the digram indices d_k depend only on the intermediate text, not on
          the square, so they can be computed once per run and decoding becomes
          "square[d_k] for every k" (SPEC_ADFGVX §13.1). That optimisation belongs in K41
          (or a helper you write for it); keep this kernel simple and correct.
        - Pairs are taken at EVEN offsets 0-1, 2-3, …; an odd length means the
          transposition was undone with a wrong length (never happens after validation).

    Complexity: O(len(intermediate)).
    References: docs/ADFGVX_MODEL.md §2, §5 step 3, §6; course notes [N] Ex. 1.8 (p. 26);
    SPEC_ADFGVX.md §4.2, §5.3, §12.3; TRAPCASES.md XD11, XD13.
    """


    if len(intermediate) % 2 != 0:
        raise ValueError(f"invalid intermediate symbol: {intermediate!r}")

    if not is_square(square):
        raise ValueError("invalid Polybius square")

    out = []
    for k in range(0, len(intermediate), 2):
        a = intermediate[k]
        b = intermediate[k + 1]

        if a not in LABELS or b not in LABELS:
            raise ValueError(f"invalid intermediate symbol: {a!r}, {b!r}")

        d = 6 * LABELS.index(a) + LABELS.index(b)

        out.append(square[d])

    return "".join(out)
