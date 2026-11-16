"""Infrastructure: ciphertext validation and facts (SPEC §9.2, §11.6, §11.11 D7-D10)."""

import pytest

from codetheorie.common.errors import InputError
from codetheorie.playfair.check import ciphertext_facts, first_mismatch, validate_ciphertext
from tests.conftest import OPGAVE2


def test_opgave2_facts() -> None:
    """[M §7] — SPEC §11.6 (no attack is run on this file)."""
    v = validate_ciphertext(OPGAVE2.read_text(encoding="utf-8"))
    assert v.warnings == ()
    f = ciphertext_facts(v.text)
    assert (f.letters, f.digraphs) == (3404, 1702)
    assert f.alphabet == "ABCDEFGHIKLMNOPQRSTUVWXYZ" and not f.has_j
    assert f.equal_pairs == 0 and f.distinct_digraphs == 298
    assert round(f.index_of_coincidence, 4) == 0.0537


def test_odd_length_is_repaired_with_warning() -> None:
    """[S D7], [S A3]."""
    v = validate_ciphertext("HERHM")
    assert v.text == "HERH" and v.dropped_last == "M"
    assert v.warnings == ("ciphertext has odd length (5 letters); dropped the last letter 'M'",)


def test_j_is_replaced_with_warning() -> None:
    """[S D8], [S A3]."""
    v = validate_ciphertext("HEJA")
    assert v.text == "HEIA" and v.j_replaced == 1
    assert v.warnings == ("ciphertext contains 1 J; replaced by I",)


def test_equal_pair_is_an_error() -> None:
    """[S D9]."""
    with pytest.raises(InputError) as info:
        validate_ciphertext("EEHE")
    assert str(info.value) == ("ciphertext digraph 1 ('EE', letters 1–2) has two equal "
                               "letters; not a Playfair ciphertext")


def test_case_and_whitespace_are_harmless() -> None:
    """[S D10], answer Q09: no warning."""
    v = validate_ciphertext("he rh\tma\n")
    assert v.text == "HERHMA" and v.warnings == ()


@pytest.mark.parametrize(("raw", "char", "pos"), [("HE1A", "1", 3), ("HE.A", ".", 3),
                                                  ("ÉA", "É", 1)])
def test_foreign_characters_are_an_error(raw: str, char: str, pos: int) -> None:
    """Answer Q09: digits and punctuation are an error."""
    with pytest.raises(InputError) as info:
        validate_ciphertext(raw)
    assert str(info.value) == (f"ciphertext may contain only letters and whitespace; found "
                               f"'{char}' at position {pos}")


def test_first_mismatch() -> None:
    assert first_mismatch("ABCD", "ABCD") is None
    assert first_mismatch("ABCE", "ABCD") == 2
    assert first_mismatch("AB", "ABCD") == 2
