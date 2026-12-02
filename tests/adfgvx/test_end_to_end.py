"""Synthetic phase-1 and end-to-end solves (kernel, slow): SPEC_ADFGVX §12.7, §12.9 XD14,
XD15a.

The ciphertexts are made with the student's OWN encryption (K25 + K23) of the fixture texts
under seeded random keys, after the golden tests pass (CLAUDE.md). The Opgave 3 ciphertext
is never attacked.
"""

import csv
import json
import os
from pathlib import Path

import pytest

from src.adfgvx import cli
from src.adfgvx.cipher import encrypt_text
from src.adfgvx.kernels import AdfgvxKernels
from src.adfgvx.keys import equivalent_positions
from src.adfgvx.phase1 import Phase1Params
from src.adfgvx.phase2 import Phase2Params
from src.adfgvx.solve import SolveConfig, run_phase1
from src.adfgvx.square import digram_of_index, transpose_square
from src.common.errors import CodetheorieError
from src.common.langdata import LANGUAGES
from src.common.progress import Progress
from src.common.transposition import Positions
from tests import fakes as shared_fakes
from tests.adfgvx.conftest import raise_if_stub, synthetic_key

pytest.importorskip("numpy")  # answer QX06: solve with the real kernels needs numpy

pytestmark = [pytest.mark.kernel, pytest.mark.slow]
WORKERS = os.process_cpu_count() or 1


def message(length: int, plaintexts: dict[str, str]) -> tuple[str, str, Positions, str]:
    """(plaintext, square, order, ciphertext) of the synthetic message with key length L:
    language LANGUAGES[(L − 1) mod 6], key seeded by L (SPEC_ADFGVX §12.7)."""
    plain = plaintexts[LANGUAGES[(length - 1) % 6]]
    square, order = synthetic_key("e2e", length, length=length)
    return plain, square, order, encrypt_text(plain, square, order, AdfgvxKernels.default())


def solve_cli(tmp_path: Path, cipher: str, data_dir: Path, *flags: str) -> tuple[int, Path]:
    tmp_path.mkdir(parents=True, exist_ok=True)
    path = tmp_path / "cipher.txt"
    path.write_text(cipher)
    out = tmp_path / "out"
    code = cli.main(["solve", str(path), "--seed", "1", "--data-dir", str(data_dir), "--out",
                     str(out), "-q", *flags])
    return code, out


@pytest.mark.parametrize("length", range(1, 11))
def test_phase1_finds_the_key_length(length: int, fixture_plaintexts: dict[str, str],
                                     tmp_path: Path) -> None:
    """SPEC_ADFGVX §7.4-7.5, §12.7; docs/ADFGVX_MODEL.md §8: default parameters; the top
    key length is L and its best score reaches the score of the true order."""
    kernels = AdfgvxKernels.default()
    _, _, order, cipher = message(length, fixture_plaintexts)
    cfg = SolveConfig(ciphertext_path=tmp_path, languages=LANGUAGES, phase1=Phase1Params(),
                      candidates=2, phase2=Phase2Params(), max_runs=60, threshold=-10.5,
                      seed=1, seed_generated=False, workers=WORKERS, data_dir=tmp_path,
                      out_dir=tmp_path)
    try:
        outcome = run_phase1(cfg, cipher, kernels, Progress(quiet=True))
    except CodetheorieError as exc:
        raise_if_stub(str(exc))
        raise
    top = outcome.key_lengths[0]
    assert top.key_length == length and top.best is not None
    true = kernels.transposition_score(cipher, order, 1.0)
    assert top.best.score >= true - 1e-12


@pytest.mark.data
@pytest.mark.parametrize("length", range(1, 11))
def test_end_to_end(length: int, fixture_plaintexts: dict[str, str], data_dir: Path,
                    tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """[S XB7 (a)], [S XD15] — SPEC_ADFGVX §12.7: all six languages, --seed 1, defaults;
    the plaintext equals the true one or is rotated by one symbol (the key may be (s, p) or
    (sᵀ, p′) for even L; only the plaintext is compared)."""
    plain, _, _, cipher = message(length, fixture_plaintexts)
    code, out = solve_cli(tmp_path, cipher, data_dir, "--workers", str(WORKERS))
    err = capsys.readouterr().err
    shared_fakes.reraise_stub_exit(code, err)
    assert code == 0, err  # before reading out/: a failed solve writes no result files
    found = (out / "plaintext.txt").read_text().strip()
    assert found in {plain, plain[1:] + plain[0], plain[-1] + plain[:-1]}


@pytest.mark.data
def test_results_do_not_depend_on_workers(fixture_plaintexts: dict[str, str], data_dir: Path,
                                          tmp_path: Path,
                                          capsys: pytest.CaptureFixture[str]) -> None:
    """Clarification C3 — SPEC_ADFGVX §12.7, §13.2: phase1.csv and runs.csv (without the
    seconds column) are identical for --workers 1 and 3 (L = 6, en,de, --max-runs 4)."""
    _, _, _, cipher = message(6, fixture_plaintexts)
    tables = []
    for workers in (1, 3):
        code, out = solve_cli(tmp_path / f"w{workers}", cipher, data_dir, "--workers",
                                 str(workers), "--languages", "en,de", "--max-runs", "4")
        err = capsys.readouterr().err
        shared_fakes.reraise_stub_exit(code, err)
        assert code in (0, 1), err  # 1 = not solved (Italian text, en,de only); files are written
        files = []
        for name in ("phase1.csv", "runs.csv"):
            rows = list(csv.reader((out / name).open()))
            drop = rows[0].index("seconds")
            files.append([r[:drop] + r[drop + 1:] for r in rows])
        tables.append(files)
    assert tables[0] == tables[1]


@pytest.mark.data
def test_solve_display_and_files(fixture_plaintexts: dict[str, str], data_dir: Path,
                                 tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """[S XD14], answers QX05, QX17 — SPEC_ADFGVX §11.2, §12.9: the en message with L = 8."""
    plain = fixture_plaintexts["en"]
    square, order = synthetic_key("xd14", 8, length=8)
    cipher = encrypt_text(plain, square, order, AdfgvxKernels.default())
    path = tmp_path / "cipher.txt"
    path.write_text(cipher)
    out = tmp_path / "out"
    code = cli.main(["solve", str(path), "--seed", "1", "--data-dir", str(data_dir), "--out",
                     str(out), "--workers", str(WORKERS)])
    stdout, err = capsys.readouterr()
    shared_fakes.reraise_stub_exit(code, err)
    assert code == 0
    lines = stdout.splitlines()
    assert sum(1 for line in lines if line[:3] in {f"{c} " for c in LANGUAGES}) == 6
    assert any(line.startswith("Transposition key: L = 8, positions ") and "keyword (A, B, C"
               in line for line in lines)
    assert lines[lines.index("Square:") + 1] == "    A   D   F   G   V   X"
    assert f"Plaintext (as decrypted): {plain}" in lines
    meta = json.loads((out / "key.json").read_text())
    assert meta["reencrypt_ok"] is True and meta["language"] == "en"
    runs = list(csv.DictReader((out / "runs.csv").open()))
    best = [r for r in runs if r["language"] == "en" and r["key"] == meta["square"]["key"]]
    assert best  # square.key equals the key of the best run, unchanged (answer QX17)
    assert (out / "plaintext.txt").read_text().strip() == plain
    assert not (out / "plaintext_words.txt").exists()


@pytest.mark.data
def test_even_key_length(fixture_plaintexts: dict[str, str], data_dir: Path, tmp_path: Path,
                         capsys: pytest.CaptureFixture[str]) -> None:
    """[S XD15] (XD15a), [S XB7 (a)] — SPEC_ADFGVX §5.8, §12.9: L = 6; the plaintext is the
    true one; the key is (s, p) or (sᵀ, p′)."""
    plain = fixture_plaintexts["fr"]
    square, order = synthetic_key("xd15", 6, length=6)
    cipher = encrypt_text(plain, square, order, AdfgvxKernels.default())
    code, out = solve_cli(tmp_path, cipher, data_dir, "--workers", str(WORKERS))
    shared_fakes.reraise_stub_exit(code, capsys.readouterr().err)
    assert code == 0
    assert (out / "plaintext.txt").read_text().strip() == plain
    meta = json.loads((out / "key.json").read_text())
    found = tuple(meta["transposition"]["positions"])
    assert found in {order, equivalent_positions(order)}
    unused = set(meta["square"]["unused_digrams"])
    expected = square if found == order else transpose_square(square)
    # squares are compared only on the digrams that occur (and not on digits, §8.1)
    assert all(meta["square"]["key"][d] == expected[d] or digram_of_index(d) in unused
               or expected[d].isdigit() for d in range(36))
