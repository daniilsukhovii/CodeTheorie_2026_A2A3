"""K01, K02 (kernel) and shifts / canonical form / keyword recognition (infra).

SPEC §5.1-5.2, §5.6-5.8, §11.1, §11.5.
"""

import pytest

from codetheorie.common.alphabet import AZ, PLAYFAIR25
from codetheorie.common.rng import make_rng
from codetheorie.playfair.square import (
    canonical_key,
    equivalent_keys,
    format_square,
    keyword_verdict,
    letter_positions,
    random_key,
    recognise_keyword,
    shift_key,
    square_from_keyword,
    transpose_key,
)
from tests.conftest import PALMERSTON as K

# ------------------------------------------------------------------- kernels K01, K02

@pytest.mark.kernel
def test_keyword_palmerston() -> None:
    """SPEC §5.2, §11.1; [M §2]."""
    key = square_from_keyword("PALMERSTON")
    assert key == K
    assert [key[5 * r: 5 * r + 5] for r in range(5)] == ["PALME", "RSTON", "BCDFG", "HIKQU",
                                                        "VWXYZ"]


@pytest.mark.kernel
def test_keyword_jupiterj() -> None:
    """[S D11] — SPEC §11.1."""
    assert square_from_keyword("JUPITERJ") == "IUPTERABCDFGHKLMNOQSVWXYZ"


@pytest.mark.kernel
@pytest.mark.parametrize("given", ["PALMERSTONBCDFGHIKQUVWXY", "PALMERSTONBCDFGHIKQUVWXYP",
                                   "PALMERSTONBCDFGHJKQUVWXYZ"])
def test_key_normalisation(given: str) -> None:
    """[S D12] — 24 letters, a repeated letter, a J; SPEC §5.2, §11.1."""
    assert square_from_keyword(given) == K


@pytest.mark.kernel
def test_empty_keyword_and_permutation_unchanged() -> None:
    """SPEC §5.2, §11.1."""
    assert square_from_keyword("") == PLAYFAIR25
    assert square_from_keyword(K) == K


@pytest.mark.kernel
def test_keyword_always_gives_a_permutation() -> None:
    """SPEC §11.1: 200 random seeded A–Z strings of length 0–40."""
    rng = make_rng(11)
    for _ in range(200):
        word = "".join(rng.choice(AZ) for _ in range(rng.randrange(41)))
        key = square_from_keyword(word)
        assert len(key) == 25 and set(key) == set(PLAYFAIR25), word


@pytest.mark.kernel
def test_letter_positions() -> None:
    """SPEC §5.1, §11.1."""
    pos = letter_positions(K)
    assert pos["P"] == (0, 0) and pos["E"] == (0, 4) and pos["N"] == (1, 4)
    assert pos["I"] == (3, 1) and pos["Z"] == (4, 4)
    assert len(pos) == 25
    for n, letter in enumerate(K):
        assert pos[letter] == (n // 5, n % 5)


# ------------------------------------------------------------------- infrastructure

def test_equivalent_keys() -> None:
    """SPEC §5.6-5.7, §11.5 (infra)."""
    keys = equivalent_keys(K)
    assert len(set(keys)) == 25 and keys[0] == K
    assert {canonical_key(k) for k in keys} == {"ALMEPSTONRCDFGBIKQUHWXYZV"}
    assert canonical_key(K) == min(keys)


def test_shift_and_transpose() -> None:
    """SPEC §5.6, §11.5 (infra); [S D13]."""
    assert shift_key(K, 1, 0) == "VWXYZPALMERSTONBCDFGHIKQU"  # [S D13]
    assert transpose_key(K) not in equivalent_keys(K)
    assert transpose_key(transpose_key(K)) == K


def test_canonical_is_idempotent() -> None:
    """SPEC §5.7, §11.5 (infra)."""
    rng = make_rng(1)
    for _ in range(50):
        c = canonical_key(random_key(rng))
        assert canonical_key(c) == c and c[0] == "A"


def test_recognise_keyword_for_every_shift() -> None:
    """SPEC §5.8, §11.5 (infra)."""
    for s in equivalent_keys(K):
        guess = recognise_keyword(s)
        assert (guess.keyword, guess.tail) == ("PALMERSTON", "BCDFGHIKQUVWXYZ")
        assert guess.shifted_key == K and guess.verdict == "keyword"


def test_keyword_verdicts() -> None:
    """SPEC §5.8, answer Q05: tail ≥ 8 keyword, 6–7 possible, ≤ 5 none (infra)."""
    assert [keyword_verdict(t) for t in (5, 6, 7, 8, 25)] == ["none", "possible", "possible",
                                                             "keyword", "keyword"]


def test_random_key_and_format() -> None:
    """SPEC §4.1 (infra)."""
    a = random_key(make_rng(3))
    assert a == random_key(make_rng(3)) and set(a) == set(PLAYFAIR25)
    assert format_square(K)[0] == "P A L M E"
