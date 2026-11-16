"""Synthetic end-to-end solves (SPEC §11.10, [S D14]).

The ciphertexts are made with the student's OWN encryption (K03 + K06) of the fixture
texts under a seeded random square, after the golden tests of §11.3 pass (CLAUDE.md).
The Opgave 2 ciphertext is never attacked.
"""

import csv
import json
from pathlib import Path

import pytest

from codetheorie.common.langdata import LANGUAGES
from codetheorie.common.rng import derive_seed, make_rng
from codetheorie.playfair import cli
from codetheorie.playfair.attack import SearchParams
from codetheorie.playfair.cipher import decrypt_text, encrypt_prepared
from codetheorie.playfair.kernels import PlayfairKernels
from codetheorie.playfair.prepare import prepare_plaintext
from codetheorie.playfair.solve import RunPayload, run_one
from codetheorie.playfair.square import canonical_key, make_square, random_key
from tests import fakes

pytestmark = [pytest.mark.kernel, pytest.mark.slow, pytest.mark.data]


def synthetic(lang: str, text: str) -> tuple[str, str, str]:
    """(key, prepared plaintext, ciphertext) for one language."""
    key = random_key(make_rng(derive_seed(2026, "fixture", lang)))
    prepared = prepare_plaintext(text[:3400])
    return key, prepared, encrypt_prepared(make_square(key), prepared)


@pytest.mark.parametrize("lang", LANGUAGES)
def test_synthetic_solve_per_language(lang: str, data_dir: Path,
                                      fixture_texts: dict[str, str]) -> None:
    """SPEC §11.10: one run with default parameters, up to 3 restarts (seeds 0, 1, 2)."""
    key, prepared, cipher = synthetic(lang, fixture_texts[lang])
    kernels = PlayfairKernels.default()
    for seed in (0, 1, 2):
        payload = RunPayload(lang, seed, seed, cipher, SearchParams(), data_dir)
        r = run_one(payload, index=seed, round=seed, kernels=kernels, threshold=-11.5)
        plain = decrypt_text(make_square(r.key), cipher)
        same = sum(a == b for a, b in zip(plain, prepared, strict=True)) / len(prepared)
        if canonical_key(r.key) == canonical_key(key) or same >= 0.99:
            return
    pytest.fail(f"{lang}: not solved in 3 restarts (last match {same:.1%})")


def test_cli_solve_synthetic_english(tmp_path: Path, data_dir: Path,
                                     fixture_texts: dict[str, str],
                                     capsys: pytest.CaptureFixture[str]) -> None:
    """[S D14] — SPEC §11.10: all six languages, default threshold −11.5 (answer Q01)."""
    _, _, cipher = synthetic("en", fixture_texts["en"])
    path = tmp_path / "synthetic_en.txt"
    path.write_text(cipher + "\n")
    out = tmp_path / "out"
    code = cli.main(["solve", str(path), "--seed", "1", "--data-dir", str(data_dir),
                     "--out", str(out), "-q"])
    stdout, err = capsys.readouterr()
    fakes.reraise_stub_exit(code, err)
    assert code == 0
    meta = json.loads((out / "key.json").read_text())
    assert meta["language"] == "en" and meta["reencrypt_ok"] is True
    assert next(x["language"] for x in meta["languages"]) == "en"
    assert len(meta["languages"]) == 6
    assert next(iter(csv.reader((out / "runs.csv").open())))[0] == "index"
    assert (out / "plaintext.txt").read_text().strip()
    assert (out / "plaintext_clean.txt").read_text().startswith("# HEURISTIC")
    rows = [line for line in stdout.splitlines() if line[:3] in {f"{c} " for c in LANGUAGES}]
    assert len(rows) == 6
