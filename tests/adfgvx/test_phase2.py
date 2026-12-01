"""Phase-2 kernels K36-K41 (kernel): SPEC_ADFGVX §8, §12.6; answers QX03, QX04, QX13.
Table tests need data/ct2 (marker ``data``); K41 runs a search (``slow``).
"""

import random
from pathlib import Path

import pytest

from src.adfgvx.config import SYMBOLS
from src.adfgvx.phase2 import (
    Phase2Params,
    frequency_rank_key,
    mutate_substitution,
    search_substitution,
    swap_symbols,
    symbol_average_score,
    symbol_score,
)
from src.adfgvx.square import polybius_decode, polybius_encode, random_square
from src.common.alphabet import AZ
from src.common.langdata import LANGUAGES, NGramTable, load_table
from src.common.rng import derive_seed, make_rng
from src.common.scoring import average_ngram_score, ngram_score
from tests.adfgvx.conftest import SQ

pytestmark = pytest.mark.kernel


# ------------------------------------------------------------------------ K36, K37

def test_swap_symbols_example() -> None:
    """SPEC_ADFGVX §8.4, §12.6."""
    assert swap_symbols(SQ, 0, 35) == "MZWR1F9B6CL5Q7JPGXEVY3AN8ODH02U4ISTK"


@pytest.mark.parametrize(("i", "j"), [(3, 3), (-1, 2), (0, 36), (36, 0)])
def test_swap_symbols_invalid(i: int, j: int) -> None:
    """SPEC_ADFGVX §8.4, §12.6: ValueError for i = j or out of range."""
    with pytest.raises(ValueError):
        swap_symbols(SQ, i, j)


def test_mutation_is_a_two_position_swap() -> None:
    """SPEC_ADFGVX §8.4, §12.6: 5 000 seeded calls: a permutation, ≠ input, two positions."""
    rng = make_rng(derive_seed(2026, "adfgvx-test", "k37"))
    key = SQ
    for _ in range(5000):
        new = mutate_substitution(key, rng)
        assert sorted(new) == sorted(key) and new != key
        assert sum(a != b for a, b in zip(new, key, strict=True)) == 2
        key = new


# ------------------------------------------------------------------- K38-K40 (data)

@pytest.fixture(scope="module")
def en4(data_dir: Path) -> NGramTable:
    return load_table(data_dir, "en", 4)


@pytest.mark.data
def test_frequency_rank_key(data_dir: Path) -> None:
    """Answer QX13, D28 — SPEC_ADFGVX §8.3, §12.6 (values follow from the rules of §8.3)."""
    table = load_table(data_dir, "en", 1)
    letters = sorted(AZ, key=lambda c: (-table.logp[AZ.index(c)], c))
    key = frequency_rank_key("ADADADFG", table)
    assert sorted(key) == sorted(SYMBOLS)
    assert key[1] == letters[0] and key[15] == letters[1]
    assert key[26:] == "0123456789"


@pytest.mark.data
def test_symbol_score_values(en4: NGramTable) -> None:
    """[S XA8 (a)], answer QX03 — SPEC_ADFGVX §8.1, §12.6."""
    assert symbol_score("ABCDE", en4, -60.0) == pytest.approx(ngram_score("ABCDE", en4))
    assert symbol_score("AB1CDEF", en4, -60.0) == pytest.approx(ngram_score("CDEF", en4) - 60)
    assert symbol_score("", en4, -60.0) == 0.0
    assert symbol_score("1234", en4, -60.0) == pytest.approx(-240.0)


@pytest.mark.data
def test_symbol_average_score_values(en4: NGramTable) -> None:
    """Answer QX04 — SPEC_ADFGVX §8.1, §12.6: K39 / (len − 3)."""
    assert symbol_average_score("AB1CDEF", en4, -60.0) == pytest.approx(
        (ngram_score("CDEF", en4) - 60) / 4)
    assert symbol_average_score("1234", en4, -60.0) == pytest.approx(-240.0)
    assert symbol_average_score("ABCD", en4, -60.0) == pytest.approx(ngram_score("ABCD", en4))
    for short in ("ABC", "12", ""):
        with pytest.raises(ValueError):
            symbol_average_score(short, en4, -60.0)


@pytest.mark.data
@pytest.mark.parametrize("lang", LANGUAGES)
def test_scores_without_digits(lang: str, data_dir: Path,
                               fixture_plaintexts: dict[str, str]) -> None:
    """SPEC_ADFGVX §8.1, §12.6: for a text without digits K39 = K08 and K40 = K09."""
    table = load_table(data_dir, lang, 4)
    text = fixture_plaintexts[lang]
    assert symbol_score(text, table, -60.0) == pytest.approx(ngram_score(text, table))
    assert symbol_average_score(text, table, -60.0) == pytest.approx(
        average_ngram_score(text, table))


# ------------------------------------------------------------------- K41 (slow, data)

def _match(a: str, b: str) -> float:
    return sum(x == y for x, y in zip(a, b, strict=True)) / len(b)


@pytest.mark.slow
@pytest.mark.data
@pytest.mark.parametrize("lang", LANGUAGES)
def test_search_substitution_per_language(lang: str, data_dir: Path,
                                          fixture_plaintexts: dict[str, str]) -> None:
    """SPEC_ADFGVX §8.5, §12.6; docs/ADFGVX_MODEL.md §8 (11/12 runs 100 %): right order,
    default parameters, K38 initial key, up to 3 restarts: ≥ 99 % of the symbols right."""
    plain = fixture_plaintexts[lang]
    square = random_square(make_rng(derive_seed(2026, "adfgvx-fixture", "k41", lang)))
    intermediate = polybius_encode(plain, square)
    table4, table1 = load_table(data_dir, lang, 4), load_table(data_dir, lang, 1)
    initial = frequency_rank_key(intermediate, table1)
    best = 0.0
    for seed in (0, 1, 2):
        res = search_substitution(intermediate, table4, initial, make_rng(seed),
                                  Phase2Params())
        best = max(best, _match(polybius_decode(intermediate, res.best_state), plain))
        if best >= 0.99:
            return
    pytest.fail(f"{lang}: best match {best:.1%} after 3 restarts")


@pytest.mark.slow
@pytest.mark.data
def test_digits_are_recorded(data_dir: Path, fixture_texts: dict[str, str],
                             capsys: pytest.CaptureFixture[str]) -> None:
    """Answer QX03 — SPEC_ADFGVX §8.1, §12.6 (informative): letters ≥ 95 % right is
    asserted; the behaviour of the digits is only recorded (printed with ``-s``)."""
    base = fixture_texts["en"][:1725]
    plain = base[:500] + "1200" + base[500:1196] + "2026" + base[1196:]
    assert len(plain) == 1733
    true_digits = [i for i, c in enumerate(plain) if c.isdigit()]
    square = random_square(random.Random(derive_seed(2026, "adfgvx-fixture", "digits")))
    intermediate = polybius_encode(plain, square)
    table4, table1 = load_table(data_dir, "en", 4), load_table(data_dir, "en", 1)
    res = search_substitution(intermediate, table4, frequency_rank_key(intermediate, table1),
                              make_rng(0), Phase2Params())
    found = polybius_decode(intermediate, res.best_state)
    letters = [i for i, c in enumerate(plain) if c.isalpha()]
    assert sum(found[i] == plain[i] for i in letters) / len(letters) >= 0.95
    found_digits = [i for i, c in enumerate(found) if c.isdigit()]
    with capsys.disabled():
        print(f"\n[digits] digits in output: {len(found_digits)}; true digit positions "
              f"holding a digit: {sum(i in found_digits for i in true_digits)}/8; other "
              f"positions holding a digit: {sum(i not in true_digits for i in found_digits)}; "
              f"digit values found: {''.join(found[i] for i in true_digits)} "
              f"(true: 12002026)")
