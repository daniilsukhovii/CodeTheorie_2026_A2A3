"""Phase 2: the substitution square per language — student kernels K36-K42.

SPEC_ADFGVX.md §4.6, §8; ASSUMPTIONS.md XA8 (b), XB5, XB6; DECISIONS.md S05 (the letter
digrams K42: the min(n, 26) most frequent digrams always hold letters). A **substitution
key** is a square string (36 symbols): the symbol of digram index ``d`` is ``key[d]``, so
the key found by phase 2 *is* the square. The search reuses the shared kernels K08
``ngram_score`` (inside K39) and K16-K18 (inside K41).

numpy MAY be used inside K41 (and K27-K29), imported inside the function body, never at
module level (D30; decision S08, AUD3-4); K41 uses it, which is why ``solve`` needs numpy.
"""
import random
from collections.abc import Callable
from dataclasses import dataclass

from src.adfgvx.config import DIGIT_PENALTY, ITERATIONS_PER_STEP, LABELS, T0, T_STEP
from src.common.alphabet import AZ
from src.common.annealing import AnnealResult, StepInfo, anneal, linear_schedule
from src.common.langdata import NGramTable
from src.common.scoring import ngram_score

__all__ = ["Phase2Params", "frequency_rank_key", "letter_digrams", "mutate_substitution",
           "search_substitution", "swap_symbols", "symbol_average_score", "symbol_score"]


@dataclass(frozen=True, slots=True)
class Phase2Params:
    t0: float = T0
    t_step: float = T_STEP
    iterations_per_step: int = ITERATIONS_PER_STEP
    digit_penalty: float = DIGIT_PENALTY


# STUDENT KERNEL
def swap_symbols(key: str, i: int, j: int) -> str:
    """K36 — swap the symbols at positions i and j of a substitution key.

    Contract
        key    : 36-symbol substitution key (a square string).
        i, j   : 0 ≤ i, j < 36, i ≠ j; anything else → ValueError.
        returns: a NEW string equal to key with key[i] and key[j] exchanged.
    Invariants
        - a permutation of the same 36 symbols; exactly two positions differ;
        - swap_symbols(swap_symbols(k, i, j), i, j) = k; the input is unchanged;
        - example: swap_symbols(KZWR1F9B6CL5Q7JPGXEVY3AN8ODH02U4ISTM, 0, 35)
          = MZWR1F9B6CL5Q7JPGXEVY3AN8ODH02U4ISTK.

    Pseudocode
        IF NOT (0 ≤ i < 36 AND 0 ≤ j < 36 AND i ≠ j) THEN FAIL with ValueError
        symbols ← a COPY of key as a mutable list
        exchange symbols[i] and symbols[j]
        RETURN symbols joined into a string

    Hints
        - Copy before mutating: the annealing loop (K18) keeps references to "current" and
          "best"; with Python strings the copy is automatic, with a list state you must copy
          explicitly.
        - Reject negative indices explicitly (Python would accept −1).
        - Same idea as K12 swap_letters of Opgave 2, on 36 instead of 25 positions.

    Complexity: O(36).
    References: SPEC_ADFGVX.md §4.6, §8.4, §12.6; ASSUMPTIONS.md XB5.
    """
    if not (0 <= i < 36 and 0 <= j < 36 and i != j):
        raise ValueError()
    symbols = list(key)
    symbols[i], symbols[j] = symbols[j], symbols[i]
    return ''.join(symbols)


# STUDENT KERNEL
def mutate_substitution(key: str, rng: random.Random,
                        letter_digrams: frozenset[int] = frozenset()) -> str:
    """K37 — the phase-2 mutation: swap two different positions drawn with rng, never a
    swap that puts a digit on a letter digram (decision S05).

    Contract
        key            : 36-symbol substitution key.
        rng            : the run's random.Random (explicit seed) — never the module-level
                         random.
        letter_digrams : digram indices that must hold letters (K42 of the run's
                         intermediate text, computed once by K41); default: the empty set.
        returns        : swap_symbols(key, i, j) for a pair i ≠ j drawn with rng, uniformly
                         over the ALLOWED unordered pairs. The pair {i, j} is allowed unless
                         the swap puts a digit on a letter digram, i.e. it is FORBIDDEN iff
                           (key[i] is a digit AND j ∈ letter_digrams)  OR
                           (key[j] is a digit AND i ∈ letter_digrams).
                         With the empty set all 630 pairs are allowed: the K37 of before
                         S05 (uniform over the 630 pairs matches [S XB5]).
    Invariants
        - always a permutation of key, always ≠ key, exactly two positions differ;
        - if every letter digram holds a letter in key, every letter digram holds a letter
          in the result, so the rule holds along a whole annealing run (S05);
        - every allowed pair can be drawn, a forbidden pair never;
        - mutate_substitution(k, rng) and mutate_substitution(k, rng, ∅) give the same
          result for equal rng states (the default keeps K18's call mutate(key, rng));
        - the same rng state gives the same result.

    Pseudocode
        REPEAT
            i ← uniform integer in 0 … 35 from rng
            j ← uniform integer in 0 … 34 from rng
            IF j ≥ i THEN j ← j + 1 END            ⟵ j ≠ i without a retry
            forbidden ← ( key[i] is a digit AND j ∈ letter_digrams )
                        OR ( key[j] is a digit AND i ∈ letter_digrams )
        UNTIL NOT forbidden                        ⟵ rejection keeps the draw uniform
        RETURN swap_symbols(key, i, j)

    Hints
        - Rejection sampling over the uniform ordered pairs is uniform over the allowed
          unordered pairs, because the condition is symmetric in i and j. It always ends:
          two positions that both hold letters form an allowed pair, and a key has 26
          letters. Expected draws: 630 / (number of allowed pairs); with 26 letter digrams
          that all hold letters only letter–letter swaps among them and swaps among the
          other 10 cells are allowed, 325 + 45 = 370 pairs, ≈ 1.7 draws per call.
        - With the empty set no pair is rejected, so the loop consumes exactly the random
          numbers of the old K37: a seed reproduces the old runs (SPEC_ADFGVX §9.2).
        - letter_digrams is a frozenset: membership is O(1). Do not recompute it here; K41
          computes it once per run with K42 and binds it (closure or functools.partial).
        - Swaps of two digits, or of two cells whose digrams never occur, do not change the
          score (Δ = 0, always accepted by K16); they are allowed swaps and are drawn like
          the others (uniform over the allowed pairs, S05).
        - Drawing i and j independently from 0 … 35 can give i = j, which K36 rejects;
          either redraw or use the shift trick of the pseudocode (rng.sample of two
          positions also works).
        - Only swaps are used [S XB5]: unlike Playfair there are no row/column moves,
          because rows and columns of the ADFGVX square have no meaning for the cipher.

    Complexity: O(36) expected (O(1) per draw plus the copy of K36).
    References: SPEC_ADFGVX.md §4.6, §8.4, §12.6 (decision S05); ASSUMPTIONS.md XB5, XA8 (b);
    DECISIONS.md S05, D36, D37.
    """
    while True:
        i = rng.randint(0, 35)
        j = rng.randint(0, 34)

        if j >= i:
            j += 1

        forbidden = (
            (key[i].isdigit() and j in letter_digrams)
            or (key[j].isdigit() and i in letter_digrams)
        )

        if not forbidden:
            return swap_symbols(key, i, j)


# STUDENT KERNEL
def frequency_rank_key(intermediate: str, unigram: NGramTable) -> str:
    """K38 — initial substitution key by frequency rank.

    Contract
        intermediate : the candidate's intermediate text (even length, over LABELS).
        unigram      : the CT2 1-gram table of the run's language, projected onto A–Z and
                       renormalised (unigram.n = 1, unigram.logp[i] = ln P(letter i),
                       i = 0 for A … 25 for Z) (answer QX13).
        returns      : a key (permutation of SYMBOLS) that gives the most frequent digram
                       the most probable letter, the second most frequent digram the
                       second most probable letter, …, and the 10 least frequent digrams
                       the digits:
                         a_d          = count of digram d in intermediate, d = 0 … 35
                         digram order = d sorted by (−a_d, d)          (ties: lower index)
                         symbol order = letters sorted by (−logp, letter), then 0 1 … 9
                         key[digram order[r]] = symbol order[r],  r = 0 … 35.
    Invariants
        - a permutation of the 36 symbols A–Z 0–9;
        - deterministic: no randomness (the restarts of one (candidate, language) differ
          only through the annealing rng, SPEC_ADFGVX §8.3);
        - on "ADADADFG" with the en table: key[1] (digram AD, 3 times) is the most probable
          letter, key[15] (FG, once) the second most probable, key[26:] = "0123456789"
          (all other digrams have count 0, so they follow in index order 0, 2, 3, …);
        - every letter digram of intermediate (K42, the same ranking and tie rule) holds a
          letter, as K41 requires of its initial key (decision S05).

    Pseudocode
        counts ← 36 zeros
        FOR EACH digram d of intermediate (pairs at even offsets) DO counts[d] ← counts[d] + 1 END
        digram_order ← indices 0 … 35 sorted by ( −counts[d] , d )
        letters ← "A" … "Z" sorted by ( −unigram.logp[letter] , letter )
        symbols ← letters followed by "0", "1", …, "9"
        key ← array of 36 entries
        FOR r FROM 0 TO 35 DO key[ digram_order[r] ] ← symbols[r] END
        RETURN key joined into a string

    Hints
        - The key is indexed by DIGRAM INDEX d = 6·row + column (row label first), the same
          index as the square string, so the result can be used directly as the square.
        - Digits go after the letters (answer QX13): the tables give them no frequency.
          With decision S05 this also gives every letter digram (K42) a letter, which K37
          then keeps for the whole run; the body needs no change for S05.
        - Ties as D28: equal counts → lower digram index first; equal probabilities →
          alphabetical. Sorting with a tuple key handles both.
        - This is a starting point only; phase 2 (K41) does the real work. With 1 733
          symbols the frequency ranks of E, T, A, … are only roughly right.

    Complexity: O(N + 36 log 36).
    References: SPEC_ADFGVX.md §4.6, §8.3, §12.6; ASSUMPTIONS.md XB5 (answer QX13), XA8 (b);
    docs/LANGUAGE_DATA.md §1; course notes [N] p. 17 (frequency analysis).
    """
    counts = [0] * 36

    for k in range(0, len(intermediate), 2):
        d = (
            6 * LABELS.index(intermediate[k])
            + LABELS.index(intermediate[k + 1])
        )
        counts[d] += 1

    digram_order = sorted(
        range(36),
        key=lambda d: (-counts[d], d)
    )
    letters = sorted(
        AZ,
        key=lambda letter: (
            -unigram.logp[ord(letter) - ord("A")],
            letter
        )
    )

    symbols = letters + list("0123456789")

    key = [""] * 36
    for r in range(36):
        key[digram_order[r]] = symbols[r]

    return "".join(key)


# STUDENT KERNEL
def symbol_score(text: str, table: NGramTable, digit_penalty: float) -> float:
    """K39 — phase-2 score of a candidate decryption with the digit rule (a SUM, in nats).

    Contract
        text          : candidate plaintext over SYMBOLS = A–Z 0–9 (any length, may be "").
        table         : the 4-gram NGramTable of one language (A–Z only, no digits).
        digit_penalty : P ≤ 0, nats per digit (default −60, decision S06, flag
                        --digit-penalty).
        returns       : Σ_r ngram_score(R_r, table) + P · #digits(text), where R_1 … R_m
                        are the MAXIMAL runs of letters of text (digits separate runs and
                        belong to none) [S XA8 (a), kept in (b)].
    Invariants
        - a text without digits: symbol_score(t) = ngram_score(t) (K08);
        - "AB1CDEF" → ngram_score("CDEF") − 60 (the run "AB" is shorter than 4 and
          contributes 0); "1234" → −240; "" → 0.0;
        - depends only on the NUMBER of digits, not on their values: exchanging two digits
          in the key does not change the score, so the digit values cannot be identified
          (answer QX03, SPEC_ADFGVX §8.1).

    Pseudocode
        total ← 0.0 ;  digits ← 0 ;  run ← empty string
        FOR EACH symbol c OF text DO
            IF c is a digit THEN
                digits ← digits + 1
                total ← total + ngram_score(run, table) ;  run ← empty string
            ELSE
                run ← run followed by c
            END
        END
        total ← total + ngram_score(run, table)
        RETURN total + digit_penalty · digits

    Hints
        - NEVER pass a string with a digit to K08 ngram_score: it computes ord(c) − 65,
          which is negative for a digit and silently reads a wrong table entry
          (SPEC_ADFGVX §6). Split at the digits first.
        - The digit rule [S XA8 (b)], decision S05: K37 never puts a digit on a letter
          digram (K42), so inside one run the number of digit POSITIONS is fixed by the
          text and P · #digits is the same constant for every key: P no longer steers the
          search. It still matters between runs of different candidates (decision S06):
          with P = 0 a wrong order full of digits outscored the right one, hence the
          default −60. The old window ≈ −80 < P < −40 of XA8 (a) no longer applies.
        - Units: natural log, SUM over the whole text (≈ 1 730 4-grams for Opgave 3) —
          unlike the 600-letter sum of Playfair. Do not average here (K40 does).
        - Speed (SPEC_ADFGVX §13.1): K41 calls this ≈ 60 000 times per run; keep the text
          as integer codes and roll the 4-gram index as in K08, resetting at a digit, or
          update the score incrementally (see K41).

    Complexity: O(len(text)).
    References: SPEC_ADFGVX.md §4.6, §6, §8.1, §12.6; ASSUMPTIONS.md XA8 (answer QX03);
    docs/LANGUAGE_DATA.md §1.1; docs/ADFGVX_MODEL.md §8.
    """
    total = 0.0
    digits = 0
    run = ""
    for c in text:
        if c in "0123456789":
            digits += 1
            total = total + ngram_score(run, table)
            run = ""
        else:
            run = run + c
    total = total + ngram_score(run, table)
    return total + digit_penalty * digits



# STUDENT KERNEL
def symbol_average_score(text: str, table: NGramTable, digit_penalty: float) -> float:
    """K40 — phase-2 score per 4-gram POSITION: K39 / (len(text) − 3).

    Contract
        returns symbol_score(text, table, digit_penalty) / (len(text) − 3);
        ValueError if len(text) < 4 (answer QX04).
    Invariants
        - the denominator is the number of 4-gram positions of the WHOLE text, digits
          included, NOT the number of scored letter 4-grams (answer QX04);
        - "AB1CDEF" → (ngram_score("CDEF") − 60) / 4; "1234" → −240.0; "ABCD" →
          ngram_score("ABCD"); "ABC", "12", "" → ValueError;
        - a text without digits: = average_ngram_score (K09);
        - reference values (docs/ADFGVX_MODEL.md §8): right transposition and language
          −9.2 … −9.8; wrong transposition −11.5 … −14.3; wrong language table
          −11.2 … −12.9. "Solved" means ≥ −10.5 (SOLVED_THRESHOLD, [S XB6]).

    Pseudocode
        IF length(text) < 4 THEN FAIL with ValueError
        RETURN symbol_score(text, table, digit_penalty) ÷ (length(text) − 3)

    Hints
        - Use the table's n if you prefer (table.n = 4 here), but the SPEC fixes the
          denominator as len − 3 for the 4-gram tables of phase 2.
        - This measure is used after a run (full text), for "solved", the language order
          (K10) and the reports — not inside the annealing loop (that uses the sum, K39).

    Complexity: as K39.
    References: SPEC_ADFGVX.md §4.6, §8.1, §8.2, §8.6, §12.6 (answer QX04); ASSUMPTIONS.md
    XA8, XB6.
    """
    if len(text) < 4:
        raise ValueError("length(text) < 4 (answer QX04)")

    return symbol_score(text, table, digit_penalty) / (len(text) - 3)


# STUDENT KERNEL
def search_substitution(intermediate: str, table: NGramTable, initial_key: str,
                        rng: random.Random, params: Phase2Params,
                        on_step: Callable[[StepInfo], None] | None = None,
                        ) -> AnnealResult[str]:
    """K41 — one simulated-annealing run for the square, one language; the letter digrams
    keep their letters (decision S05).

    Contract
        intermediate : the candidate's intermediate text (K24 of the ciphertext with the
                       phase-1 order), even length, over LABELS.
        table        : 4-gram NGramTable of the run's language.
        initial_key  : the start key (K38's frequency-rank key, passed in). Precondition:
                       every letter digram of intermediate (K42) holds a letter; K38's key
                       does. Not checked (D37): with another key the rule holds only for the
                       cells K37 moves.
        rng          : explicit random.Random of this run (derived seed, SPEC_ADFGVX §9.2).
        params       : Phase2Params(t0, t_step, iterations_per_step, digit_penalty);
                       defaults 20.0, 0.2, 600, −60.0 (decisions S05, S06).
        on_step      : passed through to anneal (progress with -v).
        returns      : the AnnealResult of K18 anneal run with
                         state    = substitution key (36-symbol string), initial_key;
                         score    = key ↦ symbol_score(polybius_decode(intermediate, key),
                                                       table, params.digit_penalty)  (K39 on K26);
                         mutate   = key, r ↦ mutate_substitution(key, r, letters)    (K37)
                                    with letters = letter_digrams(intermediate)      (K42),
                                    computed ONCE per run;
                         schedule = linear_schedule(t0, t_step, iterations_per_step) (K17).
    Invariants
        - best_score = K39 of the decryption with best_state (the full-text SUM in nats);
        - iterations = 100 × 600 = 60 000 with the defaults; T_0 = 20.0 … T_99 = 0.2;
        - (S05, with the precondition) every letter digram holds a letter in best_state, so
          the decryption contains exactly max(0, n − 26) different digit symbols, n = the
          number of different digrams of intermediate; no digit at all if n ≤ 26;
        - with the right order and language the prototype reached 100 % of the letters in
          11 of 12 runs (docs/ADFGVX_MODEL.md §8); the test asks ≥ 99 % within 3 restarts.

    Pseudocode
        schedule ← linear_schedule(params.t0, params.t_step, params.iterations_per_step)
        letters ← letter_digrams(intermediate)                      ⟵ K42, once per run
        DEFINE score_of(key) AS
            symbol_score( polybius_decode(intermediate, key), table, params.digit_penalty )
        DEFINE mutate(key, r) AS mutate_substitution(key, r, letters)
        RETURN anneal(initial_key, score_of, mutate, schedule, rng, on_step)

    Hints
        - K18 calls mutate(state, rng) with two arguments: bind the letter digrams with a
          closure (as score_of) or functools.partial(mutate_substitution,
          letter_digrams=letters). Do not change K18 (shared with Opgave 2).
        - With S05 the digit term P · #digits of K39 is the same for every key of the run
          (the digit cells are fixed by the text), so P does not steer the search; it only
          shifts the score. Across runs it does not (decision S06): K40 must penalise the
          digits of a wrong candidate, so the default is P = −60.
        - Temperature scale: T is in nats of a ≈ 1 730-term SUM; one swap typically changes
          the sum by tens to hundreds of nats; T = 20 → 0.2 [S XB5]. If you change the log
          base, use the average, or score fewer symbols, t0 and t_step must change too
          (SPEC_ADFGVX §8.5) — this is NOT the Playfair scale (46 → 0.46 on 600 letters).
        - Δ in the acceptance (K16) is the difference of the K39 SUMS.
        - Speed (SPEC_ADFGVX §13.1; ≈ 200 µs per iteration in the prototype, budget
          t_run ≤ 216 s): compute the digram indices of the intermediate text ONCE per run
          (they do not depend on the key) and decode by indexing the key; keep letter codes
          as integers and roll the 4-gram index as in K08. Further: a swap of two key
          positions only changes the plaintext at the occurrences of those two digrams, so
          the score can be updated for the 4-gram windows around those occurrences instead
          of rescoring the whole text (K18 calls score(state) on whole states; a closure
          that remembers the last scored key can still exploit this). Measure first.
        - Use only rng (passed to anneal) for randomness; never random.* globals.
        - The digit values in the result are arbitrary (the score depends only on how many
          digits there are), and the symbols of digrams that never occur are undetermined;
          the infrastructure marks both (answer QX17). Do not try to fix them here. Under
          S05 a true digit can be read as a letter if its digram is among the 26 most
          frequent, and a rare letter as a digit if it is not (S05: the accepted trade-off).

    Complexity: O(I · cost(score)) for I = Σ iterations of the schedule; O(N) per score
    without the incremental update.
    References: SPEC_ADFGVX.md §4.6, §8.1–8.5, §12.6, §13.1 (decision S05); ASSUMPTIONS.md
    XB5, XA8 (b); DECISIONS.md S05, D36, D37; docs/ADFGVX_MODEL.md §8; docs/SPEC.md §7.3–7.4
    (K16–K18).
    """

    # Fast score (AUD3-5, AUD3-16). score_of(key) computes the same value as K39 ∘ K26,
    #     symbol_score(polybius_decode(intermediate, key), table, params.digit_penalty),
    # without building the plaintext string:
    #   1. Digram indices: idx[k] = 6·idx(row label) + idx(column label) of the k-th digram
    #      (pairs at even offsets, row label first). They do not depend on the key, so they
    #      are computed once per run; key[idx[k]] is then the k-th plaintext symbol, exactly
    #      the lookup square[d] of K26.
    #   2. code − 65: c[k] = ASCII code of key[idx[k]] − 65, so A … Z → 0 … 25 (the letter
    #      index of the table) and the digits '0' … '9' (codes 48 … 57) → −17 … −8;
    #      `letter = c >= 0` therefore marks the letter positions.
    #   3. Window mask: ok[k] is true iff the four symbols at k … k+3 are all letters.
    #      These windows are exactly the 4-grams inside the maximal letter runs R_r of
    #      K39: a window that contains a digit belongs to no run, and a run shorter than 4
    #      has no window, so it contributes 0 as in K39.
    #   4. 4-gram index: g = ((c0·26 + c1)·26 + c2)·26 + c3, the position of the 4-gram
    #      in table.logp (first letter most significant, the index K08 rolls). For a
    #      window with a digit g is meaningless (possibly negative), but g[ok] drops it
    #      before logp is indexed. Hence Σ logp[g[ok]] = Σ_r ngram_score(R_r, table).
    #   5. P · #digits: (~letter).sum() counts the digit positions of the plaintext, so
    #      p * (~letter).sum() is the digit term P · #digits(text) of K39.
    # Steps 1–5 give K39 ∘ K26 up to floating-point rounding (numpy adds the terms in
    # another order than the run-by-run sum of K39); test C3 checks this equivalence.
    # Unlike K26, score_of does not check that key is a square: every key of the run is
    # initial_key after K37 swaps, so it stays a permutation of SYMBOLS.
    import numpy as np
    lbl = {c: i for i, c in enumerate(LABELS)}
    idx = np.array([
        6 * lbl[a] + lbl[b]
        for a, b in zip(intermediate[0::2], intermediate[1::2], strict=False)
    ], dtype=np.intp)

    logp = np.asarray(table.logp, dtype=np.float64)
    p = params.digit_penalty

    def score_of(key: str) -> float:
        c = (
            np.frombuffer(key.encode("ascii"), np.uint8)
            .astype(np.intp)[idx] - 65
        )

        letter = c >= 0

        ok = (
            letter[:-3]
            & letter[1:-2]
            & letter[2:-1]
            & letter[3:]
        )

        g = (
            (c[:-3] * 26 + c[1:-2]) * 26
            + c[2:-1]
        ) * 26 + c[3:]

        return float(logp[g[ok]].sum()) + p * int((~letter).sum())

    letters = letter_digrams(intermediate)

    def mutate(key: str, r: random.Random) -> str:
        return mutate_substitution(key, r, letters)

    schedule = linear_schedule(
        params.t0,
        params.t_step,
        params.iterations_per_step
    )

    return anneal(initial_key, score_of, mutate, schedule, rng, on_step)


# STUDENT KERNEL
def letter_digrams(intermediate: str) -> frozenset[int]:
    """K42 — the letter digrams of an intermediate text: the min(n, 26) most frequent
    digrams, which always hold letters in phase 2 (decision S05).

    Contract
        intermediate : the candidate's intermediate text, over LABELS = A D F G V X; odd
                       length or a letter outside ADFGVX → ValueError.
        returns      : the set of digram indices d = 6·row + column (row label first, as
                       the square string) of the min(n, 26) most frequent digrams, where n
                       is the number of DIFFERENT digrams that occur:
                         a_d    = count of digram d in intermediate, d = 0 … 35
                         order  = the d with a_d > 0, sorted by (−a_d, d)  (ties: lower index)
                         result = the first min(n, 26) entries of order, as a frozenset.
    Invariants
        - exactly min(n, 26) elements, each an occurring digram (a_d > 0);
        - every member occurs at least as often as every occurring non-member;
        - n ≤ 26 → all occurring digrams (the plaintext then gets no digit); n > 26 → the
          n − 26 rarest occurring digrams are the only ones that can hold digits;
        - "" → the empty set; all 36 digrams once each → {0, 1, …, 25} (ties by index, D28);
        - the same ranking and tie rule as K38, so K38's key gives every member a letter;
        - depends only on the digram counts: no key, no table, no randomness.

    Pseudocode
        IF length(intermediate) is odd THEN FAIL with ValueError
        counts ← 36 zeros
        FOR EACH pair (r, c) of intermediate at even offsets DO
            IF r or c is not one of A D F G V X THEN FAIL with ValueError
            counts[6 · index(r) + index(c)] ← counts[6 · index(r) + index(c)] + 1
        END
        occurring ← the d in 0 … 35 with counts[d] > 0, sorted by ( −counts[d] , d )
        RETURN the set of the first min(length(occurring), 26) entries of occurring

    Hints
        - Same counting and the same tie rule as K38 (D28); only digrams that occur are
          ranked here, so a text with fewer than 26 different digrams gives a smaller set.
        - Check the odd length explicitly: pairing by index (as K38 does) would raise an
          IndexError, not the ValueError of this contract.
        - Return a frozenset: K41 computes it once per run and K37 tests membership at every
          iteration (O(1)).
        - Why 26 (S05): the plaintext alphabet has 26 letters, and a symbol among the 26 most
          frequent of a real text is a letter. With the old rule XA8 (a) a letter that
          occurs once (fr K, it W) could become a digit, because its four 4-grams scored
          worse than the penalty P = −60.

    Complexity: O(N + 36 log 36), N = length(intermediate).
    References: SPEC_ADFGVX.md §4.6, §8.3, §8.4, §8.5, §12.6 (decision S05); ASSUMPTIONS.md
    XA8 (b); DECISIONS.md S05, D28, D36.
    """
    if len(intermediate) % 2 != 0:
        raise ValueError("intermediate is not a multiple of 2")

    counts = [0] * 36
    for k in range(0, len(intermediate), 2):
        r = intermediate[k]
        c = intermediate[k + 1]
        if r not in LABELS or c not in LABELS:
            raise ValueError()

        d = 6 * LABELS.index(r) + LABELS.index(c)
        counts[d] += 1

    occurring = sorted(
        (d for d in range(36) if counts[d] > 0),
        key=lambda d: (-counts[d], d)
    )

    return frozenset(occurring[:26])

