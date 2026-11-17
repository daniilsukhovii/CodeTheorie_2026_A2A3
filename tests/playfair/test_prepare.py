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


# ------------------------------------------------------------- filler parameter (02b)

def _alternative(filler: str) -> str:
    """The alternative filler G of SPEC §5.3 (change 02b): Q if F = X, else X."""
    return "Q" if filler == "X" else "X"


@pytest.mark.parametrize(("plain", "prepared", "cipher"), [
    ("BALLOON", "BALQLOON", "CPMKMTNR"),
    ("TAQQI", "TAQXQI", "SLKYUK"),
    ("BOQ", "BOQX", "FRKY"),
    ("CAT", "CATQ", "ISOK"),
    ("LORDGRANVILLESDINNERPARTY", "LORDGRANVILQLESDINNERPARTY", "MTTBBNESWHMKMPTCUSGNBRPSOX"),
])
def test_preparation_with_filler_q(plain: str, prepared: str, cipher: str) -> None:
    """SPEC §5.3/§5.10 (change 02b): filler Q, alternative X; ciphertexts with the course
    square PALMERSTON (DECISIONS S03; values supplied by the student)."""
    from codetheorie.playfair.cipher import encrypt_prepared
    from codetheorie.playfair.square import make_square

    out = prepare_plaintext(plain, "Q")
    assert out == prepared
    assert encrypt_prepared(make_square("PALMERSTONBCDFGHIKQUVWXYZ"), out) == cipher


@pytest.mark.parametrize(("prepared", "clean"), [
    ("BALQLOON", "BALLOON"),
    ("CATQ", "CAT"),
    ("TAQXQI", "TAQXQI"),  # the alternative filler X is never removed
    ("LORDGRANVILQLESDINNERPARTY", "LORDGRANVILLESDINNERPARTY"),
])
def test_clean_plaintext_with_filler_q(prepared: str, clean: str) -> None:
    """SPEC §5.3/§5.10 (change 02b): rules 1 and 2 with F = Q; answer Q08 (the
    alternative filler is kept)."""
    assert clean_plaintext(prepared, "Q") == clean


def _is_valid_preparation_with(source: str, out: str, filler: str) -> bool:
    """Validator for the §5.3 invariants with filler F (not an implementation): `source`
    with J→I is a subsequence of `out`, and every extra letter is F, or G right after F."""
    alt = _alternative(filler)
    src = source.replace("J", "I")
    k = 0
    for i, c in enumerate(out):
        if k < len(src) and c == src[k]:
            k += 1
        elif c == filler or (c == alt and i > 0 and out[i - 1] == filler):
            continue
        else:
            return False
    return k == len(src)


@pytest.mark.parametrize("filler", ["X", "Q"])
def test_preparation_invariants_with_filler(filler: str) -> None:
    """SPEC §5.3/§5.10 (change 02b): 500 random seeded strings per filler F ∈ {X, Q}:
    the §5.3 invariants with F; clean(prepare(s, F), F) = s (J → I) whenever s contains
    neither F nor the alternative filler; no argument means F = X."""
    alt = _alternative(filler)
    rng = make_rng(2026 if filler == "X" else 2027)
    alphabet = AZ + "XXQQJJ"  # more X, Q and J to hit the traps
    for _ in range(500):
        s = "".join(rng.choice(alphabet) for _ in range(rng.randrange(60)))
        out = prepare_plaintext(s, filler)
        assert len(out) % 2 == 0 and "J" not in out, s
        assert all(out[i] != out[i + 1] for i in range(0, len(out), 2)), (s, out)
        assert _is_valid_preparation_with(s, out, filler), (s, out)
        if filler == "X":
            assert prepare_plaintext(s) == out, s
            assert clean_plaintext(out) == clean_plaintext(out, "X"), s
        # round trip on s without F and G (so every one of the 500 cases is used)
        t = s.replace(filler, "").replace(alt, "")
        assert clean_plaintext(prepare_plaintext(t, filler), filler) == t.replace("J", "I"), t
