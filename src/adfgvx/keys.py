"""Transposition-key input and the equivalent key (SPEC_ADFGVX.md §4.3, §5.8, §10.3).

Infrastructure (D20, D23): validation of ``--keyword`` and ``--order``; the positions of a
keyword are computed by the student kernel K21 through the kernel bundle.
"""

import re
from dataclasses import dataclass
from typing import Final

from src.adfgvx.kernels import AdfgvxKernels
from src.common.alphabet import AZ
from src.common.errors import InputError
from src.common.transposition import MAX_KEY_LENGTH, Positions, is_positions

_ASCII_LETTERS: Final[frozenset[str]] = frozenset(AZ + AZ.lower())
_ORDER_SEPARATORS: Final = re.compile(r"[,\s]+")


@dataclass(frozen=True, slots=True)
class TranspositionKey:
    positions: Positions
    keyword: str | None  # the normalised keyword if one was given, else None
    warnings: tuple[str, ...]


def normalise_keyword(raw: str) -> tuple[str, tuple[str, ...]]:
    """§10.3 steps 1-6: (upper-case keyword, warnings). InputError (exit 3) for steps 3-5;
    every error is detected before a warning is returned (D21)."""
    stripped = raw.strip()  # step 1: silent
    inner = sum(1 for c in stripped if c.isspace())
    word = "".join(c for c in stripped if not c.isspace())  # step 2
    if not word:
        raise InputError(f"the keyword must have 1 to {MAX_KEY_LENGTH} letters")
    for c in word:
        if c not in _ASCII_LETTERS:
            raise InputError(f"a keyword may contain only the letters A-Z; found '{c}'")
    if len(word) > MAX_KEY_LENGTH:
        raise InputError(f"the keyword is longer than {MAX_KEY_LENGTH} letters ({len(word)})")
    upper = word.upper()
    warnings: list[str] = []
    if inner:
        warnings.append(f"removed {inner} whitespace characters from the keyword: {upper}")
    if upper != word:
        warnings.append(f"keyword converted to upper case: {upper}")
    return upper, tuple(warnings)


def parse_keyword(raw: str, kernels: AdfgvxKernels) -> TranspositionKey:
    """``--keyword``: normalise (§10.3), then positions = K21."""
    word, warnings = normalise_keyword(raw)
    return TranspositionKey(tuple(kernels.keyword_positions(word)), word, warnings)


def parse_order(raw: str) -> TranspositionKey:
    """``--order``: integers separated by commas and/or whitespace, a permutation of 1..L,
    1 <= L <= 10 (D23); else InputError (exit 3)."""
    error = InputError(f"--order must be a permutation of 1..L with 1 <= L <= "
                       f"{MAX_KEY_LENGTH}; got '{raw}'")
    pieces = [x for x in _ORDER_SEPARATORS.split(raw.strip()) if x]
    if not pieces or not all(x.isascii() and x.isdigit() for x in pieces):
        raise error
    positions = tuple(int(x) for x in pieces)
    if not is_positions(positions):
        raise error
    return TranspositionKey(positions, None, ())


def equivalent_positions(p: Positions) -> Positions:
    """Even L only: swap ``p_{2i}`` and ``p_{2i+1}`` (grid columns 2i <-> 2i+1, §5.8)."""
    if len(p) % 2:
        raise ValueError(f"the equivalent key exists only for even L; got L = {len(p)}")
    out = list(p)
    out[0::2], out[1::2] = p[1::2], p[0::2]
    return tuple(out)
