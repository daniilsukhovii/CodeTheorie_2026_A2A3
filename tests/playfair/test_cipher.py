"""Kernel tests K04-K07: golden vectors and the properties of [M §5] (SPEC §5.4-5.6,
§11.3-11.5)."""

import pytest

from codetheorie.common.alphabet import PLAYFAIR25
from codetheorie.common.rng import make_rng
from codetheorie.playfair.cipher import (
    decrypt_digraph,
    decrypt_text,
    encrypt_digraph,
    encrypt_prepared,
    encrypt_text,
)
from codetheorie.playfair.prepare import prepare_plaintext
from codetheorie.playfair.square import (
    equivalent_keys,
    make_square,
    random_key,
    shift_key,
    transpose_key,
)
from tests.conftest import PALMERSTON as K

pytestmark = pytest.mark.kernel

GOLDEN = [  # docs/PLAYFAIR_MODEL.md §6
    ("LORDGRANVILLESDINNERPARTY", "LORDGRANVILXLESDINNERPARTY", "MTTBBNESWHTLMPTCUSGNBRPSOX"),
    ("WISKUNDEISLEUK", "WISKUNDEISLEUK", "AWTIZGGLWCMPHQ"),
    ("AARDRIJKSKUNDEOOK", "AXARDRIXIKSKUNDEOXOK", "LWPSBTKWKQTIZGGLTYTQ"),
]


@pytest.mark.parametrize(("plain", "prepared", "cipher"), GOLDEN)
def test_golden_encryption(plain: str, prepared: str, cipher: str) -> None:
    """[N] p. 20, [L] slides 17-18 — SPEC §11.3."""
    sq = make_square(K)
    assert encrypt_prepared(sq, prepared) == cipher
    assert encrypt_text(sq, plain) == cipher


@pytest.mark.parametrize(("plain", "prepared", "cipher"), GOLDEN)
def test_golden_decryption(plain: str, prepared: str, cipher: str) -> None:
    """SPEC §5.5, §11.3: decryption keeps the fillers and I for J."""
    assert decrypt_text(make_square(K), cipher) == prepared


@pytest.mark.parametrize(("pair", "enc", "rule"), [
    ("SN", "TR", "row"), ("DK", "KX", "column"), ("ZL", "XE", "rectangle"),
    ("ON", "NR", "row, wraps"), ("LX", "TL", "column, wraps"),
])
def test_single_digraphs(pair: str, enc: str, rule: str) -> None:
    """[N] single-digraph examples and wrap-around — SPEC §5.4-5.5, §11.3."""
    sq = make_square(K)
    assert encrypt_digraph(sq, pair[0], pair[1]) == enc, rule
    assert decrypt_digraph(sq, enc[0], enc[1]) == pair, rule


def test_encrypt_prepared_rejects_invalid_input() -> None:
    """SPEC §4.3: odd length, J, or an equal pair → ValueError."""
    sq = make_square(K)
    for bad in ("ABC", "JA", "AA"):
        with pytest.raises(ValueError):
            encrypt_prepared(sq, bad)
    assert encrypt_prepared(sq, "") == ""


def test_digraph_properties_on_random_squares() -> None:
    """[M §5] — SPEC §11.4: 50 random squares × 600 ordered pairs."""
    rng = make_rng(21)
    for _ in range(50):
        sq = make_square(random_key(rng))
        for a in PLAYFAIR25:
            for b in PLAYFAIR25:
                if a == b:
                    continue
                e = encrypt_digraph(sq, a, b)
                assert len(e) == 2 and e[0] != e[1]
                assert decrypt_digraph(sq, e[0], e[1]) == a + b
                d = decrypt_digraph(sq, a, b)
                assert encrypt_digraph(sq, d[0], d[1]) == a + b
                assert encrypt_digraph(sq, b, a) == e[::-1]


def test_text_round_trips_on_random_squares() -> None:
    """[M §5] — SPEC §11.4: decrypt∘encrypt = id on prepared texts, encrypt∘decrypt = id on
    valid ciphertexts."""
    rng = make_rng(22)
    letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    for _ in range(50):
        sq = make_square(random_key(rng))
        for _ in range(20):
            p = prepare_plaintext("".join(rng.choice(letters)
                                          for _ in range(rng.randrange(401))))
            assert decrypt_text(sq, encrypt_prepared(sq, p)) == p
        for _ in range(20):
            pairs = []
            for _ in range(rng.randrange(1, 101)):
                a, b = rng.sample(PLAYFAIR25, 2)
                pairs.append(a + b)
            c = "".join(pairs)
            assert encrypt_prepared(sq, decrypt_text(sq, c)) == c


def test_equivalent_squares_encrypt_identically(fixture_texts: dict[str, str]) -> None:
    """[M §2] — SPEC §5.6, §11.5: 20 random squares × 25 shifts."""
    rng = make_rng(23)
    texts = [g[1] for g in GOLDEN] + [prepare_plaintext(fixture_texts["en"][:400])]
    for _ in range(20):
        key = random_key(rng)
        reference = [encrypt_prepared(make_square(key), t) for t in texts]
        for s in equivalent_keys(key):
            assert [encrypt_prepared(make_square(s), t) for t in texts] == reference


def test_shifted_square_decrypts_golden_vector() -> None:
    """[S D13] — SPEC §11.5: PALMERSTON shifted one row down."""
    shifted = shift_key(K, 1, 0)
    assert shifted == "VWXYZPALMERSTONBCDFGHIKQU"
    assert decrypt_text(make_square(shifted), GOLDEN[0][2]) == GOLDEN[0][1]


def test_transpose_is_not_equivalent() -> None:
    """[M §2] — SPEC §11.5."""
    assert encrypt_prepared(make_square(transpose_key(K)), GOLDEN[0][1]) != GOLDEN[0][2]
