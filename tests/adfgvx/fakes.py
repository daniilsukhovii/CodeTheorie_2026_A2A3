"""Fake kernels for ADFGVX infrastructure tests (SPEC_ADFGVX.md §4.7, D31).

Module-level and picklable. They do NOT implement any student kernel (CLAUDE.md): no
substitution, no transposition, no statistic, no search. Each fake is an identity, returns
a constant, echoes its input, looks a value up in a fixed table of this module (pre-recorded
answers), draws a number from the rng it is given, or raises a fixed exception.
"""

import functools
import random
import time
from collections.abc import Callable, Mapping, Sequence

from src.adfgvx.kernels import AdfgvxKernels
from src.common.annealing import AnnealResult, StepInfo
from src.common.langdata import NGramTable
from src.common.order_search import ClimbResult
from src.common.transposition import Positions
from tests.fakes import FAKE_LANGUAGE_ORDER, fake_choose_language

SQ = "KZWR1F9B6CL5Q7JPGXEVY3AN8ODH02U4ISTM"
FAKE_CIPHERTEXT = "ADFGVXDDFFGGVVXXAADF" * 2
"""40 letters, 20 symbols; not an ADFGVX ciphertext of anything."""
FAKE_SYMBOLS = len(FAKE_CIPHERTEXT) // 2

RECORDED_POSITIONS: dict[str, Positions] = {  # docs/ADFGVX_MODEL.md §3 (pre-recorded)
    "DEUTSCH": (2, 3, 7, 6, 5, 1, 4),
    "OSYMANDIAS": (7, 8, 10, 5, 1, 6, 3, 4, 2, 9),
}
FAKE_L_SCORES: dict[int, float] = {1: 0.030, 2: 0.031, 3: 0.032, 4: 0.071, 5: 0.033,
                                   6: 0.050, 7: 0.091, 8: 0.040, 9: 0.034, 10: 0.035}
"""Fake phase-1 score per key length: L = 7 first, then L = 4, then L = 6."""

FAKE_KEYS = (  # returned by fake_search_substitution, chosen with the run's rng
    "ZYXWVUTSRQPONMLKJIHGFEDCBA9876543210",
    "BACDEFGHIJKLMNOPQRSTUVWXYZ0123456789",
    "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789",
)
FAKE_SCORES = {FAKE_KEYS[0][:FAKE_SYMBOLS]: -9.30, FAKE_KEYS[1][:FAKE_SYMBOLS]: -9.32,
               FAKE_KEYS[2][:FAKE_SYMBOLS]: -9.34}
LANGUAGE_OFFSET = {"en": 0.0, "de": -0.5, "nl": -3.0, "fr": -3.0, "es": -3.0, "it": -3.0}

TRUE_PLAINTEXT = "THEQUICKBROWNFOXJUMP"  # 20 symbols
ROTATED_PLAINTEXT = TRUE_PLAINTEXT[1:] + TRUE_PLAINTEXT[0]  # [S XD15]: rotated by one


def fake_keyword_positions(keyword: str) -> Positions:
    """Pre-recorded answers; any other keyword gives the identity order."""
    return RECORDED_POSITIONS.get(keyword, tuple(range(1, len(keyword) + 1)))


def identity_transpose(text: str, positions: Sequence[int]) -> str:
    return text


def constant_encode(plaintext: str, square: str) -> str:
    """FAKE_CIPHERTEXT for a plaintext of its symbol count, else a constant string."""
    if 2 * len(plaintext) == len(FAKE_CIPHERTEXT):
        return FAKE_CIPHERTEXT
    return "A" * (2 * len(plaintext))


def mismatch_encode(plaintext: str, square: str) -> str:
    """Always a wrong ciphertext (re-encryption mismatch at letter 1)."""
    return "X" * (2 * len(plaintext))


def echo_key_decode(intermediate: str, key: str) -> str:
    """Echo the key (repeated) as the 'plaintext', so that the fake score can see it."""
    n = len(intermediate) // 2
    return (key * (n // max(1, len(key)) + 1))[:n] if key else "A" * n


def rotated_decode(intermediate: str, key: str) -> str:
    """The pre-recorded rotated plaintext of [S XD15]."""
    return ROTATED_PLAINTEXT


def table_order_score(ciphertext: str, positions: Positions, pair_weight: float) -> float:
    return FAKE_L_SCORES.get(len(positions), 0.0)


def fake_climb_order(initial: Positions, score: Callable[[Positions], float],
                     rng: random.Random) -> ClimbResult:
    """Returns the initial order; its score is the table value plus a tiny number drawn
    from rng (so that restarts differ deterministically by seed)."""
    return ClimbResult(tuple(initial), score(initial) + rng.random() * 1e-6, 1, 0)


def tied_climb_order(initial: Positions, score: Callable[[Positions], float],
                     rng: random.Random) -> ClimbResult:
    """Every restart of a key length gets the same score (tie -> lower restart)."""
    return ClimbResult(tuple(initial), score(initial), 1, 0)


def failing_climb_order(initial: Positions, score: Callable[[Positions], float],
                        rng: random.Random) -> ClimbResult:
    """Every climb with L = 7 fails."""
    if len(initial) == 7:
        raise RuntimeError("fake failure")
    return fake_climb_order(initial, score, rng)


def constant_rank_key(intermediate: str, unigram: NGramTable) -> str:
    return SQ


def fake_search_substitution(intermediate: str, table: NGramTable, initial_key: str,
                             rng: random.Random, params: object,
                             on_step: object = None) -> AnnealResult[str]:
    key = FAKE_KEYS[rng.randrange(len(FAKE_KEYS))]
    if callable(on_step):
        on_step(StepInfo(0, float(getattr(params, "t0", 0.0)), -1.0, -1.0, 3, 1))
    return AnnealResult(key, -1.0, key, -1.0, 3, 1, 1)


def failing_search_substitution(intermediate: str, table: NGramTable, initial_key: str,
                                rng: random.Random, params: object,
                                on_step: object = None) -> AnnealResult[str]:
    """Every run in language ``de`` fails."""
    if table.language == "de":
        raise RuntimeError("fake failure")
    return fake_search_substitution(intermediate, table, initial_key, rng, params, on_step)


def table_average_score(text: str, table: NGramTable, digit_penalty: float) -> float:
    return (FAKE_SCORES.get(text, FAKE_SCORES.get(text[:FAKE_SYMBOLS], -15.0))
            + LANGUAGE_OFFSET.get(table.language, -3.0))


def table_sum_score(text: str, table: NGramTable, digit_penalty: float) -> float:
    return table_average_score(text, table, digit_penalty) * max(1, len(text) - 3)


def raising_average_score(text: str, table: NGramTable, digit_penalty: float) -> float:
    raise ValueError("fake: text too short")


def fake_kernels(language_order: Sequence[str] = FAKE_LANGUAGE_ORDER,
                 **overrides: Callable[..., object]) -> AdfgvxKernels:
    """The bundle of fakes; ``overrides`` replace single fields."""
    choose: Callable[[Mapping[str, float]], list[str]] = functools.partial(
        fake_choose_language, order=tuple(language_order))
    fields: dict[str, Callable[..., object]] = dict(
        keyword_positions=fake_keyword_positions, transpose=identity_transpose,
        untranspose=identity_transpose, polybius_encode=constant_encode,
        polybius_decode=echo_key_decode, transposition_score=table_order_score,
        climb_order=fake_climb_order, frequency_rank_key=constant_rank_key,
        symbol_score=table_sum_score, symbol_average_score=table_average_score,
        search_substitution=fake_search_substitution, choose_language=choose)
    fields.update(overrides)
    return AdfgvxKernels(**fields)  # type: ignore[arg-type]


def default_fake_kernels() -> AdfgvxKernels:
    """Zero-argument factory for ``cli.KERNEL_FACTORY``."""
    return fake_kernels()


def mismatch_fake_kernels() -> AdfgvxKernels:
    return fake_kernels(polybius_encode=mismatch_encode)


def interrupting_climb_order(initial: Positions, score: Callable[[Positions], float],
                             rng: random.Random) -> ClimbResult:
    """Every climb raises KeyboardInterrupt (a Ctrl-C in phase 1; workers = 1)."""
    raise KeyboardInterrupt


def interrupting_search_substitution(intermediate: str, table: NGramTable, initial_key: str,
                                     rng: random.Random, params: object,
                                     on_step: object = None) -> AnnealResult[str]:
    """Like fake_search_substitution, but a run in language ``de`` raises KeyboardInterrupt
    (a Ctrl-C during that run; workers = 1)."""
    if table.language == "de":
        raise KeyboardInterrupt
    return fake_search_substitution(intermediate, table, initial_key, rng, params, on_step)


def sleeping_climb_order(initial: Positions, score: Callable[[Positions], float],
                         rng: random.Random) -> ClimbResult:
    """fake_climb_order after a sleep of 0.2 s: wall time without CPU time."""
    time.sleep(0.2)
    return fake_climb_order(initial, score, rng)
