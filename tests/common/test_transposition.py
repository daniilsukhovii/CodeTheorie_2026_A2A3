"""Columnar transposition: K21-K24 (kernel) and helpers (infra).

SPEC_ADFGVX §3.2.1, §5.4-5.6, §12.1-12.3. Expected values: docs/ADFGVX_MODEL.md §3, §6
(golden vectors) and the trap cases [S XD5], [S XD13]; the rest are properties of
docs/ADFGVX_MODEL.md §5.
"""

import itertools
from collections import Counter

import pytest

from src.common.alphabet import AZ
from src.common.order_search import random_positions
from src.common.rng import derive_seed, make_rng
from src.common.transposition import (
    column_lengths,
    is_positions,
    keyword_positions,
    positions_to_abc_keyword,
    reading_order,
    transpose,
    untranspose,
)

MODEL_TABLE = {  # docs/ADFGVX_MODEL.md §3
    "OSYMANDIAS": (7, 8, 10, 5, 1, 6, 3, 4, 2, 9),
    "DEUTSCH": (2, 3, 7, 6, 5, 1, 4),
    "AGAMEMNON": (1, 4, 2, 5, 3, 6, 7, 9, 8),
    "MYCENAE": (5, 7, 2, 3, 6, 1, 4),
}


def rng(tag: str) -> object:
    return make_rng(derive_seed(2026, "adfgvx-test", tag))


# ------------------------------------------------------------------------ K21, K22

@pytest.mark.kernel
@pytest.mark.parametrize("word", list(MODEL_TABLE))
def test_keyword_positions_model_table(word: str) -> None:
    """SPEC_ADFGVX §5.4, §12.1; docs/ADFGVX_MODEL.md §3 (equal letters left to right)."""
    assert keyword_positions(word) == MODEL_TABLE[word]


@pytest.mark.kernel
def test_keyword_of_length_one() -> None:
    """[S XD5] — SPEC_ADFGVX §5.4, §12.1."""
    assert keyword_positions("A") == (1,)


@pytest.mark.kernel
def test_keyword_deutsc() -> None:
    """[S XD13] — SPEC_ADFGVX §5.4, §12.1."""
    assert keyword_positions("DEUTSC") == (2, 3, 6, 5, 4, 1)


@pytest.mark.kernel
def test_keyword_positions_property() -> None:
    """SPEC_ADFGVX §5.4, §12.1: a permutation; letter order, equal letters left to right."""
    r = rng("words")
    for _ in range(300):
        length = r.randint(1, 10)  # type: ignore[attr-defined]
        word = "".join(r.choice("ABCDE") for _ in range(length))  # type: ignore[attr-defined]
        p = keyword_positions(word)
        assert sorted(p) == list(range(1, length + 1)), word
        for i in range(length):
            for j in range(length):
                if word[i] < word[j] or (word[i] == word[j] and i < j):
                    assert p[i] < p[j], (word, i, j)


@pytest.mark.kernel
def test_abc_keyword_round_trip() -> None:
    """SPEC_ADFGVX §3.2.1, §12.1: K21(positions_to_abc_keyword(p)) == p."""
    r = rng("abc")
    for _ in range(300):
        p = random_positions(r, r.randint(1, 10))  # type: ignore[arg-type,attr-defined]
        assert keyword_positions(positions_to_abc_keyword(p)) == p


@pytest.mark.kernel
@pytest.mark.parametrize(("n", "length", "expected"), [
    (28, 10, (3, 3, 3, 3, 3, 3, 3, 3, 2, 2)), (28, 7, (4,) * 7), (3, 5, (1, 1, 1, 0, 0)),
    (0, 4, (0, 0, 0, 0)), (3466, 10, (347,) * 6 + (346,) * 4), (1, 1, (1,)),
])
def test_column_lengths_values(n: int, length: int, expected: tuple[int, ...]) -> None:
    """SPEC_ADFGVX §5.5, §12.1; docs/ADFGVX_MODEL.md §4, §6 (Ex. 1.6), §7 (3466 mod 10)."""
    assert tuple(column_lengths(n, length)) == expected


@pytest.mark.kernel
def test_column_lengths_property() -> None:
    """SPEC_ADFGVX §5.5, §12.1: sum N, non-increasing, max − min ≤ 1, first N mod L long."""
    for length in range(1, 11):
        for n in range(61):
            lengths = tuple(column_lengths(n, length))
            assert len(lengths) == length and sum(lengths) == n
            assert all(a >= b for a, b in itertools.pairwise(lengths))
            assert max(lengths) - min(lengths) <= 1
            assert lengths[:n % length] == (-(-n // length),) * (n % length)


@pytest.mark.kernel
@pytest.mark.parametrize(("n", "length"), [(-1, 3), (-5, 1), (3, 0), (0, 0), (3, -2)])
def test_column_lengths_errors(n: int, length: int) -> None:
    """SPEC_ADFGVX §5.5 (K22 contract): n < 0 or length < 1 → ValueError (AUD3-10)."""
    with pytest.raises(ValueError):
        column_lengths(n, length)


# ------------------------------------------------------------------------ K23, K24

GOLDEN = [  # docs/ADFGVX_MODEL.md §6
    ("COMPANYHASREACHEDPRIMARYGOAL", MODEL_TABLE["OSYMANDIAS"],
     "AHGARYDAHPLPCYNEOCRMOEASIMAR"),
    ("SENDARMOUREDCARTOHEADQUARTERSJ", MODEL_TABLE["AGAMEMNON"],
     "SRERNDDJAAUEEASDCQRRAMTRUHEOOT"),
    ("SRERNDDJAAUEEASDCQRRAMTRUHEOOT", MODEL_TABLE["MYCENAE"],
     "DEREEACRRUQUDAAOSJSMONERHRADTT"),
    ("FGAGVDVFXADGXVDGXFFGVGGAAGXG", MODEL_TABLE["DEUTSCH"],
     "DXGXFFDGGXGGVVVGVGFGGDFAAAXA"),
]


@pytest.mark.kernel
@pytest.mark.parametrize(("text", "p", "expected"), GOLDEN)
def test_transpose_golden(text: str, p: tuple[int, ...], expected: str) -> None:
    """SPEC_ADFGVX §5.6, §12.2; [N] Ex. 1.6, 1.7, 1.8 (docs/ADFGVX_MODEL.md §6)."""
    assert transpose(text, p) == expected


@pytest.mark.kernel
@pytest.mark.parametrize(("text", "p", "expected"), GOLDEN)
def test_untranspose_golden(text: str, p: tuple[int, ...], expected: str) -> None:
    """SPEC_ADFGVX §5.6, §12.2: K24 of the four results gives the inputs."""
    assert untranspose(expected, p) == text


@pytest.mark.kernel
def test_length_one_is_identity() -> None:
    """SPEC_ADFGVX §5.6, §12.2: L = 1 on 20 random strings."""
    r = rng("identity")
    for _ in range(20):
        t = "".join(r.choice(AZ) for _ in range(r.randint(0, 50)))  # type: ignore[attr-defined]
        assert transpose(t, (1,)) == t and untranspose(t, (1,)) == t


@pytest.mark.kernel
def test_untranspose_inverts_transpose() -> None:
    """SPEC_ADFGVX §5.6, §12.3; docs/ADFGVX_MODEL.md §5: every L = 1..10, N = 0..40, 5 orders
    each; the output is a permutation of the input."""
    r = rng("inverse")
    for length in range(1, 11):
        for n in range(41):
            t = "".join(r.choice(AZ) for _ in range(n))  # type: ignore[attr-defined]
            for _ in range(5):
                p = random_positions(r, length)  # type: ignore[arg-type]
                c = transpose(t, p)
                assert Counter(c) == Counter(t)
                assert untranspose(c, p) == t, (t, p)
                assert transpose(untranspose(t, p), p) == t


# ----------------------------------------------------------------- infrastructure

def test_positions_to_abc_keyword() -> None:
    """[S XA5 (b)] — SPEC_ADFGVX §3.2.1, §12.10."""
    assert positions_to_abc_keyword((2, 3, 7, 6, 5, 1, 4)) == "BCGFEAD"
    assert positions_to_abc_keyword((1,)) == "A"
    with pytest.raises(ValueError):
        positions_to_abc_keyword((1, 1))


def test_is_positions() -> None:
    """SPEC_ADFGVX §3.2.1."""
    assert is_positions((1,)) and is_positions((2, 3, 7, 6, 5, 1, 4))
    assert is_positions(tuple(range(1, 11)))
    for bad in [(), (0,), (1, 1), (2, 3), tuple(range(1, 12)), (1, 2.0)]:
        assert not is_positions(bad), bad  # type: ignore[arg-type]


def test_reading_order() -> None:
    """SPEC_ADFGVX §3.2.1: σ[k − 1] = the grid column with position k (messages only)."""
    assert reading_order((2, 3, 7, 6, 5, 1, 4)) == (5, 0, 1, 6, 4, 3, 2)
    assert reading_order((1,)) == (0,)
