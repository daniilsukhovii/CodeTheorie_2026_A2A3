"""Kernel tests K12-K15 (SPEC §4.4, §11.9; answer Q07)."""

import pytest

from codetheorie.common.alphabet import PLAYFAIR25
from codetheorie.common.rng import make_rng
from codetheorie.playfair.config import MUTATION_PROBABILITIES
from codetheorie.playfair.mutations import mutate_key, swap_columns, swap_letters, swap_rows
from tests.conftest import PALMERSTON as K

pytestmark = pytest.mark.kernel


def test_swaps_on_palmerston() -> None:
    """SPEC §11.9."""
    assert swap_letters(K, 0, 1) == "APLMERSTONBCDFGHIKQUVWXYZ"
    assert swap_rows(K, 0, 1) == "RSTONPALMEBCDFGHIKQUVWXYZ"
    assert swap_columns(K, 0, 1) == "APLMESRTONCBDFGIHKQUWVXYZ"
    assert swap_letters(swap_letters(K, 3, 17), 3, 17) == K


def _kind(before: str, after: str) -> str:
    """Classify a mutation result (validator, not an implementation of K12-K14)."""
    diff = [i for i in range(25) if before[i] != after[i]]
    if len(diff) == 2:
        return "letters"
    rows = [(r1, r2) for r1 in range(5) for r2 in range(r1 + 1, 5)
            if swap_rows(before, r1, r2) == after]
    if rows:
        return "rows"
    cols = [(c1, c2) for c1 in range(5) for c2 in range(c1 + 1, 5)
            if swap_columns(before, c1, c2) == after]
    if cols:
        return "columns"
    return "other"


def test_mutate_key_kinds_and_frequencies() -> None:
    """SPEC §11.9, answer Q07: 10 000 seeded calls; always a different permutation; the
    shares of letter / row / column swaps are 0.90 / 0.05 / 0.05 within ± 0.015."""
    rng = make_rng(31)
    counts = {"letters": 0, "rows": 0, "columns": 0, "other": 0}
    key = K
    n = 10_000
    for _ in range(n):
        new = mutate_key(key, rng)
        assert new != key and len(new) == 25 and set(new) == set(PLAYFAIR25)
        counts[_kind(key, new)] += 1
        key = new
    assert counts["other"] == 0
    for kind, p in zip(("letters", "rows", "columns"), MUTATION_PROBABILITIES, strict=True):
        assert abs(counts[kind] / n - p) <= 0.015, counts


def test_mutate_key_reproducible() -> None:
    """SPEC §3.4, §4.4: an explicit seed reproduces the same mutation (CLAUDE.md)."""
    a = [mutate_key(K, make_rng(5)) for _ in range(3)]
    assert len(set(a)) == 1
