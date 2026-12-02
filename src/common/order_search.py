"""Search over column orders — student kernels K30-K35 (SPEC_ADFGVX.md §3.2.2, §7.2-7.3).

Generic: the climb knows nothing of ADFGVX; the statistic is passed in as ``score``
(higher = better), as :func:`src.common.annealing.anneal` takes its score [S XC4 (b)].
An order is a position tuple (:mod:`src.common.transposition`), indexed by GRID position.

Infrastructure here (D20): :class:`ClimbResult`, :func:`random_positions`.
"""

import random
from collections.abc import Callable
from dataclasses import dataclass

from src.common.transposition import Positions

__all__ = ["ClimbResult", "climb_order", "move_column_block", "move_one_column",
           "order_neighbours", "random_positions", "swap_column_blocks", "swap_two_columns"]


@dataclass(frozen=True, slots=True)
class ClimbResult:
    positions: Positions  # local optimum reached
    score: float  # score(positions)
    evaluations: int  # number of calls of score, including the initial one
    improvements: int  # number of accepted (strictly better) moves


def random_positions(rng: random.Random, length: int) -> Positions:
    """Infra (D20): a uniformly random order of ``length`` columns, drawn with ``rng``."""
    if length < 1:
        raise ValueError("length must be >= 1")
    order = list(range(1, length + 1))
    rng.shuffle(order)
    return tuple(order)


# STUDENT KERNEL
def swap_two_columns(p: Positions, i: int, j: int) -> Positions:
    """K30 — move "swap two columns": exchange the position numbers of grid columns i, j.

    Contract
        p      : position tuple of length L (permutation of 1..L).
        i, j   : grid positions, 0 ≤ i, j < L, i ≠ j; anything else → ValueError.
        returns: a NEW tuple q with q_i = p_j, q_j = p_i and q_k = p_k otherwise.
    Invariants
        - q is a permutation of 1..L, q ≠ p, exactly two entries differ;
        - swap_two_columns(swap_two_columns(p, i, j), i, j) = p; p itself is unchanged;
        - example (SPEC_ADFGVX §7.2): p = (7, 8, 10, 5, 1, 6, 3, 4, 2, 9), (i, j) = (0, 9)
          → (9, 8, 10, 5, 1, 6, 3, 4, 2, 7).

    Pseudocode
        L ← length(p)
        IF NOT (0 ≤ i < L AND 0 ≤ j < L AND i ≠ j) THEN FAIL with ValueError
        q ← a mutable COPY of p
        exchange q[i] and q[j]
        RETURN q as an immutable tuple

    Hints
        - The indices are GRID positions (where the column stands in the grid), not
          position numbers (when it is read). Swapping two entries of p is the same as
          exchanging two columns of the grid.
        - Tuples are immutable, so a list copy is needed; never change p in place — the
          climb (K35) keeps p as its current state while it tries neighbours.
        - Negative indices must be rejected explicitly (Python would accept −1).

    Complexity: O(L).
    References: SPEC_ADFGVX.md §3.2.2, §7.2, §12.5; ASSUMPTIONS.md XB3;
    docs/ADFGVX_MODEL.md §8 (moves of the prototype).
    """
    length = len(p)
    if not (0 <= i < length and 0 <= j < length and i != j):
        raise ValueError("index out of range")
    q = list(p)
    q[i], q[j] = q[j], q[i]
    return tuple(q)


# STUDENT KERNEL
def move_one_column(p: Positions, i: int, j: int) -> Positions:
    """K31 — move "move one column": take grid column i out and insert it at index j.

    Contract
        p      : position tuple of length L.
        i, j   : 0 ≤ i, j < L, i ≠ j; anything else → ValueError.
        returns: remove p_i from the sequence, then insert it so that it stands at index j
                 of the RESULT (the other entries keep their relative order).
    Invariants
        - a permutation of 1..L, ≠ p; p is unchanged;
        - for |i − j| = 1 this equals swap_two_columns(p, i, j) (allowed: different moves
          may give the same tuple, SPEC_ADFGVX §12.5);
        - example: p = (7, 8, 10, 5, 1, 6, 3, 4, 2, 9), (0, 9)
          → (8, 10, 5, 1, 6, 3, 4, 2, 9, 7).

    Pseudocode
        L ← length(p)
        IF NOT (0 ≤ i < L AND 0 ≤ j < L AND i ≠ j) THEN FAIL with ValueError
        rest ← COPY of p without the entry at index i      ⟵ length L − 1
        insert p[i] into rest at index j
        RETURN rest as a tuple

    Hints
        - "Index j of the result" (not of the input): after removing entry i, inserting
          at j places it exactly at result[j]. Check with the example above.
        - Compared with K30 this keeps the neighbours of the other columns together, which
          matters when several columns already form correct digrams.

    Complexity: O(L).
    References: SPEC_ADFGVX.md §3.2.2, §7.2, §12.5; ASSUMPTIONS.md XB3.
    """

    length = len(p)
    if not (0 <= i < length and 0 <= j < length and i != j):
        raise ValueError("index out of range")

    rest = list(p)
    t = rest.pop(i)
    rest.insert(j, t)

    return tuple(rest)


# STUDENT KERNEL
def swap_column_blocks(p: Positions, i: int) -> Positions:
    """K32 — move "swap two adjacent blocks of two columns" starting at grid column i.

    Contract
        p      : position tuple of length L (L ≥ 4 for any valid i).
        i      : 0 ≤ i ≤ L − 4; anything else (also every i when L < 4) → ValueError.
        returns: (p_i, p_{i+1}, p_{i+2}, p_{i+3}) → (p_{i+2}, p_{i+3}, p_i, p_{i+1}); all
                 other entries unchanged.
    Invariants
        - a permutation of 1..L, ≠ p (all entries differ, so the block exchange always
          changes the tuple); p is unchanged; applying it twice gives p back;
        - example: p = (7, 8, 10, 5, 1, 6, 3, 4, 2, 9), i = 0
          → (10, 5, 7, 8, 1, 6, 3, 4, 2, 9).

    Pseudocode
        L ← length(p)
        IF NOT (0 ≤ i ≤ L − 4) THEN FAIL with ValueError
        q ← COPY of p
        q[i], q[i+1], q[i+2], q[i+3] ← p[i+2], p[i+3], p[i], p[i+1]
        RETURN q as a tuple

    Hints
        - Why block moves are needed (docs/ADFGVX_MODEL.md §8, SPEC_ADFGVX §7.2): once two
          grid columns together form correct digrams (for even L, grid columns 2i and
          2i+1 of the true order), any single-column move breaks that pair and the score
          drops, so a climb with K30/K31 only gets stuck. A block move relocates a pair as
          a whole. For even L, exchanging two adjacent column PAIRS at an even i keeps
          every digram and changes only their sequence — only the second term of K29
          (IoC of digram pairs) sees it.
        - Do not confuse this with the equivalent key of even L (§5.8), which swaps the two
          columns INSIDE every pair and scores exactly the same.

    Complexity: O(L).
    References: SPEC_ADFGVX.md §3.2.2, §7.1 (clarification C1), §7.2, §12.4–12.5;
    ASSUMPTIONS.md XB2, XB3; docs/ADFGVX_MODEL.md §8.
    """

    length = len(p)
    if not (0 <= i <= length - 4):
        raise ValueError("index out of range")

    q = list(p)
    q[i], q[i + 1], q[i + 2], q[i + 3] = p[i + 2], p[i + 3], p[i], p[i + 1]

    return tuple(q)


# STUDENT KERNEL
def move_column_block(p: Positions, i: int, j: int) -> Positions:
    """K33 — move "move a block of two columns": take (p_i, p_{i+1}) out and insert the
    pair so that it starts at index j of the result.

    Contract
        p      : position tuple of length L (L ≥ 3 for any valid (i, j)).
        i, j   : 0 ≤ i ≤ L − 2, 0 ≤ j ≤ L − 2, i ≠ j; anything else → ValueError.
        returns: rest = p without entries i and i+1 (length L − 2); insert the two
                 entries (p_i, p_{i+1}), in this order, at index j of rest.
    Invariants
        - a permutation of 1..L, ≠ p; p unchanged; the pair stays adjacent and in order;
        - example: p = (7, 8, 10, 5, 1, 6, 3, 4, 2, 9), (0, 8)
          → (10, 5, 1, 6, 3, 4, 2, 9, 7, 8).

    Pseudocode
        L ← length(p)
        IF NOT (0 ≤ i ≤ L − 2 AND 0 ≤ j ≤ L − 2 AND i ≠ j) THEN FAIL with ValueError
        block ← ( p[i], p[i+1] )
        rest ← COPY of p without the entries at i and i+1
        insert block into rest so that block[0] is at index j     ⟵ result has length L
        RETURN rest as a tuple

    Hints
        - Like K31, "index j" refers to the result. With j = L − 2 the block ends at the
          right edge.
        - For L = 2 there is no valid (i, j) (both must be 0); for L < 3 no block move
          differs from a single move (SPEC_ADFGVX §7.2).
        - See K32 for why block moves matter.

    Complexity: O(L).
    References: SPEC_ADFGVX.md §3.2.2, §7.2, §12.5; ASSUMPTIONS.md XB3;
    docs/ADFGVX_MODEL.md §8.
    """
    length = len(p)
    if not (0 <= i <= length -2 and 0 <= j <= length -2 and i != j):
        raise ValueError("index out of range")
    rest = list(p)
    block = (rest.pop(i), rest.pop(i))
    rest[j:j] = block

    return tuple(rest)


# STUDENT KERNEL
def order_neighbours(p: Positions, rng: random.Random) -> list[Positions]:
    """K34 — the neighbourhood of an order under the four moves K30-K33.

    Contract
        p      : position tuple of length L.
        rng    : the climb's random.Random (explicit seed) — the only source of randomness.
        returns: a list containing every DISTINCT tuple q ≠ p that one move of K30, K31,
                 K32 or K33 with valid arguments produces, each exactly once, in an order
                 drawn with rng (how is your choice, e.g. a shuffle of the list).
    Invariants
        - no duplicates; p is not in the list; L = 1 → [];
        - the set of the list = the union of K30(p, i, j), K31(p, i, j), K32(p, i),
          K33(p, i, j) over all valid arguments, minus p (the test compares exactly this);
        - the same rng state gives the same list (determinism for a seed).

    Pseudocode
        L ← length(p) ;  seen ← empty set ;  result ← empty list
        FOR EACH valid (i, j) of K30, K31, K33 and each valid i of K32 DO
            q ← the move applied to p
            IF q ≠ p AND q NOT IN seen THEN add q to seen ; append q to result END
        END
        shuffle result with rng
        RETURN result

    Hints
        - Different moves often give the same tuple (e.g. K31 with |i − j| = 1 equals a
          K30 swap; for small L many coincide); a set removes duplicates, but keep a list
          for the order, because the iteration order of a set of tuples is not something
          to rely on for reproducibility — build the list in a fixed order, then shuffle
          it with rng.
        - Size: at most C(L,2) + L(L−1) + (L−3) + (L−1)(L−2) moves before removing
          duplicates (45 + 90 + 7 + 72 = 214 for L = 10); with ≈ 1 ms per K29 evaluation
          one full scan costs ≈ 0.2 s. Random order matters for first improvement: a fixed
          order would always prefer the same kind of move.
        - Do not draw randomness from the module-level random functions; only rng.

    Complexity: O(L³) time (O(L²) moves of O(L) each), O(L³) memory.
    References: SPEC_ADFGVX.md §3.2.2, §7.2, §12.5; ASSUMPTIONS.md XB3.

    """
    length = len(p)
    seen = set()
    result = []
    def add_neighbour(q: Positions) -> None:
        if q != p and q not in seen:
            seen.add(q)
            result.append(q)

    # K30: swap two columns
    for i in range(length):
        for j in range(i + 1, length):
            add_neighbour(swap_two_columns(p, i, j))
    # K31: move one column
    for i in range(length):
        for j in range(length):
            if i != j:
                add_neighbour(move_one_column(p, i, j))

    # K32: swap_column_blocks
    for i in range(length - 3):
        add_neighbour(swap_column_blocks(p, i))

    # K33: move_column_block
    for i in range(length - 1):
        for j in range(length - 1):
            if i != j:
                add_neighbour(move_column_block(p, i, j))

    rng.shuffle(result)
    return result


# STUDENT KERNEL
def climb_order(initial: Positions, score: Callable[[Positions], float],
                rng: random.Random) -> ClimbResult:
    """K35 — one greedy first-improvement hill climb over orders (one restart).

    Contract
        initial: start order (drawn by the infrastructure with random_positions).
        score  : order → float, higher = better (in solve: K29 bound to the ciphertext and
                 λ; in tests: toy scores). Treat it as expensive and as a black box.
        rng    : explicit random.Random of this restart; pass it to order_neighbours.
        returns: ClimbResult(positions, score, evaluations, improvements) where positions
                 is a local optimum: no neighbour (K34) has a STRICTLY higher score;
                 score = score(positions); evaluations = number of calls of score,
                 INCLUDING the initial one; improvements = number of accepted moves.
    Invariants
        - result.score ≥ score(initial); improvements = 0 ⇔ positions = initial;
        - with a constant score: positions = initial, improvements = 0,
          evaluations = 1 + len(order_neighbours(initial, rng)) (SPEC_ADFGVX §12.5);
        - with the toy score q ↦ −#{j : q_j ≠ j + 1} the climb reaches (1, …, L), score 0.

    Pseudocode
        current ← initial ;  s ← score(current) ;  evaluations ← 1 ;  improvements ← 0
        REPEAT
            improved ← false
            FOR EACH q IN order_neighbours(current, rng) DO
                t ← score(q) ;  evaluations ← evaluations + 1
                IF t > s THEN
                    current ← q ;  s ← t ;  improvements ← improvements + 1
                    improved ← true ;  LEAVE the FOR loop          ⟵ first improvement
                END
            END
        UNTIL NOT improved
        RETURN ClimbResult(current, s, evaluations, improvements)

    Hints
        - First improvement [docs/ADFGVX_MODEL.md §8]: accept the FIRST strictly better
          neighbour and start a new scan from it (new neighbour list); do not evaluate
          the whole neighbourhood first (best improvement is slower per step).
        - Strictly better (>): with ≥ the climb could cycle between equal orders (for even
          L the equivalent order of §5.8 always has the same score).
        - Keep the score of the current order; never re-score it.
        - Restarts are done by the orchestration (R = 60 per key length, each with its own
          derived seed, SPEC_ADFGVX §7.4, §9.2), not here. Do not create a new
          random.Random here and do not use the global random module.
        - Termination is guaranteed: every accepted move strictly increases s and there
          are finitely many orders.

    Complexity: O(I · |N(p)| · cost(score)) for I improvements in the worst case;
    O(L³) memory for one neighbour list.
    References: SPEC_ADFGVX.md §3.2.2, §7.3, §7.4, §12.5; ASSUMPTIONS.md XB3 (answer
    QX08 (b)); docs/ADFGVX_MODEL.md §8.
    """

    current = initial
    s = score(current)

    evaluations = 1
    improvements = 0
    while True:
        improved = False

        for q in order_neighbours(current, rng):
            t = score(q)
            evaluations += 1

            if t > s:
                current = q
                s = t
                improvements += 1
                improved = True
                break

        if not improved:
            break

    return ClimbResult(
        positions=current,
        score=s,
        evaluations=evaluations,
        improvements=improvements
    )


