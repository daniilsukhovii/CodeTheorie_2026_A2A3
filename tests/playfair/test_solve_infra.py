"""solve orchestration with FAKE kernels: outputs, defaults, errors, preflight, D15.

SPEC §8, §10.2, §11.11 (D15), §11.12. Language tables are synthetic uniform CT2 files;
the fakes do not implement Playfair or scoring (tests/fakes.py).
"""

import csv
import json
from pathlib import Path

import pytest

from codetheorie.common.errors import KernelNotImplemented
from codetheorie.common.langdata import LANGUAGES, load_table
from codetheorie.kernels import KERNELS
from codetheorie.playfair import cli
from codetheorie.playfair.attack import SearchParams
from codetheorie.playfair.output import CLEAN_HEADER, RUNS_HEADER
from codetheorie.playfair.solve import (
    RunResult,
    SolveConfig,
    alternatives_of,
    plan_runs,
    preflight,
    solve,
)
from tests import fakes
from tests.ct2_synth import write_uniform_tables

FAST = ["--iterations-per-step", "1", "--t0", "0.46", "--t-step", "0.46"]


@pytest.fixture(scope="session")
def synth_data(tmp_path_factory: pytest.TempPathFactory) -> Path:
    data = tmp_path_factory.mktemp("data")
    write_uniform_tables(data, LANGUAGES, 4)
    return data


@pytest.fixture
def cipher_file(tmp_path: Path) -> Path:
    path = tmp_path / "cipher.txt"
    path.write_text(fakes.FAKE_CIPHERTEXT + "\n")
    return path


@pytest.fixture
def fake_cli(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(cli, "KERNEL_FACTORY", fakes.fake_kernels)
    monkeypatch.setattr(cli, "PREFLIGHT", None)


def run(capsys: pytest.CaptureFixture[str], *argv: str) -> tuple[int, str, str]:
    code = cli.main(list(argv))
    out, err = capsys.readouterr()
    return code, out, err


def _cfg(cipher_file: Path, data: Path, out: Path, **kw: object) -> SolveConfig:
    base: dict[str, object] = dict(
        ciphertext_path=cipher_file, languages=("en", "de"), max_runs=12, threshold=-5.0,
        tie_margin=0.05, seed=1, seed_generated=False, workers=1,
        params=SearchParams(iterations_per_step=1), data_dir=data, out_dir=out)
    base.update(kw)
    return SolveConfig(**base)  # type: ignore[arg-type]


# --------------------------------------------------------------------------- outputs

@pytest.mark.usefixtures("fake_cli")
def test_solve_writes_the_four_files(tmp_path: Path, synth_data: Path, cipher_file: Path,
                                     capsys: pytest.CaptureFixture[str]) -> None:
    """SPEC §10.2; defaults SOLVED_THRESHOLD −11.5 and TIE_MARGIN 0.05 (answer Q01, Q04)."""
    out = tmp_path / "out"
    code, stdout, err = run(capsys, "solve", str(cipher_file), "--data-dir", str(synth_data),
                            "--out", str(out), "--seed", "3", "--workers", "1", *FAST)
    assert code == 0, err
    meta = json.loads((out / "key.json").read_text())
    assert meta["schema"] == "codetheorie.playfair.solve/1"
    assert set(meta) >= {"ciphertext", "variant", "seed", "seed_generated", "parameters",
                         "solved", "language", "key_found", "key_canonical", "square",
                         "keyword", "score", "reencrypt_ok", "languages", "alternatives",
                         "runs", "timing", "environment", "interrupted"}
    assert meta["parameters"]["threshold"] == -11.5
    assert meta["parameters"]["tie_margin"] == 0.05
    assert meta["parameters"]["max_runs"] == 60 and meta["parameters"]["exhaustive"] is False
    assert meta["seed"] == 3 and meta["solved"] is True and meta["language"] == "en"
    assert meta["keyword"]["verdict"] in {"keyword", "possible", "none"}
    assert next(x["language"] for x in meta["languages"]) == "en"
    assert len(meta["languages"]) == 6  # [S D14]: every language has a run
    assert meta["runs"]["stop_round"] == 0 and meta["runs"]["completed"] == 6
    rows = list(csv.reader((out / "runs.csv").open()))
    assert tuple(rows[0]) == RUNS_HEADER and len(rows) == 7
    assert (out / "plaintext_clean.txt").read_text().splitlines()[0] == CLEAN_HEADER
    assert (out / "plaintext.txt").read_text().endswith("\n")
    assert "Seed: 3" in err and "[run 1/60 · round 0]" in err
    assert stdout.splitlines()[0].startswith("Playfair solve: ")
    assert sum(1 for line in stdout.splitlines() if line[:3] in
               {"nl ", "en ", "de ", "fr ", "es ", "it "}) == 6


@pytest.mark.usefixtures("fake_cli")
def test_non_empty_out_needs_force(tmp_path: Path, synth_data: Path, cipher_file: Path,
                                   capsys: pytest.CaptureFixture[str]) -> None:
    """SPEC §10.2: exit 2 unless --force."""
    out = tmp_path / "out"
    out.mkdir()
    (out / "x").write_text("x")
    args = ["solve", str(cipher_file), "--data-dir", str(synth_data), "--out", str(out),
            "--seed", "1", "--workers", "1", *FAST]
    code, _, err = run(capsys, *args)
    assert code == 2 and "not empty" in err
    assert run(capsys, *args, "--force")[0] == 0


@pytest.mark.usefixtures("fake_cli")
def test_not_solved_is_exit_1(tmp_path: Path, synth_data: Path, cipher_file: Path,
                              capsys: pytest.CaptureFixture[str]) -> None:
    code, out, _ = run(capsys, "solve", str(cipher_file), "--data-dir", str(synth_data),
                       "--out", str(tmp_path / "o"), "--threshold", "-1", "--max-runs", "4",
                       "--languages", "en,de", "--workers", "1", "--seed", "1", *FAST)
    assert code == 1 and "NOT SOLVED" in out


@pytest.mark.usefixtures("fake_cli")
def test_generated_seed_is_printed(tmp_path: Path, synth_data: Path, cipher_file: Path,
                                   capsys: pytest.CaptureFixture[str]) -> None:
    """Answer Q13."""
    _, _, err = run(capsys, "solve", str(cipher_file), "--data-dir", str(synth_data),
                    "--out", str(tmp_path / "o"), "--workers", "1", *FAST)
    assert "(generated; pass --seed " in err


# ---------------------------------------------------------------------- input errors

@pytest.mark.usefixtures("fake_cli")
def test_missing_data_is_exit_4(tmp_path: Path, cipher_file: Path,
                                capsys: pytest.CaptureFixture[str]) -> None:
    """LD1, SPEC §10.3."""
    code, _, err = run(capsys, "solve", str(cipher_file), "--data-dir", str(tmp_path / "none"),
                       "--out", str(tmp_path / "o"), "--seed", "1")
    assert code == 4 and "Error: language data not found: " in err


@pytest.mark.usefixtures("fake_cli")
def test_short_ciphertext_is_exit_3(tmp_path: Path, synth_data: Path,
                                    capsys: pytest.CaptureFixture[str]) -> None:
    """D06."""
    short = tmp_path / "short.txt"
    short.write_text("AB" * 10)
    code, _, err = run(capsys, "solve", str(short), "--data-dir", str(synth_data),
                       "--out", str(tmp_path / "o"), "--seed", "1")
    assert code == 3 and err.strip().endswith("ciphertext has 20 letters; solve needs at least 600")


@pytest.mark.usefixtures("fake_cli")
@pytest.mark.parametrize("bad", [["--score-letters", "601"], ["--t0", "0"],
                                 ["--tie-margin", "-1"], ["--iterations-per-step", "0"]])
def test_bad_parameters_are_exit_2(tmp_path: Path, synth_data: Path, cipher_file: Path,
                                   capsys: pytest.CaptureFixture[str], bad: list[str]) -> None:
    code, _, _ = run(capsys, "solve", str(cipher_file), "--data-dir", str(synth_data),
                     "--out", str(tmp_path / "o"), "--seed", "1", *bad)
    assert code == 2


# ------------------------------------------------------------------------- preflight

def test_preflight_all_stubs_names_k01(synth_data: Path) -> None:
    """SPEC §8.7, §11.12 (fakes, so the test holds after the kernels are written, D10)."""
    table = load_table(synth_data, "en", 4)
    funcs = {ref.function: fakes.stub(ref.function) for ref in KERNELS}
    with pytest.raises(KernelNotImplemented) as info:
        preflight(table, funcs)  # type: ignore[arg-type]
    assert info.value.kernel_id == "K01" and info.value.exit_code == 5
    assert str(info.value) == ("student kernel 'square_from_keyword' (K01, "
                               "codetheorie/playfair/square.py) is not implemented yet")


def test_preflight_reports_first_missing_in_order(synth_data: Path) -> None:
    table = load_table(synth_data, "en", 4)
    funcs = {ref.function: (fakes.stub(ref.function) if ref.id >= "K08" else
                            (lambda *a, **k: None)) for ref in KERNELS}
    with pytest.raises(KernelNotImplemented) as info:
        preflight(table, funcs)  # type: ignore[arg-type]
    assert info.value.kernel_id == "K08"
    funcs = {ref.function: (lambda *a, **k: None) for ref in KERNELS}
    preflight(table, funcs)  # type: ignore[arg-type]  # nothing missing → no error


# ----------------------------------------------------------------- plan, determinism

def test_plan_default_and_exhaustive(tmp_path: Path, synth_data: Path, cipher_file: Path) -> None:
    """SPEC §8.2: index = round·L + j; seeds independent of the mode."""
    cfg = _cfg(cipher_file, synth_data, tmp_path, languages=LANGUAGES, max_runs=60)
    tasks = plan_runs(cfg, "AB" * 300)
    assert len(tasks) == 80 and tasks[-1].round == 13 and tasks[-1].group == "en"
    assert [t.index for t in tasks] == list(range(60))
    ex = plan_runs(_cfg(cipher_file, synth_data, tmp_path, languages=LANGUAGES, max_runs=60,
                        exhaustive=True), "AB" * 300)
    assert len(ex) == 480
    assert {(t.group, t.round): t.payload.seed for t in tasks} == {
        (t.group, t.round): t.payload.seed for t in ex if t.index < 80}


@pytest.mark.parametrize("exhaustive", [False, True])
def test_solve_independent_of_workers(tmp_path: Path, synth_data: Path, cipher_file: Path,
                                      exhaustive: bool) -> None:
    """SPEC §8.4 (answer Q03): identical runs for workers 1 and 3, in both modes."""
    def key(workers: int) -> list[tuple[int, str, float, bool]]:
        cfg = _cfg(cipher_file, synth_data, tmp_path / str(workers), workers=workers,
                   threshold=-9.31, max_runs=10, exhaustive=exhaustive)
        res = solve(cfg, fakes.fake_kernels(), run_preflight=None)
        return [(r.index, r.key, r.full_avg, r.solved) for r in res.runs]

    assert key(1) == key(3)


def test_exhaustive_stops_solved_language(tmp_path: Path, synth_data: Path,
                                          cipher_file: Path) -> None:
    """Answer Q03: en (scores ≈ −9.3) is solved at once; de (≈ −9.8) never at −9.5."""
    cfg = _cfg(cipher_file, synth_data, tmp_path, threshold=-9.5, max_runs=9, exhaustive=True)
    res = solve(cfg, fakes.fake_kernels(), run_preflight=None)
    en = [r for r in res.runs if r.language == "en"]
    de = [r for r in res.runs if r.language == "de"]
    assert len(en) == 1 and en[0].solved and len(de) == 8
    assert len(res.runs) == 9 and res.stop_round is None


# ------------------------------------------------------------------------------- D15

def _run(index: int, key: str, avg: float, lang: str = "en") -> RunResult:
    return RunResult(index, 0, lang, index, 0, key, key, -1.0, avg * 10, avg, 10, True, 1, 1,
                     0.1, key)


def test_alternatives_rule() -> None:
    """[S D15], answer Q04: within margin, deduplicated, sorted alphabetically."""
    runs = [_run(0, "C" * 25, -9.30), _run(1, "A" * 25, -9.33, "de"), _run(2, "B" * 25, -9.34),
            _run(3, "C" * 25, -9.31), _run(4, "D" * 25, -9.40)]
    alts = alternatives_of(runs, runs[0], 0.05)
    assert [r.key_canonical[0] for r in alts] == ["A", "B", "C"]
    assert alts[2].index == 0  # best run per canonical key
    assert alternatives_of(runs[:1], runs[0], 0.05) == []


def test_d15_solve_lists_alternatives(tmp_path: Path, synth_data: Path, cipher_file: Path) -> None:
    """[S D15] — runs ending in 3 non-equivalent keys within the margin: alternatives
    listed alphabetically (fake kernels, SPEC §11.11)."""
    cfg = _cfg(cipher_file, synth_data, tmp_path, languages=("en",), max_runs=12)
    res = solve(cfg, fakes.fake_kernels(), run_preflight=None)
    keys = [r.key_canonical for r in res.alternatives]
    assert len(keys) == 3 and keys == sorted(keys)
    assert all(r.full_avg >= res.best.full_avg - 0.05 for r in res.alternatives)


# ------------------------------------------------------------- --filler (change 02b)

@pytest.mark.usefixtures("fake_cli")
@pytest.mark.parametrize(("flag", "letter"), [((), "X"), (("--filler", "q"), "Q")])
def test_solve_filler_in_outputs(tmp_path: Path, synth_data: Path, cipher_file: Path,
                                 capsys: pytest.CaptureFixture[str], flag: tuple[str, ...],
                                 letter: str) -> None:
    """SPEC §10.2.1, §10.2.3, §10.2.5 (change 02b): the filler reaches K20, key.json
    (parameters.filler), the plaintext_clean.txt header and the summary; default X."""
    from codetheorie.playfair.output import clean_header

    out = tmp_path / "out"
    code, stdout, err = run(capsys, "solve", str(cipher_file), "--data-dir", str(synth_data),
                            "--out", str(out), "--seed", "3", "--workers", "1", *FAST, *flag)
    assert code == 0, err
    meta = json.loads((out / "key.json").read_text())
    assert meta["parameters"]["filler"] == letter
    lines = (out / "plaintext_clean.txt").read_text().splitlines()
    assert lines[0] == clean_header(letter) and f"filler {letter}" in lines[0]
    assert lines[1].endswith(f"<{letter}>")  # the fake K20 received the filler
    summary = [x for x in stdout.splitlines() if x.startswith("Clean plaintext")]
    assert summary == [f"Clean plaintext (heuristic, filler {letter}): {lines[1]}"]


def test_clean_header_default_is_x() -> None:
    """SPEC §10.2.3 (change 02b): CLEAN_HEADER is the header for the default filler X."""
    from codetheorie.playfair.output import clean_header

    assert clean_header("X") == CLEAN_HEADER
    assert CLEAN_HEADER.startswith("# HEURISTIC clean-up (SPEC 5.10, filler X): X between")


def test_filler_validated_in_config(tmp_path: Path, synth_data: Path,
                                    cipher_file: Path) -> None:
    """SPEC §8.1 step 3 (change 02b): an invalid SolveConfig.filler is a usage error."""
    from codetheorie.common.errors import UsageError

    for bad in ("J", "q", "XY", ""):
        with pytest.raises(UsageError, match="--filler must be one letter A-Z except J"):
            solve(_cfg(cipher_file, synth_data, tmp_path / "o", filler=bad),
                  fakes.fake_kernels(), run_preflight=None)
