"""Kernel tests K03, K20 (SPEC §5.3, §5.10, §11.2)."""

import pytest

from codetheorie.common.alphabet import AZ
from codetheorie.common.rng import make_rng
from codetheorie.playfair.prepare import clean_plaintext, prepare_plaintext

pytestmark = pytest.mark.kernel


@pytest.mark.parametrize(("plain", "prepared"), [
    ("LORDGRANVILLESDINNERPARTY", "LORDGRANVILXLESDINNERPARTY"),
    ("WISKUNDEISLEUK", "WISKUNDEISLEUK"),
    ("AARDRIJKSKUNDEOOK", "AXARDRIXIKSKUNDEOXOK"),
])
def test_golden_preparation(plain: str, prepared: str) -> None:
    """Golden vectors [M §6]; SPEC §5.3, §11.2."""
    assert prepare_plaintext(plain) == prepared


@pytest.mark.parametrize(("plain", "prepared", "case"), [
    ("BALLOON", "BALXLOON", "D1"),
    ("TAXXI", "TAXQXI", "D2"),
    ("BOX", "BOXQ", "D3"),
    ("JIJ", "IXIXIX", "D4"),
    ("", "", "D6"),
])
def test_trap_preparation(plain: str, prepared: str, case: str) -> None:
    """[S D1] [S D2] [S D3] [S D4] [S D6] — expected values derived from ASSUMPTIONS D;
    SPEC §5.3, §11.2."""
    assert prepare_plaintext(plain) == prepared, case


def _is_valid_preparation(source: str, out: str) -> bool:
    """Validator for the §5.3 invariants (not an implementation): `source` with J→I is a
    subsequence of `out`, and every extra letter is a filler X, or Q right after an X."""
    src = source.replace("J", "I")
    k = 0
    for i, c in enumerate(out):
        if k < len(src) and c == src[k]:
            k += 1
        elif c == "X" or (c == "Q" and i > 0 and out[i - 1] == "X"):
            continue
        else:
            return False
    return k == len(src)


def test_preparation_invariants() -> None:
    """SPEC §5.3, §11.2: 500 random seeded A–Z strings."""
    rng = make_rng(7)
    alphabet = AZ + "XXJJ"  # more X and J to hit the traps
    for _ in range(500):
        s = "".join(rng.choice(alphabet) for _ in range(rng.randrange(60)))
        out = prepare_plaintext(s)
        assert len(out) % 2 == 0 and "J" not in out, s
        assert all(out[i] != out[i + 1] for i in range(0, len(out), 2)), (s, out)
        assert _is_valid_preparation(s, out), (s, out)


@pytest.mark.parametrize(("prepared", "clean"), [
    ("LORDGRANVILXLESDINNERPARTY", "LORDGRANVILLESDINNERPARTY"),
    ("AXARDRIXIKSKUNDEOXOK", "AARDRIIKSKUNDEOOK"),
    ("BALXLOON", "BALLOON"),
    ("CATX", "CAT"),
    ("TAXQXI", "TAXQXI"),
])
def test_clean_plaintext(prepared: str, clean: str) -> None:
    """[S B5], answer Q08 (no J restored, no Q removed); SPEC §5.10."""
    assert clean_plaintext(prepared) == clean
