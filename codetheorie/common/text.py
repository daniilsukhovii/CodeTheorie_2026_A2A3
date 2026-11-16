"""Normalisation and character validation (SPEC.md §3.3).

Generic over the allowed alphabet, so that the ADFGVX Opgave can allow digits later.
Only ASCII a-z is upper-cased; letters such as 'é', 'Ä', 'ß', 'ñ' are foreign characters.
"""

from dataclasses import dataclass

from codetheorie.common.errors import InputError


@dataclass(frozen=True, slots=True)
class Normalised:
    text: str
    removed_whitespace: int
    lowercased: int


def _upper_ascii(c: str) -> str:
    return chr(ord(c) - 32) if "a" <= c <= "z" else c


def strip_and_upper(raw: str, allowed: str, *, error_message: str) -> Normalised:
    """Remove every whitespace character, upper-case ASCII a-z, and check the rest.

    Raises InputError(error_message) if a remaining character is not in ``allowed``.
    """
    out: list[str] = []
    removed = 0
    lowered = 0
    allowed_set = set(allowed)
    for c in raw:
        if c.isspace():
            removed += 1
            continue
        u = _upper_ascii(c)
        if u != c:
            lowered += 1
        if u not in allowed_set:
            raise InputError(error_message)
        out.append(u)
    return Normalised("".join(out), removed, lowered)


def find_foreign(raw: str, allowed: str) -> list[tuple[int, str]]:
    """Positions (0-based, in ``raw``) and characters that are not whitespace and not in
    ``allowed`` after upper-casing ASCII a-z."""
    allowed_set = set(allowed)
    return [
        (i, c)
        for i, c in enumerate(raw)
        if not c.isspace() and _upper_ascii(c) not in allowed_set
    ]
