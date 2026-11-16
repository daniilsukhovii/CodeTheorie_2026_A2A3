"""Kernel tests K19 (SPEC §4.5, §8.5)."""

from pathlib import Path

import pytest

from codetheorie.common.langdata import load_table
from codetheorie.common.rng import make_rng
from codetheorie.common.scoring import ngram_score
from codetheorie.playfair.attack import SearchParams, search_one
from codetheorie.playfair.cipher import decrypt_text, encrypt_prepared
from codetheorie.playfair.prepare import prepare_plaintext
from codetheorie.playfair.square import make_square, random_key

pytestmark = [pytest.mark.kernel, pytest.mark.data]


@pytest.fixture(scope="module")
def synthetic(fixture_texts: dict[str, str]) -> str:
    """Synthetic ciphertext made with the student's own encryption (CLAUDE.md)."""
    key = random_key(make_rng(99))
    return encrypt_prepared(make_square(key), prepare_plaintext(fixture_texts["en"][:1000]))


def test_search_one_contract(data_dir: Path, synthetic: str) -> None:
    """SPEC §4.5: iterations, reproducibility, best_score = 600-letter search score."""
    table = load_table(data_dir, "en", 4)
    params = SearchParams(t0=4.6, t_step=0.46, iterations_per_step=50)
    start = random_key(make_rng(1))
    a = search_one(synthetic, table, start, make_rng(2), params)
    b = search_one(synthetic, table, start, make_rng(2), params)
    assert a == b
    assert a.iterations == 10 * 50
    assert a.best_score >= a.final_score
    expected = ngram_score(decrypt_text(make_square(a.best_state), synthetic[:600]), table)
    assert a.best_score == pytest.approx(expected, abs=1e-6)


def test_search_one_preflight_parameters(data_dir: Path) -> None:
    """SPEC §8.7: iterations_per_step = 1 works."""
    table = load_table(data_dir, "en", 4)
    params = SearchParams(t0=0.46, t_step=0.46, iterations_per_step=1, score_letters=26)
    res = search_one("MTTBBNESWHTLMPTCUSGNBRPSOX", table, random_key(make_rng(0)),
                     make_rng(0), params)
    assert res.iterations == 1
