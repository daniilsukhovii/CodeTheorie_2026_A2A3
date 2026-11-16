"""Ciphertext validation, ciphertext facts and the re-encryption check.

SPEC.md §4.7, §9.2, §10.1 (``check``); docs/PLAYFAIR_MODEL.md §7; ASSUMPTIONS.md A3, C5.
"""

from collections import Counter
from dataclasses import dataclass

from codetheorie.common.alphabet import AZ, PLAYFAIR25
from codetheorie.common.errors import InputError
from codetheorie.common.text import find_foreign
from codetheorie.playfair.kernels import PlayfairKernels
from codetheorie.playfair.square import Square


@dataclass(frozen=True, slots=True)
class ValidatedCiphertext:
    text: str  # A-Z without J, even length, no equal pair
    original_length: int  # characters in the input
    j_replaced: int
    dropped_last: str | None
    warnings: tuple[str, ...]


def validate_ciphertext(raw: str) -> ValidatedCiphertext:
    """SPEC §9.2 steps 1-5, in this order; InputError (exit 3) for steps 2 and 5."""
    foreign = find_foreign(raw, AZ)
    if foreign:
        position, char = foreign[0]
        raise InputError(
            f"ciphertext may contain only letters and whitespace; found '{char}' at "
            f"position {position + 1}"
        )
    text = "".join(c for c in raw if not c.isspace()).upper()
    warnings: list[str] = []
    j_count = text.count("J")
    if j_count:
        text = text.replace("J", "I")
        warnings.append(f"ciphertext contains {j_count} J; replaced by I")
    dropped: str | None = None
    if len(text) % 2:
        dropped = text[-1]
        warnings.append(
            f"ciphertext has odd length ({len(text)} letters); dropped the last letter "
            f"'{dropped}'"
        )
        text = text[:-1]
    for i in range(0, len(text), 2):
        if text[i] == text[i + 1]:
            k = i // 2
            raise InputError(
                f"ciphertext digraph {k + 1} ('{text[i:i + 2]}', letters {i + 1}–{i + 2}) "
                "has two equal letters; not a Playfair ciphertext"
            )
    return ValidatedCiphertext(text, len(raw), j_count, dropped, tuple(warnings))


@dataclass(frozen=True, slots=True)
class CiphertextFacts:
    letters: int
    digraphs: int
    alphabet: str
    has_j: bool
    equal_pairs: int
    distinct_digraphs: int
    index_of_coincidence: float


def ciphertext_facts(text: str) -> CiphertextFacts:
    """Facts of docs/PLAYFAIR_MODEL.md §7; IoC = Σ nᵢ(nᵢ − 1) / (N(N − 1))."""
    counts = Counter(text)
    n = len(text)
    pairs = [text[i:i + 2] for i in range(0, n - 1, 2)]
    ioc = sum(c * (c - 1) for c in counts.values()) / (n * (n - 1)) if n > 1 else 0.0
    return CiphertextFacts(
        letters=n,
        digraphs=len(pairs),
        alphabet="".join(sorted(counts)),
        has_j="J" in counts,
        equal_pairs=sum(1 for p in pairs if p[0] == p[1]),
        distinct_digraphs=len(set(pairs)),
        index_of_coincidence=ioc,
    )


def format_facts(facts: CiphertextFacts) -> list[str]:
    alphabet = facts.alphabet
    note = " (= the 25 Playfair letters)" if alphabet == PLAYFAIR25 else ""
    return [
        f"letters: {facts.letters}",
        f"digraphs: {facts.digraphs}",
        f"alphabet: {alphabet} ({len(alphabet)} letters){note}",
        f"J present: {'yes' if facts.has_j else 'no'}",
        f"equal pairs: {facts.equal_pairs}",
        f"distinct digraphs: {facts.distinct_digraphs} of 600",
        f"index of coincidence: {facts.index_of_coincidence:.4f}",
    ]


def first_mismatch(produced: str, ciphertext: str) -> int | None:
    """1-based digraph number of the first difference, or None if equal."""
    for i in range(0, max(len(produced), len(ciphertext)), 2):
        if produced[i:i + 2] != ciphertext[i:i + 2]:
            return i // 2 + 1
    return None


def verify_reencryption(square: Square, prepared: str, ciphertext: str,
                        kernels: PlayfairKernels) -> bool:
    """[S C5]: encrypting the prepared plaintext with the square gives the ciphertext."""
    try:
        produced = kernels.encrypt_prepared(square, prepared)
    except ValueError:
        return False
    return produced == ciphertext
