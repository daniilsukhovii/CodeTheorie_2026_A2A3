"""Phase 2: the substitution square per language — student kernels K36-K41.

SPEC_ADFGVX.md §4.6, §8; ASSUMPTIONS.md XA8, XB5, XB6. A **substitution key** is a square
string (36 symbols): the symbol of digram index ``d`` is ``key[d]``, so the key found by
phase 2 *is* the square. The search reuses the shared kernels K08 ``ngram_score`` (inside
K39) and K16-K18 (inside K41).
"""
import random
from collections.abc import Callable
from dataclasses import dataclass

from src.adfgvx.square import polybius_decode
from src.common.alphabet import AZ
from src.common.scoring import ngram_score
from src.adfgvx.config import DIGIT_PENALTY, ITERATIONS_PER_STEP, T0, T_STEP, LABELS
from src.common.annealing import AnnealResult, StepInfo, linear_schedule, anneal
from src.common.langdata import NGramTable

__all__ = ["Phase2Params", "frequency_rank_key", "mutate_substitution", "search_substitution",
           "swap_symbols", "symbol_average_score", "symbol_score"]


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
def mutate_substitution(key: str, rng: random.Random) -> str:
    """K37 — the phase-2 mutation: swap two different positions drawn with rng.

    Contract
        key    : 36-symbol substitution key.
        rng    : the run's random.Random (explicit seed) — never the module-level random.
        returns: swap_symbols(key, i, j) for two different positions i ≠ j drawn with rng
                 (uniform over the 630 unordered pairs matches [S XB5]; how you draw is your
                 choice).
    Invariants
        - always a permutation of key, always ≠ key, exactly two positions differ;
        - the same rng state gives the same result.

    Pseudocode
        i ← uniform integer in 0 … 35 from rng
        j ← uniform integer in 0 … 34 from rng
        IF j ≥ i THEN j ← j + 1 END                ⟵ j ≠ i without a retry loop
        RETURN swap_symbols(key, i, j)

    Hints
        - Drawing i and j independently from 0 … 35 can give i = j, which K36 rejects;
          either redraw or use the shift trick of the pseudocode (rng.sample of two
          positions also works).
        - Only swaps are used [S XB5]: unlike Playfair there are no row/column moves,
          because rows and columns of the ADFGVX square have no meaning for the cipher.
        - Every call consumes random numbers from rng; this makes a seed reproduce a run
          exactly (SPEC_ADFGVX §9.2).

    Complexity: O(36).
    References: SPEC_ADFGVX.md §4.6, §8.4, §12.6; ASSUMPTIONS.md XB5.
    """
    i = rng.randint(0, 35)
    j = rng.randint(0, 34)
    if j >= i:
        j = j + 1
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
          (all other digrams have count 0, so they follow in index order 0, 2, 3, …).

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
        - Digits go after the letters (answer QX13): the tables give them no frequency and
          the digit penalty P (K39) punishes them, so the search should start with letters
          everywhere a frequent digram is.
        - Ties as D28: equal counts → lower digram index first; equal probabilities →
          alphabetical. Sorting with a tuple key handles both.
        - This is a starting point only; phase 2 (K41) does the real work. With 1 733
          symbols the frequency ranks of E, T, A, … are only roughly right.

    Complexity: O(N + 36 log 36).
    References: SPEC_ADFGVX.md §4.6, §8.3, §12.6; ASSUMPTIONS.md XB5 (answer QX13);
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
        digit_penalty : P ≤ 0, nats per digit (default −60, flag --digit-penalty).
        returns       : Σ_r ngram_score(R_r, table) + P · #digits(text), where R_1 … R_m
                        are the MAXIMAL runs of letters of text (digits separate runs and
                        belong to none) [S XA8 (a)].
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
        - The digit rule [S XA8]: one isolated digit removes at most four 4-grams from the
          sum, so P must lie between 4 × the table floor and 4 × a typical 4-gram,
          ≈ −80 < P < −40; with a weaker penalty (−12 in the prototype) the search hides
          letters in digits (docs/ADFGVX_MODEL.md §8).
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
    """K41 — one simulated-annealing run for the square, one language.

    Contract
        intermediate : the candidate's intermediate text (K24 of the ciphertext with the
                       phase-1 order), even length, over LABELS.
        table        : 4-gram NGramTable of the run's language.
        initial_key  : the start key (K38's frequency-rank key, passed in).
        rng          : explicit random.Random of this run (derived seed, SPEC_ADFGVX §9.2).
        params       : Phase2Params(t0, t_step, iterations_per_step, digit_penalty);
                       defaults 20.0, 0.2, 600, −60.0.
        on_step      : passed through to anneal (progress with -v).
        returns      : the AnnealResult of K18 anneal run with
                         state    = substitution key (36-symbol string), initial_key;
                         score    = key ↦ symbol_score(polybius_decode(intermediate, key),
                                                       table, params.digit_penalty)  (K39 on K26);
                         mutate   = mutate_substitution (K37);
                         schedule = linear_schedule(t0, t_step, iterations_per_step) (K17).
    Invariants
        - best_score = K39 of the decryption with best_state (the full-text SUM in nats);
        - iterations = 100 × 600 = 60 000 with the defaults; T_0 = 20.0 … T_99 = 0.2;
        - with the right order and language the prototype reached 100 % of the letters in
          11 of 12 runs (docs/ADFGVX_MODEL.md §8); the test asks ≥ 99 % within 3 restarts.

    Pseudocode
        schedule ← linear_schedule(params.t0, params.t_step, params.iterations_per_step)
        DEFINE score_of(key) AS
            symbol_score( polybius_decode(intermediate, key), table, params.digit_penalty )
        RETURN anneal(initial_key, score_of, mutate_substitution, schedule, rng, on_step)

    Hints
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
          the infrastructure marks both (answer QX17). Do not try to fix them here.

    Complexity: O(I · cost(score)) for I = Σ iterations of the schedule; O(N) per score
    without the incremental update.
    References: SPEC_ADFGVX.md §4.6, §8.1–8.5, §12.6, §13.1; ASSUMPTIONS.md XB5, XA8;
    docs/ADFGVX_MODEL.md §8; docs/SPEC.md §7.3–7.4 (K16–K18).
    """

    import numpy as np
    lbl = {c: i for i, c in enumerate(LABELS)}
    idx = np.array([6 * lbl[a] + lbl[b]
                    for a, b in zip(intermediate[0::2], intermediate[1::2])], dtype=np.intp)
    logp = np.frombuffer(table.logp, dtype=np.float64)
    p = params.digit_penalty

    def score_of(key: str) -> float:
        c = np.frombuffer(key.encode("ascii"), np.uint8).astype(np.intp)[idx] - 65
        letter = c >= 0                                   # цифри дають від'ємні коди
        ok = letter[:-3] & letter[1:-2] & letter[2:-1] & letter[3:]
        g = ((c[:-3] * 26 + c[1:-2]) * 26 + c[2:-1]) * 26 + c[3:]
        return float(logp[g[ok]].sum()) + p * int((~letter).sum())

    schedule = linear_schedule(params.t0, params.t_step, params.iterations_per_step)
    return anneal(initial_key, score_of, mutate_substitution, schedule, rng, on_step)

