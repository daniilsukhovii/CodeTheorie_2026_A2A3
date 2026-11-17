"""Constants and defaults of the Playfair solver (SPEC.md §7.5)."""

from typing import Final

from codetheorie.common.langdata import LANGUAGES as _LANGUAGES

LANGUAGES: Final[tuple[str, ...]] = _LANGUAGES  # assignment/instructions.txt
NGRAM_N: Final[int] = 4  # [S B3, M §8]

T0: Final[float] = 46.0  # [S B3, M §8]
T_STEP: Final[float] = 0.46
ITERATIONS_PER_STEP: Final[int] = 3000
SCORE_LETTERS: Final[int] = 600  # [S B3]: the search scores only the first 600 letters

MAX_RUNS: Final[int] = 60  # total over all languages (answer Q02)
SOLVED_THRESHOLD: Final[float] = -11.5  # nats per 4-gram, full decryption (answer Q01)
TIE_MARGIN: Final[float] = 0.05  # nats per 4-gram, alternatives (answer Q04)
EXHAUSTIVE: Final[bool] = False  # default stopping mode (answer Q03)
FILLER: Final[str] = "X"
"""Default filler letter of K03/K20: course model [M §3, S A2]; `--filler` (SPEC §7.5,
change 02b; DECISIONS S03). Opgave 2 uses Q (DECISIONS S02)."""
FILLER_ERROR: Final[str] = "--filler must be one letter A-Z except J"  # SPEC §10.1 (02b)

MUTATION_PROBABILITIES: Final[tuple[float, float, float]] = (0.90, 0.05, 0.05)
"""(letter swap, row swap, column swap), used by mutate_key (answer Q07, [M §8])."""

KEYWORD_MIN_TAIL: Final[int] = 8  # tail >= 8: keyword recognised (answer Q05)
KEYWORD_POSSIBLE_TAIL: Final[int] = 6  # tail 6-7: possible keyword (answer Q05)
