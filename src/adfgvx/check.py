"""Ciphertext validation, ciphertext facts and the re-encryption check.

SPEC_ADFGVX.md §4.8, §9.7, §10.2, §11.1 (``check``); docs/ADFGVX_MODEL.md §7;
ASSUMPTIONS.md XA3, XA4, XC5. Infrastructure: nothing here depends on the key; the facts
are those of docs/ADFGVX_MODEL.md §7 only (no digram counts, no IoC, no key length).
"""

from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass

from src.adfgvx.config import LABELS, MAX_KEY_LENGTH
from src.adfgvx.kernels import AdfgvxKernels
from src.adfgvx.morse import InputFormat, MorseMode, decode_morse, detect_format
from src.common.errors import InputError

__all__ = ["CiphertextFacts", "InputFormat", "ValidatedCiphertext", "ciphertext_facts",
           "first_mismatch", "format_facts", "validate_ciphertext", "verify_reencryption"]


@dataclass(frozen=True, slots=True)
class ValidatedCiphertext:
    text: str  # letters of LABELS, even length (any length with require_even=False)
    format: InputFormat
    original_length: int  # characters of the raw input
    morse_mode: str | None  # "slash" | "space" (Morse); letters: None
    tokens: int | None  # Morse: non-empty tokens; letters: None
    empty_tokens: int  # Morse slash mode: empty tokens removed with a warning; else 0
    terminator: bool  # Morse slash mode: a final '/' was accepted silently (answer QX16)
    removed_whitespace: int  # inner whitespace removed with a warning (slash mode, letters)
    lowercased: int  # letters input only
    warnings: tuple[str, ...]


def odd_length_error(n: int) -> InputError:
    return InputError(f"the ciphertext has an odd number of letters ({n}); an ADFGVX "
                      "ciphertext has even length")


def validate_ciphertext(raw: str, *, require_even: bool = True) -> ValidatedCiphertext:
    """§10.2: format detection, Morse (slash or space mode) or letters, odd length (step L3,
    skipped for ``morse`` with ``require_even=False``). Errors (exit 3) are raised before
    any warning is returned (D21)."""
    if detect_format(raw) is InputFormat.MORSE:
        m = decode_morse(raw)
        if require_even and len(m.letters) % 2:
            raise odd_length_error(len(m.letters))
        return ValidatedCiphertext(
            text=m.letters, format=InputFormat.MORSE, original_length=len(raw),
            morse_mode=str(m.mode), tokens=m.tokens, empty_tokens=m.empty_tokens,
            terminator=m.terminator, removed_whitespace=m.removed_whitespace, lowercased=0,
            warnings=m.warnings)

    allowed = set(LABELS + LABELS.lower())
    for position, c in enumerate(raw, start=1):
        if not c.isspace() and c not in allowed:
            raise InputError(f"'{c}' at position {position} is not an ADFGVX letter "
                             "(A D F G V X) or Morse code")
    # leading and trailing whitespace: silent, as decision E2 for Morse (decision S08, AUD3-11);
    # whitespace between the first and the last other character: removed with a warning
    body = raw.strip()
    compact = "".join(c for c in body if not c.isspace())
    spaces = len(body) - len(compact)
    lowered = sum(1 for c in compact if c.islower())
    text = compact.upper()
    if require_even and len(text) % 2:
        raise odd_length_error(len(text))
    warnings: list[str] = []
    if spaces:
        warnings.append(f"removed {spaces} whitespace characters from the ciphertext")
    if lowered:
        warnings.append(f"converted {lowered} lower-case letters to upper case")
    return ValidatedCiphertext(
        text=text, format=InputFormat.LETTERS, original_length=len(raw), morse_mode=None,
        tokens=None, empty_tokens=0, terminator=False, removed_whitespace=spaces,
        lowercased=lowered, warnings=tuple(warnings))


@dataclass(frozen=True, slots=True)
class CiphertextFacts:
    format: InputFormat
    characters: int
    morse_mode: str | None
    tokens: int | None
    empty_tokens: int
    terminator: bool
    letters: int
    symbols: int  # letters / 2
    counts: dict[str, int]  # per letter of LABELS, in LABELS order
    mod5: int  # N mod 5
    mod_l: dict[int, int]  # N mod L for L = 1 ... 10


def ciphertext_facts(v: ValidatedCiphertext) -> CiphertextFacts:
    """Facts of docs/ADFGVX_MODEL.md §7 only; nothing key-dependent (CLAUDE.md)."""
    n = len(v.text)
    counter = Counter(v.text)
    return CiphertextFacts(
        format=v.format, characters=v.original_length, morse_mode=v.morse_mode,
        tokens=v.tokens, empty_tokens=v.empty_tokens, terminator=v.terminator,
        letters=n, symbols=n // 2, counts={c: counter.get(c, 0) for c in LABELS},
        mod5=n % 5, mod_l={length: n % length for length in range(1, MAX_KEY_LENGTH + 1)})


def format_facts(f: CiphertextFacts) -> list[str]:
    lines = [f"format: {f.format}" + (f" ({f.morse_mode} mode)" if f.morse_mode else ""),
             f"characters: {f.characters}"]
    if f.format is InputFormat.MORSE:
        lines.append(f"Morse tokens: {f.tokens}")
        if f.morse_mode == MorseMode.SLASH:
            lines.append(f"empty tokens removed: {f.empty_tokens}")
            lines.append(f"final '/' terminator: {'yes' if f.terminator else 'no'}")
    lines += [
        f"letters: {f.letters}",
        f"symbols: {f.symbols}",
        "counts: " + "  ".join(f"{c} {k}" for c, k in f.counts.items()),
        f"N mod 5: {f.mod5}",
        f"N mod L (L = 1..{MAX_KEY_LENGTH}): " + " ".join(str(v) for v in f.mod_l.values()),
    ]
    return lines


def first_mismatch(produced: str, ciphertext: str) -> int | None:
    """1-based letter number of the first difference, or None if equal."""
    for i in range(max(len(produced), len(ciphertext))):
        if produced[i:i + 1] != ciphertext[i:i + 1]:
            return i + 1
    return None


def verify_reencryption(plaintext: str, square: str, positions: Sequence[int],
                        ciphertext: str, kernels: AdfgvxKernels) -> int | None:
    """[S XC5]: K23(K25(plaintext, square), positions) == ciphertext. None = OK, else the
    first mismatching letter (1-based); a plaintext the kernels reject (ValueError) is a
    mismatch at letter 1. (derived, §5.7) Holds for every key: it checks the kernels."""
    try:
        produced = kernels.transpose(kernels.polybius_encode(plaintext, square), positions)
    except ValueError:
        return 1
    return first_mismatch(produced, ciphertext)
