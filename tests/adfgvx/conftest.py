"""Shared constants and helpers of the ADFGVX tests (SPEC_ADFGVX.md §12).

Markers as tests/conftest.py: ``kernel``, ``slow``, ``data``. Synthetic keys:
``random_square(make_rng(derive_seed(2026, "adfgvx-fixture", tag)))`` and
``random_positions(..., L)``. Fixture plaintexts: the first 1 733 letters of
``tests/fixtures/text_<lang>.txt`` (the Opgave 3 length, docs/ADFGVX_MODEL.md §7).
"""

import re
from pathlib import Path

import pytest

from src.adfgvx.square import random_square
from src.common.errors import KernelNotImplemented
from src.common.langdata import LANGUAGES
from src.common.order_search import random_positions
from src.common.rng import derive_seed, make_rng
from src.common.transposition import Positions
from tests.ct2_synth import write_uniform_tables

REPO = Path(__file__).resolve().parents[2]
OPGAVE3 = REPO / "assignment" / "03-OPGAVE-adfgvx.txt"
SQ = "KZWR1F9B6CL5Q7JPGXEVY3AN8ODH02U4ISTM"  # [N] Ex. 1.8, docs/ADFGVX_MODEL.md §2
DEUTSCH = (2, 3, 7, 6, 5, 1, 4)
FIXTURE_SYMBOLS = 1733


def synthetic_key(*tag: str | int, length: int) -> tuple[str, Positions]:
    """(square, order) for a synthetic message, seeded by ``tag``."""
    rng = make_rng(derive_seed(2026, "adfgvx-fixture", *tag))
    return random_square(rng), random_positions(rng, length)


def digits_plaintext(fixture_texts: dict[str, str]) -> str:
    """The en fixture with ``1200`` at 500 and ``2026`` at 1 200: 1 733 symbols, n = 28
    different symbols (24 letters + 0 1 2 6), so n > 26 (SPEC_ADFGVX §12.6). Used by
    test_phase2.py and test_end_to_end.py."""
    base = fixture_texts["en"][:1725]
    return base[:500] + "1200" + base[500:1196] + "2026" + base[1196:]


def raise_if_stub(message: str) -> None:
    """A run that failed because a kernel is a stub -> NotImplementedError, so that
    ``pytest -m kernel`` fails only with NotImplementedError while kernels are missing."""
    m = re.search(r"student kernel '(\w+)'", message)
    if m:
        raise NotImplementedError("student kernel: " + m.group(1))


def unstub(exc: KernelNotImplemented) -> NotImplementedError:
    return NotImplementedError("student kernel: " + exc.name)


@pytest.fixture(scope="session")
def synth_data(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """Uniform synthetic 1-gram and 4-gram CT2 tables for all languages (test data only)."""
    data = tmp_path_factory.mktemp("adfgvx-data")
    write_uniform_tables(data, LANGUAGES, 4)
    write_uniform_tables(data, LANGUAGES, 1)
    return data


@pytest.fixture(scope="session")
def fixture_plaintexts(fixture_texts: dict[str, str]) -> dict[str, str]:
    return {lang: text[:FIXTURE_SYMBOLS] for lang, text in fixture_texts.items()}
