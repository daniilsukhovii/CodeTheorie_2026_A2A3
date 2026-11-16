"""Language scoring and language choice — student kernels K08-K11 (SPEC.md §3.7, §7.1-7.2).

Shared by all Opgaven. The tables come from :mod:`codetheorie.common.langdata`: an
:class:`NGramTable` holds ``logp``, an ``array('d')`` of length ``26 ** n`` with the
natural-log probability of every A-Z n-gram (projected and renormalised, SPEC §6.3).
"""

from collections.abc import Mapping

from codetheorie.common.alphabet import AZ
from codetheorie.common.langdata import NGramTable, ngram_index

__all__ = ["average_ngram_score", "choose_language", "ngram_index", "ngram_score",
           "rank_languages"]


# STUDENT KERNEL
def ngram_score(text: str, table: NGramTable) -> float:
    """K08 — sum of the log-probabilities of all overlapping n-grams of ``text``.

    Contract
        text   : string over A-Z (upper case; for Playfair the prepared decryption, so it
                 contains fillers X/Q and I for J — score it as it is, SPEC §7.1).
        table  : NGramTable with n = table.n (4 for Playfair) and table.logp of length 26^n.
        returns: Σ_{i = 0}^{len(text) − n} table.logp[index(text[i .. i + n − 1])]  (nats).
                 0.0 when len(text) < n (empty sum).
    Invariants
        - always ≤ 0 (every term is a log-probability ≤ 0); more negative = less like text;
        - the n-grams OVERLAP and cross digraph boundaries: "ABCDE" has the two 4-grams
          ABCD and BCDE, not one; a text of ℓ letters has ℓ − n + 1 terms;
        - index(g) = ((a1·26 + a2)·26 + …)·26 + an with A = 0 … Z = 25 (the same as
          ngram_index(g), imported here; you may use it or compute it yourself).

    Pseudocode (language-agnostic)
        n ← table.n
        IF length(text) < n THEN RETURN 0.0
        codes ← [ position of c in "A…Z" FOR EACH letter c OF text ]
        total ← 0.0
        FOR i FROM 0 TO length(text) − n (inclusive) DO
            idx ← 0
            FOR k FROM 0 TO n − 1 DO idx ← idx · 26 + codes[i + k] END
            total ← total + table.logp[idx]
        END
        RETURN total
    """

    n = table.n
    if len(text) < n:
        return 0.0
    code = [AZ.index(c) for c in text]
    total = 0

    for i in range(len(text) - n + 1):
        idx = 0
        for k in range(n):
            idx = idx * 26 + code[i + k]
        total+=table.logp[idx]

    return total
    """

    Hints
        - Speed matters: inside the Playfair search this runs ≈ 300 000 times on 600
          letters (SPEC §12.2, ≈ 380 µs per iteration budget in total). Integer index
          rolling: the next n-gram index can be obtained from the previous one by dropping
          its most significant base-26 digit and appending the new letter, so each step
          costs a constant amount of work instead of n multiply-adds.
        - Converting letters to numbers once (e.g. ord(c) − 65, or
          codetheorie.common.alphabet.to_indices) is faster than a dict lookup per letter.
        - Look up the values in table.logp (local variable!) — do not take log() here;
          the table already holds natural logs.
        - Do NOT divide by the number of n-grams here: the annealing temperature
          T0 = 46 is calibrated for this SUM over 597 4-grams (SPEC §7.4, [M §8]).

    Complexity: O(len(text)) time with the rolling index (O(n·len) without), O(len) or
    O(1) extra memory.
    References: SPEC.md §3.7, §7.1, §12.2; docs/LANGUAGE_DATA.md §1.1-1.3;
    docs/PLAYFAIR_MODEL.md §8 (score = sum of natural-log 4-gram probabilities).
    """
    raise NotImplementedError("student kernel: ngram_score")


# STUDENT KERNEL
def average_ngram_score(text: str, table: NGramTable) -> float:
    """K09 — average log-probability per n-gram (nats per 4-gram for Playfair).

    Contract
        returns ngram_score(text, table) / (len(text) − n + 1), n = table.n.
        raises ValueError when len(text) < n (no n-gram: the average is undefined).
    Invariants
        - ≤ 0; independent of the text length for "the same kind" of text, so values of
          texts of different lengths and of different languages are comparable
          (thanks to the renormalisation of SPEC §6.3).
        - Typical values (200 letters, [D §1.3]): real text −8.7 … −10.5; uniformly random
          letters −17.5 … −19.3. "Solved" means ≥ SOLVED_THRESHOLD = −11.5 (SPEC §7.6).

    Pseudocode
        n ← table.n
        IF length(text) < n THEN FAIL with ValueError
        RETURN ngram_score(text, table) ÷ (length(text) − n + 1)

    """

    n = table.n
    if len(text) < n:
        raise ValueError

    return ngram_score(text, table) / (len(text) - n + 1)

    """

    Hints
        - Use real (floating-point) division.
        - The denominator is the number of n-grams (ℓ − n + 1), not the number of letters
          and not the number of digraphs: 3 404 letters → 3 401 4-grams.
        - This measure is used after a run (full text), for the language choice and for
          "solved" — not inside the annealing loop (that uses the sum, K08).

    Complexity: as K08.
    References: SPEC.md §3.7, §7.1, §7.6; docs/LANGUAGE_DATA.md §1.3.
    """
    raise NotImplementedError("student kernel: average_ngram_score")


# STUDENT KERNEL
def choose_language(scores: Mapping[str, float]) -> list[str]:
    """K10 — order the candidate languages, best first.

    Contract
        scores : {language code: average score per n-gram of that language's best run}
                 (higher = more like real text). Example: {"en": -9.3, "nl": -12.0}.
        returns: a list containing every key of ``scores`` exactly once (a permutation of
                 scores.keys()), ordered by score DESCENDING; equal scores are ordered by
                 language code alphabetically ("de" before "en").
    Invariants
        - choose_language({"en": -9.3, "de": -9.3, "nl": -12.0}) == ["de", "en", "nl"];
        - an empty mapping gives an empty list; the input is not modified.

    Pseudocode
        pairs ← list of (language, score) FOR EACH entry of scores
        sort pairs by key ( − score , language )      ⟵ first by score high→low, then code a→z
        RETURN [ language FOR EACH (language, score) IN pairs ]

    """
    pairs = [(language, score) for language, score in scores.items()]
    sorted_pairs = sorted(pairs, key=lambda pair: (-pair[1], pair[0]))
    return [language for language, score in sorted_pairs]
    """
    Hints
        - Sorting by a tuple key handles both criteria at once; negate the score (or sort
          descending carefully — a plain "reverse" would also reverse the tie-break order).
        - Exact equality of floats is fine here: ties only matter for equal values.
        - The program only DISPLAYS this order and marks the first as "best"; the user makes
          the final judgement [S A5].

    Complexity: O(L log L) for L languages.
    References: SPEC.md §3.7, §7.2, §11.8; ASSUMPTIONS.md A5.
    """
    raise NotImplementedError("student kernel: choose_language")


# STUDENT KERNEL
def rank_languages(text: str, tables: Mapping[str, NGramTable]) -> list[tuple[str, float]]:
    """K11 — language identification of one text: score it with every table and rank.

    Contract
        text   : A-Z string with at least n letters.
        tables : {language code: NGramTable} (all with the same n).
        returns: [(language, average_ngram_score(text, tables[language]))], one entry per
                 table, in the order choose_language gives for these scores (best first).
    Invariants
        - the languages returned are exactly tables.keys();
        - for a few hundred letters of real text the first entry is the text's language in
          ≥ 95 % of the cases (SPEC §11.8; [D §1.3] measured 99.7 % at 200 letters).

    Pseudocode
        scores ← empty map
        FOR EACH (language, table) IN tables DO
            scores[language] ← average_ngram_score(text, table)
        END
        order ← choose_language(scores)
        RETURN [ (language, scores[language]) FOR EACH language IN order ]
    """

    score = {}
    for language, table in tables.items():
        score[language] = average_ngram_score(text, table)

    order = choose_language(score)
    return [(language, score[language]) for language in order]

    """
    Hints
        - Reuse K09 and K10; no new scoring logic is needed.
        - Use the average, not the sum, so that the result does not depend on the length.

    Complexity: O(L · len(text)) for L tables.
    References: SPEC.md §3.7, §7.2, §11.8; docs/LANGUAGE_DATA.md §1.3.
    """
    raise NotImplementedError("student kernel: rank_languages")
