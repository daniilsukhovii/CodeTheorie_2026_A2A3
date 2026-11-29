"""Seeds and seed derivation (SPEC.md §3.4).

Randomness is always passed explicitly as a ``random.Random``; no module-level
``random.*`` calls anywhere (CLAUDE.md).
"""

import hashlib
import random
import secrets


def resolve_master_seed(seed: int | None) -> tuple[int, bool]:
    """Return ``(seed, was_generated)``; ``None`` -> a fresh 32-bit seed (answer Q13)."""
    if seed is None:
        return secrets.randbits(32), True
    return seed, False


def derive_seed(master: int, *parts: str | int) -> int:
    """Deterministic 64-bit sub-seed, independent of process and worker count."""
    material = "codetheorie|" + "|".join(map(str, (master, *parts)))
    return int.from_bytes(hashlib.sha256(material.encode()).digest()[:8], "big")


def make_rng(seed: int) -> random.Random:
    """A new, independent generator seeded with ``seed``."""
    return random.Random(seed)
