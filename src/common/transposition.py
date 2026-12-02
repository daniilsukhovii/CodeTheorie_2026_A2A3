"""Single columnar transposition — student kernels K21-K24 and helpers (SPEC_ADFGVX.md §3.2.1).

Shared by all Opgaven that use a columnar transposition [S XC4 (b)]; it knows nothing of
ADFGVX and works on any string.

A **position tuple** ``p = (p_0, ..., p_{L-1})`` gives, for every grid column ``j``
(0-based, left to right), its position number ``p_j`` in 1..L: the column with position 1
is read first, then position 2, and so on (docs/ADFGVX_MODEL.md §3; D17). Example: the
keyword ``OSYMANDIAS`` gives ``(7, 8, 10, 5, 1, 6, 3, 4, 2, 9)``.

Infrastructure here (D20): :func:`is_positions`, :func:`positions_to_abc_keyword`,
:func:`reading_order` (for messages only; the kernels K23/K24 do not use it, answer QX12).
"""

from collections.abc import Sequence
from typing import Final

from src.common.alphabet import AZ

type Positions = tuple[int, ...]

MAX_KEY_LENGTH: Final[int] = 10
"""[A]: keyword length <= 10."""

__all__ = ["MAX_KEY_LENGTH", "Positions", "column_lengths", "is_positions",
           "keyword_positions", "positions_to_abc_keyword", "reading_order", "transpose",
           "untranspose"]


# ----------------------------------------------------------------- infrastructure

def is_positions(p: Sequence[int]) -> bool:
    """True iff ``p`` is a permutation of 1..L with 1 <= L <= MAX_KEY_LENGTH."""
    if not 1 <= len(p) <= MAX_KEY_LENGTH:
        return False
    if any(type(x) is not int for x in p):
        return False
    return sorted(p) == list(range(1, len(p) + 1))


def positions_to_abc_keyword(p: Sequence[int]) -> str:
    """A keyword with the same order, made of A, B, C, ...: letter ``AZ[p_j - 1]`` per
    grid column [S XA5 (b)]. ``(2, 3, 7, 6, 5, 1, 4)`` -> ``"BCGFEAD"``."""
    if not is_positions(p):
        raise ValueError(f"not a position tuple: {tuple(p)}")
    return "".join(AZ[x - 1] for x in p)


def reading_order(p: Sequence[int]) -> tuple[int, ...]:
    """Grid columns in reading order: ``σ[k - 1]`` is the grid column with position ``k``.

    For messages only (``-v`` output); the kernels compute this themselves (answer QX12).
    """
    if not is_positions(p):
        raise ValueError(f"not a position tuple: {tuple(p)}")
    order = [0] * len(p)
    for j, k in enumerate(p):
        order[k - 1] = j
    return tuple(order)


# ------------------------------------------------------------------ student kernels

# STUDENT KERNEL
def keyword_positions(keyword: str) -> Positions:
    """K21 — keyword -> position numbers, equal letters numbered from left to right.

    Contract
        keyword : 1-10 upper-case letters A-Z (already validated and normalised by the
                  CLI, SPEC_ADFGVX §10.3; repeated letters are allowed).
        returns : the tuple p of length L = len(keyword), p_j in 1..L, with
                  p_j = 1 + #{ i : (w_i, i) < (w_j, j) }  (compare the letter first, then
                  the index), i.e. column j gets the rank of its letter in alphabetical
                  order, and among EQUAL letters the leftmost gets the smaller number.
    Invariants
        - the result is a permutation of 1..L (each number exactly once);
        - w_i < w_j  ⇒  p_i < p_j;   w_i = w_j and i < j  ⇒  p_i < p_j;
        - only the order of the letters matters: "BCGFEAD" and "DEUTSCH" give the same
          tuple (2, 3, 7, 6, 5, 1, 4); a keyword cannot be recovered from p.
        Table (docs/ADFGVX_MODEL.md §3, verified):
            OSYMANDIAS → 7 8 10 5 1 6 3 4 2 9     DEUTSCH → 2 3 7 6 5 1 4
            AGAMEMNON  → 1 4 2 5 3 6 7 9 8        MYCENAE → 5 7 2 3 6 1 4
            A → 1 [S XD5]                         DEUTSC  → 2 3 6 5 4 1 [S XD13]

    Pseudocode
        L ← length(keyword)
        pairs ← list of (keyword[j], j) FOR j FROM 0 TO L − 1
        sorted ← pairs sorted ascending by letter, ties by index      ⟵ a stable order
        p ← array of L zeros
        FOR rank FROM 1 TO L DO
            (letter, j) ← sorted[rank − 1]
            p[j] ← rank
        END
        RETURN p as an immutable tuple

    Hints
        - Equal letters: OSYMANDIAS has two A's (grid columns 4 and 8) and two S's
          (columns 1 and 9). The left A gets 1, the right A gets 2; the left S gets 8, the
          right S gets 9 ([N] Ex. 1.6: "de eerste keer dat de A voorkomt is dit plaats 1,
          de tweede keer plaats 2"). A stable sort on the letter alone, or a sort on the
          pair (letter, index), gives exactly this.
        - The result is indexed by GRID position j (left to right), and holds POSITION
          NUMBERS (1-based, the reading order). Do not return the reading order itself
          (the grid column that is read 1st, 2nd, …): for DEUTSCH that would be
          (5, 0, 1, 6, 4, 3, 2) (0-based), a different tuple.
        - Position numbers are 1-based; keep them so (they are shown to the user, D17).

    Complexity: O(L log L) time, O(L) memory; L ≤ 10.
    References: docs/ADFGVX_MODEL.md §3; course notes [N] Ex. 1.6 (pp. 24–25), Ex. 1.7
    (pp. 25–26); SPEC_ADFGVX.md §3.2.1, §5.4, §12.1; ASSUMPTIONS.md XA5, TRAPCASES.md XD2,
    XD5, XD13.
    """

    length = len(keyword)

    pairs = [(keyword[i], i) for i in range(0, length)]

    sorted_ = sorted(pairs)

    p = [0] * length

    for rank, (_letter, j) in enumerate(sorted_, start=1):
        p[j] = rank

    return tuple(p)


# STUDENT KERNEL
def column_lengths(n: int, length: int) -> tuple[int, ...]:
    """K22 — number of letters in each grid column when n letters are written row by row
    under ``length`` columns (incomplete last row).

    Contract
        n      : text length N ≥ 0.
        length : key length L ≥ 1.
        returns: (ℓ_0, …, ℓ_{L−1}) indexed by GRID position j (left to right), with
                 N = q·L + r, 0 ≤ r < L:
                     ℓ_j = q + 1  for j = 0 … r − 1   (the r LEFTMOST grid columns)
                     ℓ_j = q      for j = r … L − 1.
                 ValueError if n < 0 or length < 1.
    Invariants
        - Σ ℓ_j = N; the tuple is non-increasing; max − min ≤ 1;
        - the first N mod L entries are ⌈N / L⌉;
        - examples (SPEC_ADFGVX §5.5): (28, 10) → 3 3 3 3 3 3 3 3 2 2;
          (28, 7) → 4 4 4 4 4 4 4; (3, 5) → 1 1 1 0 0; (0, 4) → 0 0 0 0;
          (3466, 10) → six times 347, four times 346; (1, 1) → (1,).

    Pseudocode
        IF n < 0 OR length < 1 THEN FAIL with ValueError
        q ← n div length ;  r ← n mod length
        RETURN tuple of ( q + 1 IF j < r ELSE q ) FOR j FROM 0 TO length − 1

    Hints
        - The last row is filled FROM THE LEFT, so the empty cells are at the bottom
          RIGHT of the grid ([N] p. 24: "verschillende vakjes rechtsonder leeg"). The long
          columns are therefore the leftmost GRID columns — counted by grid position j,
          never by position number p_j. In [N] Ex. 1.6 (N = 28, L = 10) the short columns
          are grid columns 8 and 9, whose position numbers are 2 and 9 (OSYMANDIAS): when
          the ciphertext is cut in reading order, the 2nd piece is short, not the 9th and
          10th. Getting this wrong only shows up when N is not a multiple of L — the
          Opgave 3 data have N mod L ≠ 0 for every L ≥ 3 (docs/ADFGVX_MODEL.md §7).
        - No padding model: the plaintext is never padded [S XA9].

    Complexity: O(L).
    References: docs/ADFGVX_MODEL.md §4 ("Column lengths"), §5 step 1; course notes [N]
    pp. 24–25; SPEC_ADFGVX.md §3.2.1, §5.5, §12.1; ASSUMPTIONS.md XA9.
    """
    if n < 0 or length < 1:
        raise ValueError("n must be non-negative")
    q = n // length
    r = n % length

    return tuple(q + 1 if j < r else q for j in range(length))


# STUDENT KERNEL
def transpose(text: str, positions: Sequence[int]) -> str:
    """K23 — single columnar transposition (encryption direction).

    Contract
        text      : any string (no alphabet is assumed; ADFGVX passes the intermediate
                    text over A D F G V X, the tests also use plain letters).
        positions : a position tuple p of length L (permutation of 1..L, 1 ≤ L ≤ 10).
        returns   : a string of the same length: write ``text`` row by row under the L
                    grid columns (cell (row, j) holds text[row·L + j] while
                    row·L + j < N); column j reads top to bottom
                    col_j = text[j] text[j + L] text[j + 2L] …; output the columns in the
                    order of their position numbers: first the column with p_j = 1, then
                    p_j = 2, …, p_j = L.
    Invariants
        - len(result) = len(text); the result is a permutation of the characters of text
          (same letter counts);
        - untranspose(transpose(t, p), p) = t for every t and p (K24);
        - L = 1 is the identity; N = 0 gives "".
        Golden vectors (docs/ADFGVX_MODEL.md §6):
            COMPANYHASREACHEDPRIMARYGOAL, OSYMANDIAS → AHGARYDAHPLPCYNEOCRMOEASIMAR
            SENDARMOUREDCARTOHEADQUARTERSJ, AGAMEMNON → SRERNDDJAAUEEASDCQRRAMTRUHEOOT
              then MYCENAE → DEREEACRRUQUDAAOSJSMONERHRADTT
            FGAGVDVFXADGXVDGXFFGVGGAAGXG, DEUTSCH → DXGXFFDGGXGGVVVGVGFGGDFAAAXA

    Pseudocode
        L ← length(positions) ;  N ← length(text)
        sigma ← array of L entries
        FOR j FROM 0 TO L − 1 DO sigma[ positions[j] − 1 ] ← j END    ⟵ grid column read k-th
        out ← empty list of pieces
        FOR k FROM 0 TO L − 1 DO
            j ← sigma[k]
            append the characters text[j], text[j + L], text[j + 2L], … (while < N) to out
        END
        RETURN concatenation of out

    Hints
        - Compute σ (the grid column with position number k) inside this kernel (answer
          QX12); do not call reading_order of this module.
        - Grid position vs position number: positions[j] says WHEN column j is read; it is
          not the index of the column that is read j-th. Test both directions on
          DEUTSCH (2 3 7 6 5 1 4): the first piece is grid column 5 (letter C).
        - Column j is simply every L-th character starting at j; a slice with a step does
          this in one operation and handles the incomplete last row automatically (no
          explicit column lengths needed here).
        - Do not pad: with N not a multiple of L the last row is incomplete and the
          rightmost grid columns are one shorter ([N] p. 24).
        - Must work for N < L (some columns are empty) and N = 0 (returns "").

    Complexity: O(N + L) time and memory.
    References: docs/ADFGVX_MODEL.md §4 step 2, §6; course notes [N] Ex. 1.6 (pp. 24–25),
    Ex. 1.7 (pp. 25–26), Ex. 1.8 (p. 26); SPEC_ADFGVX.md §3.2.1, §5.6, §12.2;
    TRAPCASES.md XD2, XD5.
    """
    length = len(positions)
    sigma = [0] * length

    for j in range(length):
        sigma[positions[j] - 1] = j

    out = []

    for k in range(length):
        j = sigma[k]
        out.append(text[j::length])

    return "".join(out)


# STUDENT KERNEL
def untranspose(text: str, positions: Sequence[int]) -> str:
    """K24 — inverse of K23 (decryption direction).

    Contract
        text      : any string (the ciphertext, or a candidate ciphertext in phase 1).
        positions : a position tuple p of length L.
        returns   : the string t with transpose(t, p) = text; len(t) = len(text).
    Invariants
        - untranspose(transpose(t, p), p) = t for every string t (any length, including
          N < L and N a multiple of L) and every p; transpose(untranspose(c, p), p) = c;
        - the output is a permutation of the input; L = 1 is the identity.

    Pseudocode
        L ← length(positions) ;  N ← length(text)
        lengths ← column_lengths(N, L)                  ⟵ K22, by GRID position
        sigma ← array of L entries
        FOR j FROM 0 TO L − 1 DO sigma[ positions[j] − 1 ] ← j END
        columns ← array of L strings ;  start ← 0
        FOR k FROM 0 TO L − 1 DO                         ⟵ pieces in READING order
            j ← sigma[k]
            columns[j] ← text[start … start + lengths[j] − 1]
            start ← start + lengths[j]
        END
        result ← array of N characters
        FOR j FROM 0 TO L − 1 DO
            FOR row FROM 0 TO lengths[j] − 1 DO result[row · L + j] ← columns[j][row] END
        END
        RETURN result joined into a string

    Hints
        - The two traps of this cipher meet here: the pieces are cut in the order of the
          POSITION NUMBERS (k = 1, 2, …), but each piece's length is the length of its
          GRID column σ(k) (K22) — the long columns are the leftmost grid columns, not the
          first pieces. In [N] Ex. 1.6 the 2nd piece (grid column 8) has only 2 letters.
        - Writing a column back into every L-th cell is again a slice assignment with a
          step on a list of N characters.
        - Speed (phase 1 calls this inside every evaluation of K29, ≈ 10⁵–10⁶ times per
          solve on 3 466 letters): σ and the lengths depend only on (N, p); the work per
          call is O(N). If you need more speed, the cut positions of the pieces for a
          given L and order can be reused (SPEC_ADFGVX §13.1); measure with
          src/benchmarks/bench_adfgvx.py before optimising.
        - Compute σ inside the kernel (answer QX12), not with reading_order.

    Complexity: O(N + L) time and memory.
    References: docs/ADFGVX_MODEL.md §5 steps 1–2 and "Properties", §6; course notes [N]
    pp. 24–26; SPEC_ADFGVX.md §3.2.1, §5.5, §5.6, §12.2–12.3.
    """
    length = len(positions)
    n = len(text)
    lengths = column_lengths(n, length)
    sigma = [0] * length
    for j in range(length):
        sigma[positions[j] - 1] = j

    columns = [""] * length
    start = 0

    for k in range(length):
        j = sigma[k]
        columns[j] = text[start:start + lengths[j]]
        start += lengths[j]

    result = [""] * n

    for j in range(length):
        result[j::length] = columns[j]      # column j occupies positions j, j+l, j+2l, …
    return "".join(result)


