"""Phase 1: the statistic that judges a column order — student kernels K27-K29.

SPEC_ADFGVX.md §4.5, §7.1; ASSUMPTIONS.md XB2 (answer QX01). With the right order the
digrams of the intermediate text are a monoalphabetic substitution of the plaintext
([N] p. 17), so a statistic that does not depend on the square can judge an order
(docs/ADFGVX_MODEL.md §8). The search over orders is generic (src/common/order_search.py)
and receives K29 as a callable (D15).

numpy MAY be used inside K27-K29, imported inside the function body, never at module
level (D30, answer QX06): ``encrypt``, ``decrypt``, ``check`` and ``morse`` must run
without numpy.
"""

from collections.abc import Sequence
from dataclasses import dataclass

from common.transposition import untranspose
from src.adfgvx.config import KEY_LENGTHS, PAIR_WEIGHT, RESTARTS, LABELS

__all__ = ["Phase1Params", "digram_ioc", "digram_pair_ioc", "transposition_score"]


@dataclass(frozen=True, slots=True)
class Phase1Params:
    key_lengths: tuple[int, ...] = KEY_LENGTHS
    restarts: int = RESTARTS
    pair_weight: float = PAIR_WEIGHT


# STUDENT KERNEL
def digram_ioc(intermediate: str) -> float:
    """K27 — index of coincidence of the digrams of an intermediate text.

    Contract
        intermediate : string over LABELS = "ADFGVX" of even length 2n (a candidate
                       intermediate text m = untranspose(c, p)).
        returns      : IoC_d(m) = Σ_{d=0}^{35} a_d (a_d − 1) / ( n (n − 1) ),
                       a_d = number of k with D_k = d, where D_k = m[2k] m[2k+1] are the
                       n NON-overlapping digrams (pairs at even offsets).
                       0.0 when n < 2 (D28). ValueError for an odd length.
    Invariants
        - 0 ≤ IoC_d ≤ 1; IoC_d = 1 iff all digrams are equal (n ≥ 2);
        - "" → 0.0; "ADFG" → 0.0 (AD, FG); "ADAD" → 1.0; "AAAAAD" → 1/3 (AA, AA, AD);
        - for the right order IoC_d = the IoC of the plaintext symbols, for EVERY square
          (a bijection keeps the counts);
        - expected values (docs/ADFGVX_MODEL.md §8, 1 733 symbols of the fixtures): right
          order 0.061 – 0.094; best wrong key length ≤ 0.05; uniformly random digrams
          ≈ 1/36 ≈ 0.0278.

    Pseudocode
        IF length(intermediate) is odd THEN FAIL with ValueError
        n ← length(intermediate) ÷ 2
        IF n < 2 THEN RETURN 0.0
        counts ← 36 zeros
        FOR k FROM 0 TO n − 1 DO
            d ← 6 · idx(intermediate[2k]) + idx(intermediate[2k + 1])   ⟵ idx in "ADFGVX"
            counts[d] ← counts[d] + 1
        END
        RETURN ( Σ over d of counts[d] · (counts[d] − 1) ) ÷ ( n · (n − 1) )

    Hints
        - Non-overlapping pairs: the digram boundaries are at even offsets of the
          intermediate text; "ADAD" has the digrams AD, AD (not AD, DA, AD).
        - The order of the two labels matters (AD ≠ DA): they are row and column of a
          cell, row label first (docs/ADFGVX_MODEL.md §2).
        - Use real division; n (n − 1) can exceed 2³¹ only for huge texts (Python ints
          do not overflow anyway).
        - Speed: phase 1 evaluates K29 (which calls this) ≈ 10⁵–10⁶ times per solve.
          Counting digrams as small integers 0…35 in a list is much faster than counting
          two-letter strings in a dict; mapping letters to 0…5 once per text (a
          translation table, or bytes) helps too. With numpy (allowed here, import it
          inside the function [S XC1], D30): convert the text to an integer array once,
          form d = 6·a + b with slicing, and count with a bincount.

    Complexity: O(n) time, O(1) extra memory (36 counters).
    References: SPEC_ADFGVX.md §4.5, §7.1, §12.4; ASSUMPTIONS.md XB2, XC1;
    docs/ADFGVX_MODEL.md §8; course notes [N] p. 17 (frequency analysis of a
    monoalphabetic substitution).
    """
    if len(intermediate) % 2 != 0:
        raise ValueError("intermediate length must be even")

    n = len(intermediate) // 2
    if n < 2:
        return 0.0

    counts = [0] * 36

    for k in range(n):
        d = 6 * LABELS.index(intermediate[2 * k]) + LABELS.index(intermediate[2 * k + 1])
        counts[d] = counts[d] + 1

    numerator = sum(count * (count - 1) for count in counts)
    denominator = n * (n - 1)

    return numerator / denominator


# STUDENT KERNEL
def digram_pair_ioc(intermediate: str) -> float:
    """K28 — index of coincidence of consecutive digram pairs (bigrams of symbols).

    Contract
        intermediate : string over LABELS of even length 2n.
        returns      : IoC_p(m) = Σ_{(d,e)} b_{d,e} (b_{d,e} − 1) / ( n′ (n′ − 1) ),
                       b_{d,e} = number of k with (D_k, D_{k+1}) = (d, e), over the
                       OVERLAPPING pairs k = 0 … n − 2, so n′ = n − 1 pairs; 1 296 possible
                       values (d, e) (answer QX01). 0.0 when n′ < 2 (D28).
                       ValueError for an odd length.
    Invariants
        - 0 ≤ IoC_p ≤ 1;
        - "ADADAD" → 1.0 (digrams AD AD AD, pairs (AD,AD), (AD,AD));
          "ADADFG" → 0.0 (pairs (AD,AD), (AD,FG)); "ADAD" → 0.0 (one pair only);
        - uniformly random pairs ≈ 1/1296 ≈ 0.00077; the right order is far higher (not
          measured in the sources).

    Pseudocode
        IF length(intermediate) is odd THEN FAIL with ValueError
        n ← length(intermediate) ÷ 2 ;  pairs ← n − 1
        IF pairs < 2 THEN RETURN 0.0
        digrams ← [ 6 · idx(m[2k]) + idx(m[2k + 1]) FOR k FROM 0 TO n − 1 ]
        counts ← 1296 zeros
        FOR k FROM 0 TO n − 2 DO
            counts[ 36 · digrams[k] + digrams[k + 1] ] ← counts[…] + 1
        END
        RETURN ( Σ counts[x] · (counts[x] − 1) ) ÷ ( pairs · (pairs − 1) )

    Hints
        - OVERLAPPING pairs of digrams (D_0,D_1), (D_1,D_2), … (answer QX01) — not
          (D_0,D_1), (D_2,D_3). Each digram is 2 letters, so a pair spans 4 letters, and
          consecutive pairs start 2 letters apart.
        - Why this term exists (docs/ADFGVX_MODEL.md §8): for even L every order that keeps
          the column pairs (2i, 2i+1) together keeps all digrams, so IoC_d cannot see the
          ORDER of the pairs; IoC_p sees which digram follows which.
        - Encode a pair as one integer 36·d + e (0…1295) and count in a flat list (or with
          numpy, imported inside the function: a bincount of 36·d[:-1] + d[1:]).

    Complexity: O(n) time, O(1296) memory.
    References: SPEC_ADFGVX.md §4.5, §7.1 (answer QX01), §12.4; ASSUMPTIONS.md XB2;
    docs/ADFGVX_MODEL.md §8; course notes [N] p. 17.
    """
    if len(intermediate) % 2 != 0:
        raise ValueError("intermediate length must be even")
    n = len(intermediate) // 2
    pairs = n - 1
    if pairs < 2:
        return 0.0

    digrams = [
        6 * LABELS.index(intermediate[2 * k])
        + LABELS.index(intermediate[2 * k + 1])
        for k in range(n)
    ]

    counts = [0] * 1296
    for k in range(n-1):
        idx = 36 * digrams[k] + digrams[k + 1]
        counts[idx] += 1

    numerator = sum(count * (count - 1) for count in counts)
    denominator = pairs * (pairs - 1)

    return numerator / denominator


# STUDENT KERNEL
def transposition_score(ciphertext: str, positions: Sequence[int],
                        pair_weight: float) -> float:
    """K29 — phase-1 statistic of a candidate column order (higher = better).

    Contract
        ciphertext  : the validated ciphertext, letters of LABELS, even length N.
        positions   : candidate position tuple p (length L, 1 ≤ L ≤ 10).
        pair_weight : λ ≥ 0 (default 1.0, flag --pair-weight) [S XB2].
        returns     : score(c, p) = IoC_d(m) + λ · IoC_p(m) with m = untranspose(c, p)
                      (K24, K27, K28).
    Invariants
        - 0 ≤ score ≤ 1 + λ;
        - for even L: score(c, p) = score(c, p′) with p′ = equivalent_positions(p) (the
          two columns inside every pair swapped, §5.8): p′ reverses every digram, a
          bijection of the 36 values, so all counts are permuted only;
        - on real text, the true order scores STRICTLY higher than the order with two
          adjacent column PAIRS exchanged (K32 at an even i, clarification C1): the digrams
          are the same, only IoC_p sees their new sequence (test on the fixtures,
          SPEC_ADFGVX §12.4);
        - typical IoC_d at the true order 0.061 – 0.094, best wrong L ≤ 0.05.

    Pseudocode
        m ← untranspose(ciphertext, positions)                     ⟵ K24
        RETURN digram_ioc(m) + pair_weight · digram_pair_ioc(m)     ⟵ K27, K28

    Hints
        - This is the inner function of the phase-1 climb: ≈ 200 neighbours per scan ×
          many scans × 60 restarts × 10 key lengths. It dominates phase 1.
        - Speed-ups (SPEC_ADFGVX §13.1): for a fixed L the ciphertext is cut into L pieces
          whose lengths depend only on N, L and p; you can avoid building the whole
          intermediate string by counting digram indices directly from the pieces; map the
          ciphertext letters to integers 0…5 once (they never change) — e.g. cache per
          ciphertext; with numpy (import inside the function, D30) interleave integer
          arrays and use bincount. Keep the result exactly equal to the formula above:
          the tests compare K29 with K27(K24) + λ·K28(K24) to 1e-12 (use the same
          arithmetic, or make sure it is exact).
        - Do not cache state in module globals that would make results depend on the
          call order or the process; a cache keyed by the ciphertext is fine.

    Complexity: O(N) per call (plus the cost of K24).
    References: SPEC_ADFGVX.md §4.5, §7.1, §7.3–7.5, §12.4, §13.1; ASSUMPTIONS.md XB2,
    XC1; docs/ADFGVX_MODEL.md §5 ("Equivalent keys"), §8; course notes [N] p. 17,
    pp. 24–26.
    """
    m = untranspose(ciphertext, positions)
    return digram_ioc(m) + pair_weight * digram_pair_ioc(m)
