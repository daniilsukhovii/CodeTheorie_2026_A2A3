"""Shared fixtures and skip logic (SPEC.md §11).

Markers (registered in pyproject.toml, --strict-markers):
  kernel - needs a student kernel; ``pytest -m "not kernel"`` is green before any exists;
  slow   - runs an annealing search;
  data   - needs data/ct2 (skipped when absent: run src/scripts/fetch_language_data.py).
"""

from pathlib import Path

import pytest

from src.common.langdata import LANGUAGES, ct2_path

REPO = Path(__file__).resolve().parents[1]
DATA_DIR = REPO / "data"
FIXTURES = REPO / "tests" / "fixtures"
OPGAVE2 = REPO / "assignment" / "02-OPGAVE-playfair.txt"
PALMERSTON = "PALMERSTONBCDFGHIKQUVWXYZ"


def data_available() -> bool:
    return all(ct2_path(DATA_DIR, lang, n).is_file() for lang in LANGUAGES for n in (1, 4))


def pytest_collection_modifyitems(config: pytest.Config, items: list[pytest.Item]) -> None:
    if data_available():
        return
    skip = pytest.mark.skip(reason="run src/scripts/fetch_language_data.py")
    for item in items:
        if "data" in item.keywords:
            item.add_marker(skip)


@pytest.fixture(scope="session")
def data_dir() -> Path:
    return DATA_DIR


@pytest.fixture(scope="session")
def fixture_texts() -> dict[str, str]:
    """The six 4 000-letter fixture texts (tests/fixtures/SOURCES.md)."""
    return {lang: (FIXTURES / f"text_{lang}.txt").read_text(encoding="utf-8").strip()
            for lang in LANGUAGES}
