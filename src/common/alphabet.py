"""Alphabets and letter <-> index maps (SPEC.md §3.1)."""

from collections.abc import Mapping
from types import MappingProxyType
from typing import Final

AZ: Final[str] = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
"""The 26 letters A-Z."""

PLAYFAIR25: Final[str] = "ABCDEFGHIKLMNOPQRSTUVWXYZ"
"""The 25 Playfair letters: A-Z without J (docs/PLAYFAIR_MODEL.md §1)."""

AZ_INDEX: Final[Mapping[str, int]] = MappingProxyType({c: i for i, c in enumerate(AZ)})
"""'A' -> 0 ... 'Z' -> 25."""


def to_indices(text: str, alphabet: str = AZ) -> bytes:
    """Map every character of ``text`` to its position in ``alphabet``.

    Raises ValueError on a character that is not in ``alphabet``.
    """
    index = {c: i for i, c in enumerate(alphabet)}
    try:
        return bytes(index[c] for c in text)
    except KeyError as exc:
        raise ValueError(f"character {exc.args[0]!r} is not in the alphabet") from None


def from_indices(data: bytes, alphabet: str = AZ) -> str:
    """Inverse of :func:`to_indices`."""
    return "".join(alphabet[i] for i in data)
