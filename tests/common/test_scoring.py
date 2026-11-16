"""Kernel tests K08-K11: scoring and language identification (SPEC §7.1-7.2, §11.8)."""

import statistics
from pathlib import Path

import pytest

from codetheorie.common.langdata import LANGUAGES, NGramTable, load_table, load_tables, ngram_index
from codetheorie.common.rng import make_rng
from codetheorie.common.scoring import (
    average_ngram_score,
    choose_language,
    ngram_score,
    rank_languages,
)
from codetheorie.playfair.prepare import prepare_plaintext

pytestmark = pytest.mark.kernel

REFERENCE_200 = {"nl": -9.28, "en": -9.30, "de": -8.72, "fr": -9.50, "es": -10.48,
                 "it": -9.71}  # docs/LANGUAGE_DATA.md §1.3


@pytest.fixture(scope="module")
def tables(data_dir: Path) -> dict[str, NGramTable]:
    return load_tables(data_dir, LANGUAGES, 4)


def test_choose_language_order_and_ties() -> None:
    """SPEC §7.2, §11.8: higher first, ties alphabetical; a permutation of the keys."""
    assert choose_language({"en": -9.3, "de": -9.3, "nl": -12.0}) == ["de", "en", "nl"]
    assert choose_language({"it": -20.0, "fr": -9.0}) == ["fr", "it"]
    assert choose_language({}) == []


@pytest.mark.data
def test_ngram_score_definition(data_dir: Path) -> None:
    """SPEC §7.1, §11.8: overlapping 4-grams, sum, natural log; 0.0 below n letters."""
    t = load_table(data_dir, "en", 4)
    assert ngram_score("", t) == 0.0
    assert ngram_score("ABC", t) == 0.0
    assert ngram_score("ABCD", t) == pytest.approx(t.logp[ngram_index("ABCD")], abs=1e-12)
    two = t.logp[ngram_index("ABCD")] + t.logp[ngram_index("BCDE")]
    assert ngram_score("ABCDE", t) == pytest.approx(two, abs=1e-12)


@pytest.mark.data
def test_average_ngram_score_definition(data_dir: Path, fixture_texts: dict[str, str]) -> None:
    """SPEC §7.1, §11.8: average = sum / (ℓ − 3); ValueError below 4 letters."""
    t = load_table(data_dir, "en", 4)
    text = fixture_texts["en"][:600]
    assert average_ngram_score(text, t) == pytest.approx(ngram_score(text, t) / 597, rel=1e-12)
    with pytest.raises(ValueError):
        average_ngram_score("ABC", t)


@pytest.mark.data
def test_whole_fixture_identifies_its_language(tables: dict[str, NGramTable],
                                               fixture_texts: dict[str, str]) -> None:
    """SPEC §11.8: each 4 000-letter fixture → own language first, raw and after K03."""
    for lang, text in fixture_texts.items():
        ranking = rank_languages(text, tables)
        assert ranking[0][0] == lang, ranking
        assert sorted(code for code, _ in ranking) == sorted(LANGUAGES)
        assert rank_languages(prepare_plaintext(text), tables)[0][0] == lang


@pytest.mark.data
def test_excerpt_identification_rate(tables: dict[str, NGramTable],
                                     fixture_texts: dict[str, str]) -> None:
    """SPEC §11.8: 20 non-overlapping 200-letter excerpts per language, ≥ 95 % correct."""
    correct = total = 0
    for lang, text in fixture_texts.items():
        for k in range(20):
            excerpt = text[200 * k: 200 * (k + 1)]
            correct += rank_languages(excerpt, tables)[0][0] == lang
            total += 1
    assert total == 120 and correct / total >= 0.95


@pytest.mark.data
def test_calibration(tables: dict[str, NGramTable], fixture_texts: dict[str, str]) -> None:
    """SPEC §11.8: mean 200-letter score within ±1.0 of [D §1.3]; random letters in
    [−20.5, −16.0] for every table."""
    for lang, text in fixture_texts.items():
        scores = [average_ngram_score(text[200 * k: 200 * (k + 1)], tables[lang])
                  for k in range(20)]
        assert abs(statistics.mean(scores) - REFERENCE_200[lang]) <= 1.0, (lang, scores)
    rng = make_rng(1)
    noise = "".join(rng.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ") for _ in range(200))
    for lang, table in tables.items():
        assert -20.5 <= average_ngram_score(noise, table) <= -16.0, lang
