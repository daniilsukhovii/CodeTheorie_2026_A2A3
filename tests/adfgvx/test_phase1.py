"""Phase-1 statistic K27-K29 (kernel): SPEC_ADFGVX §7.1, §12.4; answer QX01,
clarification C1. Fixture tests use the student's own encryption (K25 + K23).

No numpy: K27-K29 do not use it today, so these tests run without it (decision S08,
AUD3-4; numpy MAY be imported inside K27-K29, D30: then add ``pytest.importorskip``).
"""

import math

import pytest

from src.adfgvx.cipher import encrypt_text
from src.adfgvx.kernels import AdfgvxKernels
from src.adfgvx.keys import equivalent_positions
from src.adfgvx.phase1 import digram_ioc, digram_pair_ioc, transposition_score
from src.adfgvx.square import random_square
from src.common.langdata import LANGUAGES
from src.common.order_search import random_positions, swap_column_blocks
from src.common.rng import derive_seed, make_rng
from src.common.transposition import untranspose
from tests.adfgvx.conftest import synthetic_key

pytestmark = pytest.mark.kernel


@pytest.mark.parametrize(("text", "expected"), [("", 0.0), ("ADFG", 0.0), ("ADAD", 1.0),
                                                ("AAAAAD", 1 / 3)])
def test_digram_ioc_values(text: str, expected: float) -> None:
    """SPEC_ADFGVX §7.1, §12.4."""
    assert digram_ioc(text) == pytest.approx(expected, abs=1e-12)


@pytest.mark.parametrize(("text", "expected"), [("ADADAD", 1.0), ("ADADFG", 0.0),
                                                ("ADAD", 0.0), ("", 0.0)])
def test_digram_pair_ioc_values(text: str, expected: float) -> None:
    """Answer QX01 (overlapping pairs) — SPEC_ADFGVX §7.1, §12.4."""
    assert digram_pair_ioc(text) == pytest.approx(expected, abs=1e-12)


@pytest.mark.parametrize("func", [digram_ioc, digram_pair_ioc])
def test_odd_length_is_an_error(func: object) -> None:
    """SPEC_ADFGVX §7.1 (D28)."""
    with pytest.raises(ValueError):
        func("ADF")  # type: ignore[operator]


def test_score_is_the_composition() -> None:
    """SPEC_ADFGVX §7.1, §12.4: K29 = K27(K24) + λ·K28(K24) for 20 random (c, p, λ)."""
    rng = make_rng(derive_seed(2026, "adfgvx-test", "k29"))
    for k in range(20):
        c = "".join(rng.choice("ADFGVX") for _ in range(2 * rng.randint(1, 200)))
        p = random_positions(rng, rng.randint(1, 10))
        lam = (0.0, 0.5, 1.0)[k % 3]
        m = untranspose(c, p)
        assert transposition_score(c, p, lam) == pytest.approx(
            digram_ioc(m) + lam * digram_pair_ioc(m), abs=1e-12)


def test_even_length_score_invariance() -> None:
    """SPEC_ADFGVX §7.1, §12.4: K29(c, p) == K29(c, p′) for even L."""
    rng = make_rng(derive_seed(2026, "adfgvx-test", "k29-even"))
    for length in (2, 4, 6, 8, 10):
        for _ in range(5):
            c = "".join(rng.choice("ADFGVX") for _ in range(2 * rng.randint(20, 300)))
            p = random_positions(rng, length)
            assert transposition_score(c, p, 1.0) == pytest.approx(
                transposition_score(c, equivalent_positions(p), 1.0), abs=1e-12)


@pytest.mark.parametrize("lang", LANGUAGES)
def test_square_invariance_on_fixtures(lang: str, fixture_plaintexts: dict[str, str]) -> None:
    """SPEC_ADFGVX §7.1, §12.4; docs/ADFGVX_MODEL.md §8: K27 of the true intermediate text
    is the same for two squares and lies in [0.055, 0.100] (0.061–0.094 with a margin)."""
    kernels = AdfgvxKernels.default()
    rng = make_rng(derive_seed(2026, "adfgvx-fixture", "invariance", lang))
    p = random_positions(rng, 7)
    values = []
    for _ in range(2):
        c = encrypt_text(fixture_plaintexts[lang], random_square(rng), p, kernels)
        values.append(digram_ioc(untranspose(c, p)))
    assert values[0] == pytest.approx(values[1], abs=1e-12)
    assert 0.055 <= values[0] <= 0.100


@pytest.mark.parametrize("lang", LANGUAGES)
@pytest.mark.parametrize("length", [4, 6, 8, 10])
def test_column_blocks_versus_equivalent_key(lang: str, length: int,
                                             fixture_plaintexts: dict[str, str]) -> None:
    """Answer QX01, clarification C1 — SPEC_ADFGVX §7.1, §12.4. Two different "swaps" of
    the true order p: K32 swap_column_blocks(p, i) at an even i EXCHANGES TWO BLOCKS of two
    columns (same digrams, other sequence: only IoC_p sees it, the true order scores
    strictly higher); equivalent_positions(p) SWAPS THE TWO COLUMNS INSIDE EVERY PAIR
    (§5.8: every digram reversed, the score is exactly equal)."""
    kernels = AdfgvxKernels.default()
    s, p = synthetic_key("blocks", lang, length, length=length)
    c = encrypt_text(fixture_plaintexts[lang], s, p, kernels)
    true = transposition_score(c, p, 1.0)
    assert math.isfinite(true)
    for i in range(0, length - 3, 2):
        assert true > transposition_score(c, swap_column_blocks(p, i), 1.0), i
    assert true == pytest.approx(transposition_score(c, equivalent_positions(p), 1.0),
                                 abs=1e-12)
