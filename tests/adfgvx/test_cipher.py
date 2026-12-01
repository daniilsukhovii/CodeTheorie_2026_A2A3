"""The cipher: properties of docs/ADFGVX_MODEL.md §5 (kernel) and plaintext normalisation
(infra). SPEC_ADFGVX §5.7-5.8, §10.1, §12.3, §12.10.

The encryption used here is the student's own (K25 + K23 through the pipelines).
"""

from collections import Counter

import pytest

from src.adfgvx.cipher import decrypt_text, encrypt_text, normalise_plaintext
from src.adfgvx.config import SYMBOLS
from src.adfgvx.kernels import AdfgvxKernels
from src.adfgvx.keys import equivalent_positions
from src.adfgvx.square import polybius_encode, random_square, transpose_square
from src.common.errors import InputError
from src.common.order_search import random_positions
from src.common.rng import derive_seed, make_rng
from tests.adfgvx.conftest import DEUTSCH, SQ


@pytest.fixture(scope="module")
def kernels() -> AdfgvxKernels:
    return AdfgvxKernels.default()


@pytest.mark.kernel
def test_golden_full_vector(kernels: AdfgvxKernels) -> None:
    """SPEC_ADFGVX §5.7, §12.3; [N] Ex. 1.8 with the corrected GDFA (docs/ADFGVX_MODEL.md §6)."""
    c = encrypt_text("PRODUCTCIPHERS", SQ, DEUTSCH, kernels)
    assert c == "DXGXFFDGGXGGVVVGVGFGGDFAAAXA"
    assert decrypt_text(c, SQ, DEUTSCH, kernels) == "PRODUCTCIPHERS"


@pytest.mark.kernel
def test_decrypt_inverts_encrypt(kernels: AdfgvxKernels) -> None:
    """SPEC_ADFGVX §5.7, §12.3: 200 random keys and texts, L = 1..10; length 2·|t|, the
    same letter counts as K25(t)."""
    rng = make_rng(derive_seed(2026, "adfgvx-test", "cipher"))
    for k in range(200):
        s = random_square(rng)
        p = random_positions(rng, k % 10 + 1)
        t = "".join(rng.choice(SYMBOLS) for _ in range(rng.randint(0, 120)))
        c = encrypt_text(t, s, p, kernels)
        assert len(c) == 2 * len(t)
        assert Counter(c) == Counter(polybius_encode(t, s))
        assert decrypt_text(c, s, p, kernels) == t


@pytest.mark.kernel
def test_even_length_equivalent_key(kernels: AdfgvxKernels) -> None:
    """SPEC_ADFGVX §5.8, §12.3; docs/ADFGVX_MODEL.md §5: (s, p) and (sᵀ, p′) encrypt alike
    for even L."""
    rng = make_rng(derive_seed(2026, "adfgvx-test", "equivalent"))
    for k in range(50):
        s = random_square(rng)
        p = random_positions(rng, (2, 4, 6, 8, 10)[k % 5])
        t = "".join(rng.choice(SYMBOLS) for _ in range(rng.randint(0, 60)))
        assert (encrypt_text(t, s, p, kernels)
                == encrypt_text(t, transpose_square(s), equivalent_positions(p), kernels))


@pytest.mark.kernel
def test_odd_length_has_no_such_equivalence(kernels: AdfgvxKernels) -> None:
    """SPEC_ADFGVX §5.8, §12.3: for L = 5 at least one of 50 random keys differs (the
    swapped order uses the first four columns pairwise)."""
    rng = make_rng(derive_seed(2026, "adfgvx-test", "odd"))
    differs = 0
    for _ in range(50):
        s = random_square(rng)
        p = random_positions(rng, 5)
        q = (p[1], p[0], p[3], p[2], p[4])
        t = "".join(rng.choice(SYMBOLS) for _ in range(30))
        differs += encrypt_text(t, s, p, kernels) != encrypt_text(t, transpose_square(s), q,
                                                                   kernels)
    assert differs >= 1


# ----------------------------------------------------------------- infrastructure

def test_plaintext_examples() -> None:
    """[S XD1], [S XD4] — SPEC_ADFGVX §10.1."""
    assert normalise_plaintext("ATTACK AT 1200").text == "ATTACKAT1200"
    n = normalise_plaintext("Product ciphers!")
    assert (n.text, n.removed_whitespace, n.removed_punctuation, n.lowercased) == (
        "PRODUCTCIPHERS", 1, 1, 13)
    assert normalise_plaintext("").text == ""


def test_punctuation_is_removed_silently() -> None:
    """Answer QX09 — SPEC_ADFGVX §10.1, §12.10: every P* subtype of the student's list."""
    punctuation = ".,!?'\":;@#%&*/\\-()_"
    n = normalise_plaintext(f"A{punctuation}B\t\nc9")
    assert n.text == "ABC9" and n.removed_punctuation == len(punctuation)


@pytest.mark.parametrize("char", ["+", "<", "=", ">", "|", "~", "$", "€", "^", "`", "°", "é",
                                  "٣"])
def test_other_characters_are_errors(char: str) -> None:
    """Answer QX09 — SPEC_ADFGVX §10.1 step 4, §12.10: S*, accents, other digits → exit 3."""
    with pytest.raises(InputError) as info:
        normalise_plaintext(f"AB {char}")
    assert str(info.value) == ("plaintext may contain only letters A-Z, digits 0-9, "
                               f"whitespace and punctuation; found '{char}' at position 4")
