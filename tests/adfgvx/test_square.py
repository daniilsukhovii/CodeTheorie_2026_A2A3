"""Polybius square: K25, K26 (kernel) and square helpers (infra).

SPEC_ADFGVX §4.2, §5.3, §9.8, §10.4, §12.3, §12.10. Golden values: docs/ADFGVX_MODEL.md §2,
§6; [S XD8], [S XD11].
"""

import pytest

from src.adfgvx.config import SYMBOLS
from src.adfgvx.square import (
    MARK_LEGEND,
    digit_cells,
    digram_of_index,
    format_square,
    format_square_marked,
    index_of_digram,
    is_square,
    normalise_square,
    polybius_decode,
    polybius_encode,
    random_square,
    transpose_square,
    unused_digrams,
)
from src.common.errors import InputError
from src.common.rng import derive_seed, make_rng
from tests.adfgvx.conftest import SQ

INTERMEDIATE = "FGAGVDVFXADGXVDGXFFGVGGAAGXG"  # docs/ADFGVX_MODEL.md §6


# ------------------------------------------------------------------------ K25, K26

@pytest.mark.kernel
def test_encode_golden() -> None:
    """SPEC_ADFGVX §5.3, §12.3; [N] Ex. 1.8 (docs/ADFGVX_MODEL.md §6)."""
    assert polybius_encode("PRODUCTCIPHERS", SQ) == INTERMEDIATE
    assert [polybius_encode(c, SQ) for c in "K1P0M"] == ["AA", "AV", "FG", "VV", "XX"]
    assert polybius_encode("", SQ) == ""


@pytest.mark.kernel
def test_decode_golden() -> None:
    """[S XD11] — SPEC_ADFGVX §5.3, §12.3: DX → 5, GX → N."""
    assert polybius_decode(INTERMEDIATE, SQ) == "PRODUCTCIPHERS"
    assert polybius_decode("DXGX", SQ) == "5N"


@pytest.mark.kernel
def test_all_symbols_get_distinct_digrams() -> None:
    """SPEC_ADFGVX §5.3, §12.3."""
    digrams = [polybius_encode(c, SQ) for c in SYMBOLS]
    assert len(set(digrams)) == 36 and all(len(d) == 2 for d in digrams)


@pytest.mark.kernel
def test_decode_inverts_encode() -> None:
    """SPEC_ADFGVX §5.3, §12.3: 50 random squares × 20 random texts (length 0-200)."""
    rng = make_rng(derive_seed(2026, "adfgvx-test", "polybius"))
    for _ in range(50):
        s = random_square(rng)
        for _ in range(20):
            t = "".join(rng.choice(SYMBOLS) for _ in range(rng.randint(0, 200)))
            m = polybius_encode(t, s)
            assert len(m) == 2 * len(t) and set(m) <= set("ADFGVX")
            assert polybius_decode(m, s) == t


@pytest.mark.kernel
def test_kernel_preconditions() -> None:
    """SPEC_ADFGVX §4.2: a violated precondition → ValueError."""
    with pytest.raises(ValueError):
        polybius_encode("a", SQ)
    with pytest.raises(ValueError):
        polybius_decode("ADF", SQ)
    with pytest.raises(ValueError):
        polybius_decode("AB", SQ)


# ----------------------------------------------------------------- infrastructure

@pytest.mark.parametrize(("raw", "removed", "appended", "warnings"), [
    (SQ[:-1], "", "M", (f"square normalised to {SQ} (removed repeats: none; appended: M)",)),
    (SQ[:-1] + "K", "K", "M",
     (f"square normalised to {SQ} (removed repeats: K; appended: M)",)),
    (SQ.lower(), "", "", ("square converted to upper case",)),
    (" ".join(SQ[i:i + 6] for i in range(0, 36, 6)), "", "", ()),
])
def test_normalise_square(raw: str, removed: str, appended: str,
                          warnings: tuple[str, ...]) -> None:
    """[S XD8], [S XA6 (b)] — SPEC_ADFGVX §10.4: each case gives the square of §5.3."""
    n = normalise_square(raw)
    assert (n.square, n.removed, n.appended, n.warnings) == (SQ, removed, appended, warnings)


def test_normalise_square_errors() -> None:
    """SPEC_ADFGVX §10.4 step 2: 1-based position in the raw input."""
    with pytest.raises(InputError) as info:
        normalise_square("KZ W-")
    assert str(info.value) == "the square may contain only A-Z and 0-9; found '-' at position 5"
    with pytest.raises(InputError):
        normalise_square("KZWé")


def test_format_square() -> None:
    """SPEC_ADFGVX §4.2, §5.3: 7 lines with the labels A D F G V X."""
    assert format_square(SQ) == ["    A D F G V X", "A   K Z W R 1 F", "D   9 B 6 C L 5",
                                 "F   Q 7 J P G X", "G   E V Y 3 A N", "V   8 O D H 0 2",
                                 "X   U 4 I S T M"]


def test_digit_cells_and_unused_digrams() -> None:
    """Answer QX17 — SPEC_ADFGVX §9.8, §12.10."""
    assert digit_cells(SQ) == ("AV", "DA", "DF", "DX", "FD", "GG", "VA", "VV", "VX", "XD")
    assert unused_digrams("") == tuple(digram_of_index(d) for d in range(36))
    every = "".join(digram_of_index(d) for d in range(36))
    assert unused_digrams(every) == ()
    assert unused_digrams("AAXXAA") == tuple(digram_of_index(d) for d in range(1, 35))
    assert unused_digrams("DAXADX")[:3] == ("AA", "AD", "AF")  # odd offsets are not digrams
    assert "AX" in unused_digrams("DAXADX")


def test_format_square_marked() -> None:
    """D34, answer QX17 — SPEC_ADFGVX §9.8: `*` digit cell, `?` unused digram, `*?` both,
    field width 3, legend line."""
    lines = format_square_marked(SQ, unused=("AX", "AV"), digit_cells=digit_cells(SQ))
    assert lines[0] == "    A   D   F   G   V   X"
    assert lines[1] == "A   K   Z   W   R   1*? F?"
    assert lines[2] == "D   9*  B   6*  C   L   5*"
    assert lines[-1] == MARK_LEGEND
    assert len(lines) == 8 and all(line == line.rstrip() for line in lines)


def test_digram_index_helpers() -> None:
    """SPEC_ADFGVX §5.3: row label first; d = 6·row + column."""
    assert digram_of_index(11) == "DX" and index_of_digram("GX") == 23
    assert all(index_of_digram(digram_of_index(d)) == d for d in range(36))
    with pytest.raises(ValueError):
        index_of_digram("AB")


def test_transpose_square_is_an_involution() -> None:
    """SPEC_ADFGVX §5.8, §12.10."""
    t = transpose_square(SQ)
    assert t[:6] == "K9QE8U" and transpose_square(t) == SQ and is_square(t)


def test_random_square() -> None:
    """SPEC_ADFGVX §12.10: a permutation; same seed → same result."""
    s = random_square(make_rng(1))
    assert is_square(s) and s == random_square(make_rng(1)) and s != random_square(make_rng(2))
