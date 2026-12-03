"""Constants and defaults of the ADFGVX solver (SPEC_ADFGVX.md §4.1, §9.9)."""

from types import MappingProxyType
from typing import Final

from src.common.alphabet import AZ
from src.common.langdata import LANGUAGES as _LANGUAGES
from src.common.transposition import MAX_KEY_LENGTH as _MAX_KEY_LENGTH

LANGUAGES: Final[tuple[str, ...]] = _LANGUAGES  # assignment/instructions.txt
LABELS: Final[str] = "ADFGVX"  # row/column labels, index 0-5 [M §1]
DIGITS: Final[str] = "0123456789"
SYMBOLS: Final[str] = AZ + DIGITS  # the 36 plaintext symbols [M §1]
MORSE: Final = MappingProxyType({"A": ".-", "D": "-..", "F": "..-.", "G": "--.",
                                 "V": "...-", "X": "-..-"})  # [M §1]

MAX_KEY_LENGTH: Final[int] = _MAX_KEY_LENGTH  # [A]
KEY_LENGTHS: Final[tuple[int, ...]] = tuple(range(1, MAX_KEY_LENGTH + 1))  # [S XB4] (D27)
RESTARTS: Final[int] = 60  # per key length [S XB3] (answer QX08)
PAIR_WEIGHT: Final[float] = 1.0  # λ, overlapping digram pairs [S XB2] (answer QX01)
CANDIDATES: Final[int] = 2  # k; a round = k × 6 = 12 runs [S XB4] (answer QX02)
NGRAM_N: Final[int] = 4  # [S XB5]
T0: Final[float] = 20.0  # [S XB5]: 20 -> 0.2 in 100 steps of 600 iterations
T_STEP: Final[float] = 0.2
ITERATIONS_PER_STEP: Final[int] = 600
DIGIT_PENALTY: Final[float] = -60.0  # P, nats per digit; constant in a run [S XA8 (b)], S05, S06
SOLVED_THRESHOLD: Final[float] = -10.5  # T, nats per 4-gram position (K40) [S XB6] (QX04)
MAX_RUNS: Final[int] = 60  # M, phase-2 runs in total = 5 rounds of 12 [S XB6] (answer QX14)
MIN_SOLVE_LETTERS: Final[int] = 8  # 4 symbols, one 4-gram position (D26)
PREVIEW_SYMBOLS: Final[int] = 60  # screen and key.json
PREVIEW_SYMBOLS_CSV: Final[int] = 40  # runs.csv
