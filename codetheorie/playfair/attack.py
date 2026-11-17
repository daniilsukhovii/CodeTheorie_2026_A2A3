"""One Playfair annealing run — student kernel K19 and its parameters (SPEC.md §4.5)."""

import random
from collections.abc import Callable
from dataclasses import dataclass

from codetheorie.common.annealing import AnnealResult, StepInfo, anneal, linear_schedule
from codetheorie.common.langdata import NGramTable
from codetheorie.common.scoring import ngram_score
from codetheorie.playfair.cipher import Variant, decrypt_text
from codetheorie.playfair.config import ITERATIONS_PER_STEP, SCORE_LETTERS, T0, T_STEP
from codetheorie.playfair.mutations import mutate_key
from codetheorie.playfair.square import Square, make_square

__all__ = ["AnnealResult", "SearchParams", "Square", "StepInfo", "anneal", "decrypt_text",
           "linear_schedule", "make_square", "mutate_key", "ngram_score", "search_one"]


@dataclass(frozen=True, slots=True)
class SearchParams:
    t0: float = T0  # [S B3, M §8]
    t_step: float = T_STEP
    iterations_per_step: int = ITERATIONS_PER_STEP
    score_letters: int = SCORE_LETTERS  # [S B3]; must be even (validated by the CLI)
    variant: Variant = Variant.COURSE


# STUDENT KERNEL
def search_one(
    ciphertext: str,
    table: NGramTable,
    initial_key: str,
    rng: random.Random,
    params: SearchParams,
    on_step: Callable[[StepInfo], None] | None = None,
) -> AnnealResult[str]:
    """K19 — one simulated-annealing search for the key square, for ONE language.

    Contract
        ciphertext  : validated ciphertext (SPEC §9.2), at least params.score_letters
                      letters (the orchestration guarantees this).
        table       : the 4-gram NGramTable of the language tried in this run.
        initial_key : start square (random_key(rng), drawn by the orchestration, §8.2).
        rng         : the run's random.Random — the only source of randomness.
        params      : SearchParams(t0 = 46.0, t_step = 0.46, iterations_per_step = 3000,
                      score_letters = 600, variant = course) by default.
        on_step     : progress callback, pass it through to anneal (K18).
        returns     : anneal's AnnealResult over keys (25-letter strings); best_score is
                      the 600-letter SEARCH score (sum, nats). The full-text average is
                      computed afterwards by the orchestration (§8.5) — not here.
    What to combine (SPEC §4.5)
        state    = 25-letter key string
        score    = ngram_score( decrypt_text( make_square(key),
                                          ciphertext[: score_letters] ), table )
        mutate   = mutate_key (K15)
        schedule = linear_schedule(t0, t_step, iterations_per_step) (K17)
        loop     = anneal (K18)
    Invariants
        - result.iterations = 300 000 with the defaults (100 steps × 3 000);
        - same arguments and same rng seed → identical result (no hidden randomness);
        - preflight (SPEC §8.7) calls it with iterations_per_step = 1: must still work.

    Pseudocode
        prefix ← first params.score_letters letters of ciphertext      ⟵ even, so whole digraphs
        DEFINE score_of(key) AS
            ngram_score( decrypt_text( square built from key, prefix ), table )
        schedule ← linear_schedule(params.t0, params.t_step, params.iterations_per_step)
        RETURN anneal(initial_key, score_of, mutate_key, schedule, rng, on_step)

    Hints
        - Score units and temperature scale: T0 = 46 is calibrated for the SUM of natural-log
          4-gram probabilities over 600 letters (597 terms). Using the average (K09) here
          would make every Δ ≈ 600× smaller and the search would behave like a random walk
          until the very end; using log10 would shrink Δ by ln 10 ≈ 2.3 [M §8].
        - Slice the ciphertext ONCE, outside the score function.
        - Speed (SPEC §12.2, ≈ 380 µs per iteration budget): building a Square via
          make_square + a dict per candidate is the obvious cost. Options: a private,
          faster decryption for the inner loop (precomputed ciphertext letter indices,
          per-key position arrays or a 25 × 25 digraph table, list-join instead of string
          concatenation) fused with the rolling 4-gram index of K08 — as long as the score
          values equal the contract above (a test compares them).
        - The orchestration, not this function, draws the initial key and evaluates the
          full text; keep this function free of I/O and printing (use on_step).

    Complexity: O(I · score_letters) for I = total iterations (≈ 300 000 × 600).
    References: SPEC.md §4.5, §7.1, §7.3-7.4, §8.5, §12.1-12.2; ASSUMPTIONS.md B1-B3;
    docs/PLAYFAIR_MODEL.md §8.
    """
    prefix = ciphertext[:params.score_letters]
    def score_of(key: str) ->  float | int:
        return ngram_score(decrypt_text( make_square(key),prefix ), table)

    schedule = linear_schedule(params.t0, params.t_step, params.iterations_per_step)
    return anneal(initial_key, score_of, mutate_key, schedule, rng, on_step)



