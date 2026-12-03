"""Phase-2 kernels K36-K42 (kernel): SPEC_ADFGVX §8, §12.6; answers QX03, QX04, QX13;
decision S05 (letter digrams K42, the K37 restriction, K41). Table tests need data/ct2
(marker ``data``); K41 runs a search (``slow``).

The S05 tests use only properties of the contracts (CLAUDE.md): the digram counts below are
a validator for "every member occurs at least as often as every non-member", not a ranking.
"""

import random
from collections import Counter
from pathlib import Path

import pytest

from src.adfgvx.config import DIGITS, LABELS, SYMBOLS
from src.adfgvx.phase2 import (
    Phase2Params,
    frequency_rank_key,
    letter_digrams,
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
from tests.adfgvx.conftest import SQ, digits_plaintext

pytestmark = pytest.mark.kernel
LETTERS_IN_KEY = 26  # S05: min(n, 26) letter digrams


def digram_counts(intermediate: str) -> Counter[int]:
    """Occurrences of each digram index d = 6·row + column (validator for K42's properties)."""
    pairs = zip(intermediate[0::2], intermediate[1::2], strict=True)
    return Counter(6 * LABELS.index(a) + LABELS.index(b) for a, b in pairs)


def key_with_letters_on(digrams: frozenset[int]) -> str:
    """A start key that gives a letter to every digram of ``digrams`` (test set-up, no
    ranking): letters A, B, … on the digrams in index order, the other symbols after them."""
    key = [""] * 36
    rest = iter(SYMBOLS)
    for d in sorted(digrams):
        key[d] = next(rest)
    for d in range(36):
        if not key[d]:
            key[d] = next(rest)
    return "".join(key)


@pytest.fixture(scope="module")
def intermediates(fixture_plaintexts: dict[str, str],
                  fixture_texts: dict[str, str]) -> dict[str, str]:
    """Synthetic intermediate texts made with the student's own K25 (CLAUDE.md): the six
    fixtures (no digits, n ≤ 26) and the en text with digits (n = 28), random squares."""
    texts = dict(fixture_plaintexts) | {"digits": digits_plaintext(fixture_texts)}
    return {name: polybius_encode(text, random_square(
        make_rng(derive_seed(2026, "adfgvx-fixture", "s05", name))))
        for name, text in texts.items()}


INTERMEDIATES = (*LANGUAGES, "digits")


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


def test_mutation_default_is_the_empty_set() -> None:
    """Decision S05 — SPEC_ADFGVX §8.4, §12.6: ``mutate_substitution(k, rng)`` and
    ``mutate_substitution(k, rng, frozenset())`` agree for equal rng states."""
    seed = derive_seed(2026, "adfgvx-test", "k37-default")
    rng_a, rng_b = make_rng(seed), make_rng(seed)
    key_a = key_b = SQ
    for _ in range(500):
        key_a = mutate_substitution(key_a, rng_a)
        key_b = mutate_substitution(key_b, rng_b, frozenset())
        assert key_a == key_b


# --------------------------------------------------------------- K42, K37 with S05

@pytest.mark.parametrize("name", INTERMEDIATES)
def test_letter_digrams_properties(name: str, intermediates: dict[str, str]) -> None:
    """Decision S05 — SPEC_ADFGVX §8.4, §12.6: min(n, 26) members, all occurring; every
    member occurs at least as often as every occurring non-member."""
    intermediate = intermediates[name]
    counts = digram_counts(intermediate)
    members = letter_digrams(intermediate)
    assert isinstance(members, frozenset)
    assert len(members) == min(len(counts), LETTERS_IN_KEY)
    assert members <= set(counts)
    others = set(counts) - members
    if others:
        assert min(counts[d] for d in members) >= max(counts[d] for d in others)


def test_intermediates_cover_both_cases(intermediates: dict[str, str]) -> None:
    """Decision S05: the digits text has n = 28 > 26 different digrams, every fixture n ≤ 26,
    so test_letter_digrams_properties covers both branches of min(n, 26)."""
    assert len(digram_counts(intermediates["digits"])) == 28
    assert all(len(digram_counts(intermediates[lang])) <= 26 for lang in LANGUAGES)


def test_letter_digrams_ties_and_empty() -> None:
    """Decision S05, D28 tie rule (lower digram index first) — SPEC_ADFGVX §12.6: every
    digram once (in reverse index order) → {0, …, 25}; the empty text → the empty set."""
    every_digram_once = "".join(a + b for a in reversed(LABELS) for b in reversed(LABELS))
    assert letter_digrams(every_digram_once) == frozenset(range(26))
    assert letter_digrams("") == frozenset()


@pytest.mark.parametrize("text", ["A", "ADF", "ADFB", "AZ", "adfg"])
def test_letter_digrams_invalid(text: str) -> None:
    """Decision S05 — SPEC_ADFGVX §8.4, §12.6: odd length or a letter outside ADFGVX →
    ValueError (as K38)."""
    with pytest.raises(ValueError):
        letter_digrams(text)


@pytest.mark.parametrize("name", INTERMEDIATES)
def test_mutation_keeps_letters_on_letter_digrams(name: str,
                                                  intermediates: dict[str, str]) -> None:
    """Decision S05 — SPEC_ADFGVX §8.4, §12.6: 5 000 chained mutations with the letter
    digrams of K42: every letter digram still holds a letter; each result is a permutation
    of the 36 symbols and differs from its input in exactly two positions."""
    members = letter_digrams(intermediates[name])
    rng = make_rng(derive_seed(2026, "adfgvx-test", "k37-s05", name))
    key = key_with_letters_on(members)
    for _ in range(5000):
        new = mutate_substitution(key, rng, members)
        assert sorted(new) == sorted(SYMBOLS)
        assert sum(a != b for a, b in zip(new, key, strict=True)) == 2
        assert all(new[d] not in DIGITS for d in members)
        key = new


def test_mutation_draws_every_allowed_swap(intermediates: dict[str, str]) -> None:
    """Decision S05 — SPEC_ADFGVX §8.4, §12.6: from one key, 20 000 draws hit every allowed
    pair and no forbidden one (allowed = the swap puts no digit on a letter digram; 370 of
    the 630 pairs here, ≈ 54 expected hits each)."""
    members = letter_digrams(intermediates["digits"])
    key = key_with_letters_on(members)
    allowed = {(i, j) for i in range(36) for j in range(i + 1, 36)
               if not ((key[i] in DIGITS and j in members)
                       or (key[j] in DIGITS and i in members))}
    rng = make_rng(derive_seed(2026, "adfgvx-test", "k37-uniform"))
    seen = set()
    for _ in range(20000):
        new = mutate_substitution(key, rng, members)
        seen.add(tuple(d for d in range(36) if new[d] != key[d]))
    assert seen == allowed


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
@pytest.mark.parametrize("name", INTERMEDIATES)
def test_frequency_rank_key_gives_letters_to_letter_digrams(
        name: str, data_dir: Path, intermediates: dict[str, str]) -> None:
    """Decision S05 — SPEC_ADFGVX §8.3, §12.6: K38's key holds a letter on every digram K42
    returns (the precondition of K41)."""
    table = load_table(data_dir, name if name in LANGUAGES else "en", 1)
    key = frequency_rank_key(intermediates[name], table)
    assert all(key[d] not in DIGITS for d in letter_digrams(intermediates[name]))


@pytest.mark.data
def test_symbol_score_values(en4: NGramTable) -> None:
    """[S XA8 (a), kept in (b)], answer QX03 — SPEC_ADFGVX §8.1, §12.6."""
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
    default parameters, K38 initial key, up to 3 restarts: ≥ 99 % of the symbols right;
    decision S05: a fixture has n ≤ 26 different symbols, so no result contains a digit."""
    pytest.importorskip("numpy")  # K41 uses numpy (decision S08, AUD3-4)
    plain = fixture_plaintexts[lang]
    square = random_square(make_rng(derive_seed(2026, "adfgvx-fixture", "k41", lang)))
    intermediate = polybius_encode(plain, square)
    table4, table1 = load_table(data_dir, lang, 4), load_table(data_dir, lang, 1)
    initial = frequency_rank_key(intermediate, table1)
    best = 0.0
    for seed in (0, 1, 2):
        res = search_substitution(intermediate, table4, initial, make_rng(seed),
                                  Phase2Params())
        found = polybius_decode(intermediate, res.best_state)
        assert not any(c in DIGITS for c in found), f"{lang} seed {seed}: digit in {found}"
        best = max(best, _match(found, plain))
        if best >= 0.99:
            return
    pytest.fail(f"{lang}: best match {best:.1%} after 3 restarts")


@pytest.mark.slow
@pytest.mark.data
def test_digits_are_the_rarest_symbols(data_dir: Path, fixture_texts: dict[str, str],
                                      capsys: pytest.CaptureFixture[str]) -> None:
    """Decision S05, answer QX03 — SPEC_ADFGVX §8.1, §12.6: n = 28 different symbols, so the
    result has exactly n − 26 = 2 different digit symbols (asserted), and the letters are
    ≥ 95 % right (asserted). Which positions and values the digits get is recorded (printed
    with ``-s``)."""
    pytest.importorskip("numpy")  # K41 uses numpy (decision S08, AUD3-4)
    plain = digits_plaintext(fixture_texts)
    assert len(plain) == 1733
    true_digits = [i for i, c in enumerate(plain) if c.isdigit()]
    square = random_square(random.Random(derive_seed(2026, "adfgvx-fixture", "digits")))
    intermediate = polybius_encode(plain, square)
    table4, table1 = load_table(data_dir, "en", 4), load_table(data_dir, "en", 1)
    res = search_substitution(intermediate, table4, frequency_rank_key(intermediate, table1),
                              make_rng(0), Phase2Params())
    found = polybius_decode(intermediate, res.best_state)
    n = len(digram_counts(intermediate))
    assert n == 28
    assert len({c for c in found if c in DIGITS}) == n - LETTERS_IN_KEY
    letters = [i for i, c in enumerate(plain) if c.isalpha()]
    assert sum(found[i] == plain[i] for i in letters) / len(letters) >= 0.95
    found_digits = [i for i, c in enumerate(found) if c.isdigit()]
    with capsys.disabled():
        print(f"\n[digits] digits in output: {len(found_digits)}; true digit positions "
              f"holding a digit: {sum(i in found_digits for i in true_digits)}/8; other "
              f"positions holding a digit: {sum(i not in true_digits for i in found_digits)}; "
              f"digit values found: {''.join(found[i] for i in true_digits)} "
              f"(true: 12002026)")


@pytest.mark.slow
@pytest.mark.data
def test_search_score_is_the_symbol_score(data_dir: Path,
                                          intermediates: dict[str, str]) -> None:
    """K41 contract invariant (SPEC_ADFGVX §8.5, §12.6; AUD3-5): best_score = K39 of the
    decryption with best_state, here for the intermediate text with digits (n = 28),
    P = −60 and a short schedule (2.0 → 1.0, 200 iterations per step)."""
    pytest.importorskip("numpy")  # K41 uses numpy (decision S08, AUD3-4)
    intermediate = intermediates["digits"]
    table4, table1 = load_table(data_dir, "en", 4), load_table(data_dir, "en", 1)
    params = Phase2Params(t0=2.0, t_step=1.0, iterations_per_step=200, digit_penalty=-60.0)
    res = search_substitution(intermediate, table4, frequency_rank_key(intermediate, table1),
                              make_rng(0), params)
    expected = symbol_score(polybius_decode(intermediate, res.best_state), table4, -60.0)
    assert abs(res.best_score - expected) <= 1e-6
