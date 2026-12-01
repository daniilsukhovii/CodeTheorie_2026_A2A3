"""Transposition-key input (infra): SPEC_ADFGVX §10.3, §12.10, answer QX11, D23."""

import pytest

from src.adfgvx.keys import equivalent_positions, parse_keyword, parse_order
from src.common.errors import InputError
from tests.adfgvx import fakes


@pytest.mark.parametrize(("raw", "word", "warnings"), [
    ("DEUTSCH", "DEUTSCH", ()),
    ("  DEUTSCH \n", "DEUTSCH", ()),
    ("DEUT SCH", "DEUTSCH", ("removed 1 whitespace characters from the keyword: DEUTSCH",)),
    ("deutsch", "DEUTSCH", ("keyword converted to upper case: DEUTSCH",)),
    ("deut sch", "DEUTSCH", ("removed 1 whitespace characters from the keyword: DEUTSCH",
                             "keyword converted to upper case: DEUTSCH")),
])
def test_keyword_normalisation(raw: str, word: str, warnings: tuple[str, ...]) -> None:
    """[S XD7], answer QX11 — SPEC_ADFGVX §10.3 (positions from the fake, pre-recorded K21)."""
    key = parse_keyword(raw, fakes.fake_kernels())
    assert (key.keyword, key.warnings) == (word, warnings)
    assert key.positions == (2, 3, 7, 6, 5, 1, 4)


@pytest.mark.parametrize(("raw", "message"), [
    ("", "the keyword must have 1 to 10 letters"),
    ("   ", "the keyword must have 1 to 10 letters"),
    ("DEUTSCH1", "a keyword may contain only the letters A-Z; found '1'"),
    ("DEUTSCHÄ", "a keyword may contain only the letters A-Z; found 'Ä'"),
    ("CRYPTOGRAPHY", "the keyword is longer than 10 letters (12)"),
    ("CRYPTO GRAPHY", "the keyword is longer than 10 letters (12)"),
])
def test_keyword_errors(raw: str, message: str) -> None:
    """[S XD6], [S XD7], answer QX11 — SPEC_ADFGVX §10.3."""
    with pytest.raises(InputError) as info:
        parse_keyword(raw, fakes.fake_kernels())
    assert str(info.value) == message


@pytest.mark.parametrize(("raw", "positions"), [
    ("2 3 7 6 5 1 4", (2, 3, 7, 6, 5, 1, 4)), ("2,3,7,6,5,1,4", (2, 3, 7, 6, 5, 1, 4)),
    (" 2, 1 ", (2, 1)), ("1", (1,)), ("10 9 8 7 6 5 4 3 2 1", tuple(range(10, 0, -1))),
])
def test_order(raw: str, positions: tuple[int, ...]) -> None:
    """D23 — SPEC_ADFGVX §10.3."""
    key = parse_order(raw)
    assert key.positions == positions and key.keyword is None and key.warnings == ()


@pytest.mark.parametrize("raw", ["", "1 1", "2 3", "0 1", "1 2 x", "1.0 2",
                                 "1 2 3 4 5 6 7 8 9 10 11", "-1"])
def test_order_errors(raw: str) -> None:
    """D23 — SPEC_ADFGVX §10.3."""
    with pytest.raises(InputError) as info:
        parse_order(raw)
    assert str(info.value) == ("--order must be a permutation of 1..L with 1 <= L <= 10; "
                               f"got '{raw}'")


def test_equivalent_positions() -> None:
    """SPEC_ADFGVX §5.8, §12.10: swap grid columns 2i <-> 2i+1; an involution; even L only."""
    p = (2, 3, 7, 6, 5, 1, 4, 8)
    assert equivalent_positions(p) == (3, 2, 6, 7, 1, 5, 8, 4)
    assert equivalent_positions(equivalent_positions(p)) == p
    with pytest.raises(ValueError):
        equivalent_positions((1, 2, 3))
