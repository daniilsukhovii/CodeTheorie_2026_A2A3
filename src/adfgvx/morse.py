"""Morse code <-> ADFGVX letters and format detection (SPEC_ADFGVX.md §5.2, §10.2).

Infrastructure (D20): converting Morse to the six letters is input handling, not part of the
cipher (docs/ADFGVX_MODEL.md §1). Two Morse modes (answer QX10, QX16; clarification C2;
decision E2):

- slash mode (the input contains a ``/``): only ``/`` separates codes; leading and trailing
  whitespace is ignored silently, inner whitespace is removed with a warning; a final ``/``
  is a silent terminator; every other empty token is removed with a warning;
- space mode (no ``/`` at all): every run of whitespace separates codes; no warning.
"""

from dataclasses import dataclass
from enum import StrEnum
from types import MappingProxyType
from typing import Final

from src.adfgvx.config import LABELS, MORSE
from src.common.errors import InputError

MORSE_CHARS: Final[frozenset[str]] = frozenset(".-/")
LETTER_OF: Final = MappingProxyType({code: letter for letter, code in MORSE.items()})
ALLOWED_CODES: Final[str] = " ".join(f"{c} {MORSE[c]}" for c in LABELS)


class InputFormat(StrEnum):
    LETTERS = "letters"
    MORSE = "morse"


class MorseMode(StrEnum):
    SLASH = "slash"
    SPACE = "space"


@dataclass(frozen=True, slots=True)
class MorseLetters:
    letters: str  # letters of LABELS (any length)
    mode: MorseMode
    tokens: int  # non-empty tokens
    empty_tokens: int  # empty tokens removed with a warning (slash mode)
    terminator: bool  # a final '/' was accepted silently (slash mode)
    removed_whitespace: int  # inner whitespace removed with a warning (slash mode)
    warnings: tuple[str, ...]


def detect_format(raw: str) -> InputFormat:
    """Morse iff every character is '.', '-', '/' or whitespace and at least one is not
    whitespace; otherwise letters (the empty and the whitespace-only input are letters)."""
    if raw.strip() and all(c in MORSE_CHARS or c.isspace() for c in raw):
        return InputFormat.MORSE
    return InputFormat.LETTERS


def _letter(token: str, number: int) -> str:
    letter = LETTER_OF.get(token)
    if letter is None:
        raise InputError(f"unknown Morse code '{token}' (token {number}); allowed: "
                         f"{ALLOWED_CODES}")
    return letter


def decode_morse(raw: str) -> MorseLetters:
    """Morse text -> letters, SPEC §10.2 (slash or space mode). InputError (exit 3) for an
    unknown code. The odd-length check is the caller's (``morse`` allows odd lengths)."""
    if "/" not in raw:
        tokens = raw.split()
        letters = "".join(_letter(t, i) for i, t in enumerate(tokens, start=1))
        return MorseLetters(letters, MorseMode.SPACE, len(tokens), 0, False, 0, ())

    body = raw.strip()  # leading/trailing whitespace: silent (decision E2)
    inner = sum(1 for c in body if c.isspace())
    compact = "".join(c for c in body if not c.isspace())
    parts = compact.split("/")  # raw split; empty tokens keep their number (D21, D35)
    letters = "".join(_letter(t, i) for i, t in enumerate(parts, start=1) if t)
    terminator = compact.endswith("/")
    empty = sum(1 for t in parts if not t) - (1 if terminator else 0)
    warnings: list[str] = []
    if inner:
        warnings.append(f"removed {inner} whitespace characters from the Morse input")
    if empty:
        warnings.append(f"removed {empty} empty Morse token(s) ('//' or a leading '/')")
    return MorseLetters(letters, MorseMode.SLASH, sum(1 for t in parts if t), empty,
                        terminator, inner, tuple(warnings))


def encode_morse(letters: str) -> str:
    """Letters of LABELS -> Morse in the format of the Opgave 3 file: codes joined by '/'
    and a final '/' (D24); the empty string encodes to the empty string."""
    if not letters:
        return ""
    return "/".join(MORSE[c] for c in letters) + "/"
