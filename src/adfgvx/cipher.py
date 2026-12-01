"""Plaintext normalisation and the encrypt/decrypt pipelines (SPEC_ADFGVX.md §4.4, §5.7, §10.1).

Infrastructure (D20): the pipelines only compose the student kernels K23-K26 through the
kernel bundle; they contain no cipher logic of their own.
"""

import unicodedata
from collections.abc import Sequence
from dataclasses import dataclass

from src.adfgvx.config import SYMBOLS
from src.adfgvx.kernels import AdfgvxKernels
from src.common.errors import InputError


@dataclass(frozen=True, slots=True)
class NormalisedPlaintext:
    text: str
    removed_whitespace: int
    removed_punctuation: int
    lowercased: int


def normalise_plaintext(raw: str) -> NormalisedPlaintext:
    """§10.1 [S XA2 (b)] (answer QX09): whitespace and punctuation (Unicode P*) removed
    silently, ASCII a-z upper-cased silently; any other character outside A-Z 0-9 is an
    error (exit 3) with its 1-based position in ``raw``."""
    allowed = set(SYMBOLS)
    out: list[str] = []
    spaces = punctuation = lowered = 0
    for position, c in enumerate(raw, start=1):
        if c.isspace():
            spaces += 1
            continue
        if unicodedata.category(c).startswith("P"):
            punctuation += 1
            continue
        u = c.upper() if "a" <= c <= "z" else c
        if u not in allowed:
            raise InputError("plaintext may contain only letters A-Z, digits 0-9, whitespace "
                             f"and punctuation; found '{c}' at position {position}")
        lowered += u != c
        out.append(u)
    return NormalisedPlaintext("".join(out), spaces, punctuation, lowered)


def encrypt_parts(plaintext: str, square: str, positions: Sequence[int],
                  kernels: AdfgvxKernels) -> tuple[str, str]:
    """(intermediate, ciphertext) of a normalised plaintext: K25, then K23."""
    intermediate = kernels.polybius_encode(plaintext, square)
    return intermediate, kernels.transpose(intermediate, positions)


def encrypt_text(raw_plaintext: str, square: str, positions: Sequence[int],
                 kernels: AdfgvxKernels) -> str:
    """Infra pipeline: normalise_plaintext -> K25 -> K23."""
    plaintext = normalise_plaintext(raw_plaintext).text
    return encrypt_parts(plaintext, square, positions, kernels)[1]


def decrypt_parts(ciphertext: str, square: str, positions: Sequence[int],
                  kernels: AdfgvxKernels) -> tuple[str, str]:
    """(intermediate, plaintext) of a validated ciphertext: K24, then K26."""
    intermediate = kernels.untranspose(ciphertext, positions)
    return intermediate, kernels.polybius_decode(intermediate, square)


def decrypt_text(ciphertext: str, square: str, positions: Sequence[int],
                 kernels: AdfgvxKernels) -> str:
    """Infra pipeline: K24 -> K26 (ciphertext already validated, §10.2)."""
    return decrypt_parts(ciphertext, square, positions, kernels)[1]
