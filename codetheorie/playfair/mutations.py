"""Key mutations — student kernels K12-K15 (SPEC.md §4.4, ASSUMPTIONS.md B2).

A key is an immutable 25-letter string; every mutation returns a NEW string and leaves
its input unchanged. Probabilities of the kinds: ``config.MUTATION_PROBABILITIES``.
"""

import random

from codetheorie.playfair.config import MUTATION_PROBABILITIES

__all__ = ["MUTATION_PROBABILITIES", "mutate_key", "swap_columns", "swap_letters", "swap_rows"]


# STUDENT KERNEL
def swap_letters(key: str, i: int, j: int) -> str:
    """K12 — swap the letters at string positions i and j.

    Contract
        key    : 25-letter permutation of PLAYFAIR25.
        i, j   : positions 0..24, i ≠ j (position n = row n div 5, column n mod 5).
        returns: a new key equal to key except key[i] and key[j] exchanged.
    Example
        swap_letters(PALMERSTONBCDFGHIKQUVWXYZ, 0, 1) = APLMERSTONBCDFGHIKQUVWXYZ
    Invariants
        - result is a permutation of the same 25 letters; exactly 2 positions differ;
        - swap_letters(swap_letters(k, i, j), i, j) = k; the input string is unchanged.

    Pseudocode
        letters ← a COPY of key as a mutable list of 25 letters
        exchange letters[i] and letters[j]
        RETURN letters joined into one string
    Hints
        - Strings are immutable in Python, so converting to a list creates the copy you
          need; if you ever represent keys as lists, copy BEFORE changing — the annealing
          loop keeps references to "current" and "best" (K18).
        - Order of i and j does not matter.

    Complexity: O(25).
    References: SPEC.md §4.4, §11.9; ASSUMPTIONS.md B2; docs/PLAYFAIR_MODEL.md §8.
    """

    letters = list(key)
    letters[i], letters[j] = letters[j], letters[i]
    return "".join(letters)



# STUDENT KERNEL
def swap_rows(key: str, r1: int, r2: int) -> str:
    """K13 — swap two whole rows of the square.

    Contract
        r1, r2 : row numbers 0..4, r1 ≠ r2; row r is key[5r .. 5r + 4].
        returns: new key with the 5 letters of row r1 and row r2 exchanged.
    Example
        swap_rows(PALMERSTONBCDFGHIKQUVWXYZ, 0, 1) = RSTONPALMEBCDFGHIKQUVWXYZ
    Invariants
        - permutation of the same letters; exactly 10 positions differ;
        - the input string is unchanged.

    Pseudocode
        rows ← the 5 rows of key, as a list of 5-letter blocks (a copy)
        exchange rows[r1] and rows[r2]
        RETURN rows joined into one string

    Hints
        - Slices key[5·r : 5·r + 5] give a row.
        - A row swap is NOT one of the 25 equivalent shifts (those are cyclic), so it really
          changes the cipher; it helps the search escape when the right rows are found in a
          wrong order.

    Complexity: O(25).
    References: SPEC.md §4.4, §11.9; ASSUMPTIONS.md B2; docs/PLAYFAIR_MODEL.md §2, §8.
    """
    rows = [key[i:i + 5] for i in range(0, 25, 5)]

    rows[r1], rows[r2] = rows[r2], rows[r1]

    return "".join(rows)



# STUDENT KERNEL
def swap_columns(key: str, c1: int, c2: int) -> str:
    """K14 — swap two whole columns of the square.

    Contract
        c1, c2 : column numbers 0..4, c1 ≠ c2; column c consists of key[c], key[5 + c],
                 key[10 + c], key[15 + c], key[20 + c].
        returns: new key with these 5 letter pairs exchanged.
    Example
        swap_columns(PALMERSTONBCDFGHIKQUVWXYZ, 0, 1) = APLMESRTONCBDFGIHKQUWVXYZ
    Invariants
        - permutation of the same letters; exactly 10 positions differ;
        - the input string is unchanged.

    Pseudocode
        letters ← a COPY of key as a mutable list
        FOR r FROM 0 TO 4 DO
            exchange letters[5·r + c1] and letters[5·r + c2]
        END
        RETURN letters joined into one string


    Hints
        - Columns are "every 5th letter", not consecutive letters — the most common mistake
          is swapping a block of 5 consecutive letters (that is a row swap).

    Complexity: O(25).
    References: SPEC.md §4.4, §11.9; ASSUMPTIONS.md B2; docs/PLAYFAIR_MODEL.md §2, §8.
    """

    letters = list(key)

    for r in range(5):
        i = 5 * r + c1
        j = 5 * r + c2
        letters[i], letters[j] = letters[j], letters[i]
    return "".join(letters)


# STUDENT KERNEL
def mutate_key(key: str, rng: random.Random) -> str:
    """K15 — one random mutation: letter swap 90 %, row swap 5 %, column swap 5 %.

    Contract
        key    : 25-letter permutation of PLAYFAIR25.
        rng    : the run's random.Random (explicit seed) — never the global random module.
        returns: a NEW key ≠ key, produced by exactly one of
                   - swap_letters(key, i, j), i ≠ j uniform        with probability 0.90
                   - swap_rows(key, r1, r2),  r1 ≠ r2 uniform      with probability 0.05
                   - swap_columns(key, c1, c2), c1 ≠ c2 uniform    with probability 0.05
                 (MUTATION_PROBABILITIES = (0.90, 0.05, 0.05), answer Q07).
    Invariants
        - always a permutation of the same letters, always different from the input;
        - over 10 000 calls the shares of the three kinds are 0.90 / 0.05 / 0.05 within
          ± 0.015 (frequency test, SPEC §11.9).

    Pseudocode
        (p_letters, p_rows, p_columns) ← MUTATION_PROBABILITIES
        u ← next uniform number in [0, 1) from rng
        IF u < p_letters THEN
            (i, j) ← two DIFFERENT positions drawn uniformly from 0..24
            RETURN swap_letters(key, i, j)
        ELSE IF u < p_letters + p_rows THEN
            (r1, r2) ← two DIFFERENT rows drawn uniformly from 0..4
            RETURN swap_rows(key, r1, r2)
        ELSE
            (c1, c2) ← two DIFFERENT columns drawn uniformly from 0..4
            RETURN swap_columns(key, c1, c2)
        END

    Hints
        - Draw two distinct numbers in one go (random.Random.sample over a range of size
          25 or 5, taking 2) instead of "draw again while equal".
        - Use only the rng argument: the same seed must reproduce the same sequence of
          mutations, in every process (SPEC §3.4, §8.2).
        - Keep it cheap — it runs 300 000 times per run (benchmark item 3, SPEC §12.4).

    Complexity: O(25).
    References: SPEC.md §4.4, §7.5, §11.9; ASSUMPTIONS.md B2; docs/PLAYFAIR_MODEL.md §8.
    """

    p_letters, p_rows, p_columns = MUTATION_PROBABILITIES
    u = rng.random()
    if u < p_letters:
        i, j = rng.sample(range(25), 2)
        return swap_letters(key, i, j)

    elif u < p_letters + p_rows:
        r1, r2 = rng.sample(range(5), 2)
        return swap_rows(key, r1, r2)

    else:
        c1, c2 = rng.sample(range(5), 2)
        return swap_columns(key, c1, c2)

