"""solve orchestration with FAKE kernels: plans, seeds, selection, outputs, errors.

SPEC_ADFGVX §7.4-7.5, §9, §11.2, §12.9 (XD15b), §12.10. Language tables are synthetic
uniform CT2 files; the fakes (tests/adfgvx/fakes.py) implement no substitution,
transposition, statistic or search. The language order is the fixed order of the fake K10
(en, de, es, fr, it, nl).
"""

import csv
import json
import math
import sys
from dataclasses import replace
from pathlib import Path

import pytest

from src.adfgvx import cli
from src.adfgvx.output import PHASE1_HEADER, RUNS_HEADER, WORDS_HEADER
from src.adfgvx.phase1 import Phase1Params
from src.adfgvx.phase2 import Phase2Params
from src.adfgvx.solve import (
    Candidate,
    Phase1Run,
    SolveConfig,
    default_kernel_functions,
    plan_phase1,
    plan_phase2,
    preflight,
    select_candidates,
    solve,
)
from src.adfgvx.square import digit_cells, unused_digrams
from src.common.errors import KernelNotImplemented
from src.common.langdata import LANGUAGES, load_table
from src.common.progress import Progress
from src.common.rng import derive_seed
from src.common.transposition import positions_to_abc_keyword
from tests import fakes as shared_fakes
from tests.adfgvx import fakes

FAST = ["--iterations-per-step", "1", "--t0", "0.2", "--t-step", "0.2"]


@pytest.fixture
def cipher_file(tmp_path: Path) -> Path:
    path = tmp_path / "cipher.txt"
    path.write_text(fakes.FAKE_CIPHERTEXT)
    return path


@pytest.fixture
def fake_cli(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(cli, "KERNEL_FACTORY", fakes.default_fake_kernels)
    monkeypatch.setattr(cli, "PREFLIGHT", None)
    monkeypatch.setattr(cli, "REQUIRE_NUMPY", False)  # D30: fakes need no numpy


def run(capsys: pytest.CaptureFixture[str], *argv: str) -> tuple[int, str, str]:
    code = cli.main(list(argv))
    out, err = capsys.readouterr()
    return code, out, err


def _cfg(cipher_file: Path, data: Path, out: Path, **kw: object) -> SolveConfig:
    base: dict[str, object] = dict(
        ciphertext_path=cipher_file, languages=LANGUAGES, phase1=Phase1Params(restarts=3),
        candidates=2, phase2=Phase2Params(t0=0.2, t_step=0.2, iterations_per_step=1),
        max_runs=60, threshold=-10.5, seed=1, seed_generated=False, workers=1, data_dir=data,
        out_dir=out)
    base.update(kw)
    return SolveConfig(**base)  # type: ignore[arg-type]


def _solve(cfg: SolveConfig, **overrides: object) -> object:
    return solve(cfg, fakes.fake_kernels(**overrides),  # type: ignore[arg-type]
                 Progress(quiet=True), run_preflight=None)


def _candidates(k: int) -> list[Candidate]:
    return [Candidate(rank, length, tuple(range(1, length + 1)), 0.1, fakes.FAKE_CIPHERTEXT)
            for rank, length in enumerate((7, 4, 6)[:k])]


# --------------------------------------------------------------------------- plans

def test_phase1_plan() -> None:
    """D18 — SPEC_ADFGVX §7.4, §9.2-9.3: 10 × 60 climbs, index = restart·10 + pos(L), seed
    parts ("adfgvx", "phase1", L, restart)."""
    cfg = _cfg(Path("c"), Path("d"), Path("o"), phase1=Phase1Params(), seed=5)
    tasks = plan_phase1(cfg, "AD")
    assert len(tasks) == 600 and [t.index for t in tasks] == list(range(600))
    t = tasks[127]
    assert (t.round, t.payload.key_length, t.payload.restart) == (12, 8, 12)
    assert t.payload.seed == derive_seed(5, "adfgvx", "phase1", 8, 12)
    assert t.group == "L8" and t.payload.pair_weight == 1.0


def test_phase2_plan_defaults() -> None:
    """Answers QX02, QX14, D19 — SPEC_ADFGVX §9.4: with k = 2 and six languages a round is
    12 runs and M = 60 is exactly 5 full rounds; index = round·12 + rank·6 + j."""
    cfg = _cfg(Path("c"), Path("d"), Path("o"), seed=5)
    tasks = plan_phase2(cfg, _candidates(2))
    assert len(tasks) == 60 and [t.index for t in tasks] == list(range(60))
    assert [sum(t.round == r for t in tasks) for r in range(5)] == [12] * 5
    t = tasks[12 * 3 + 6 + 2]
    p = t.payload
    assert (t.round, p.candidate.rank, p.language, p.restart) == (3, 1, LANGUAGES[2], 3)
    assert p.seed == derive_seed(5, "adfgvx", "phase2", 4, LANGUAGES[2], 3)


def test_phase2_plan_partial_round() -> None:
    """SPEC_ADFGVX §9.4: round size k_eff × Λ; a partial last round only with non-default
    flags (here --max-runs 15, --languages en,de, k_eff = 3 → rounds of 6)."""
    cfg = _cfg(Path("c"), Path("d"), Path("o"), languages=("en", "de"), max_runs=15)
    tasks = plan_phase2(cfg, _candidates(3))
    assert len(tasks) == 15
    assert [sum(t.round == r for t in tasks) for r in range(3)] == [6, 6, 3]
    assert [(t.payload.candidate.rank, t.payload.language) for t in tasks[12:]] == [
        (0, "en"), (0, "de"), (1, "en")]


def _run(length: int, restart: int, score: float, status: str = "done") -> Phase1Run:
    return Phase1Run(length, restart, 0, (1,), tuple(range(1, length + 1)), score, 1, 0, 0.0,
                     status=status)


def test_select_candidates_ranking_and_ties() -> None:
    """D18 — SPEC_ADFGVX §7.5: best per L (ties: lower restart); L ranked by score (ties:
    smaller L); failed L not ranked; k_eff = min(k, ranked)."""
    runs = [_run(3, 0, 0.05), _run(3, 1, 0.07), _run(3, 2, 0.07), _run(2, 0, 0.07),
            _run(5, 0, math.nan, "failed"), _run(4, 0, 0.09)]
    summaries, cands = select_candidates(runs, 2, "ADFGVXAD", fakes.fake_kernels())
    assert [s.key_length for s in summaries] == [4, 2, 3, 5]
    assert summaries[2].best is not None and summaries[2].best.restart == 1
    assert summaries[3].best is None
    assert [(c.rank, c.key_length) for c in cands] == [(0, 4), (1, 2)]
    assert cands[0].intermediate == "ADFGVXAD"  # fake K24 = identity
    _, cands = select_candidates(runs, 9, "ADFGVXAD", fakes.fake_kernels())
    assert [c.key_length for c in cands] == [4, 2, 3]


# ---------------------------------------------------------------------- full solve

@pytest.mark.usefixtures("fake_cli")
def test_solve_writes_the_files(tmp_path: Path, synth_data: Path, cipher_file: Path,
                                capsys: pytest.CaptureFixture[str]) -> None:
    """[S XD14] (infra part), answers QX02, QX05, QX17, D25, D34 — SPEC_ADFGVX §11.2,
    §12.10: defaults; files, key.json, CSV headers, summary, no word-split file."""
    out = tmp_path / "out"
    code, stdout, err = run(capsys, "solve", str(cipher_file), "--data-dir", str(synth_data),
                            "--out", str(out), "--seed", "3", "--workers", "1", *FAST)
    assert code == 0, err
    meta = json.loads((out / "key.json").read_text())
    assert meta["schema"] == "codetheorie.adfgvx.solve/1"
    assert list(meta) == ["schema", "ciphertext", "seed", "seed_generated", "parameters",
                          "solved", "language", "transposition", "square", "score",
                          "reencrypt_ok", "phase1", "languages", "runs", "timing",
                          "environment", "interrupted"]
    params = meta["parameters"]
    assert (params["restarts"], params["pair_weight"], params["candidates"],
            params["max_runs"], params["threshold"], params["digit_penalty"]) == (
        60, 1.0, 2, 60, -10.5, -60.0)
    assert params["key_lengths"] == list(range(1, 11)) and params["split_words"] is False
    assert meta["solved"] is True and meta["language"] == "en" and meta["reencrypt_ok"]
    assert meta["transposition"]["key_length"] in (7, 4)  # a candidate (fakes: same score)
    positions = tuple(meta["transposition"]["positions"])
    assert meta["transposition"]["keyword_abc"] == positions_to_abc_keyword(positions)
    assert meta["phase1"]["climbs"] == 600
    assert [c["key_length"] for c in meta["phase1"]["candidates"]] == [7, 4]
    assert meta["runs"] == {"planned": 60, "completed": 12, "stop_round": 0,
                            "terminated": 0}
    rows = list(csv.DictReader((out / "runs.csv").open()))
    assert tuple(next(csv.reader((out / "runs.csv").open()))) == RUNS_HEADER
    assert len(rows) == 12 and {r["round"] for r in rows} == {"0"}
    assert any(r["key"] == meta["square"]["key"] and r["language"] == "en"
               and int(r["key_length"]) == meta["transposition"]["key_length"] for r in rows)
    assert meta["square"]["key"] in fakes.FAKE_KEYS  # unchanged (answer QX17)
    assert meta["square"]["unused_digrams"] == list(unused_digrams(fakes.FAKE_CIPHERTEXT))
    assert meta["square"]["digit_cells"] == list(digit_cells(meta["square"]["key"]))
    phase1 = list(csv.reader((out / "phase1.csv").open()))
    assert tuple(phase1[0]) == PHASE1_HEADER and len(phase1) == 601
    assert [(int(r[0]), int(r[1])) for r in phase1[1:4]] == [(1, 0), (1, 1), (1, 2)]
    assert not (out / "plaintext_words.txt").exists()
    assert not (out / "plaintext_clean.txt").exists()
    assert (out / "plaintext.txt").read_text().endswith("\n")
    lines = stdout.splitlines()
    assert lines[0].startswith(f"ADFGVX solve: {cipher_file} (letters, 40 letters, 20 symbols)")
    assert lines[1].startswith("Phase 1: 600 climbs (10 key lengths × 60 restarts), wall ")
    assert lines[2] == "  L   best score  restart  positions"
    assert lines[3].startswith("  7   0.091")
    assert "  Candidates for phase 2: L = 7, L = 4" in lines
    assert sum(1 for line in lines if line[:3] in {f"{c} " for c in LANGUAGES}) == 6
    assert "Best: en   SOLVED (threshold -10.500)" in lines
    assert any(line.startswith("Transposition key: L = ") for line in lines)
    assert lines[lines.index("Square:") + 1] == "    A   D   F   G   V   X"
    assert "(* digit cell: digit value not identifiable; ? digram not in the ciphertext: " \
           "symbol undetermined)" in lines
    assert lines[-1] == f"Files: {out}/key.json, plaintext.txt, runs.csv, phase1.csv"
    # change 12 (AUD3-12): the whole-solve CPU time has its own line, not the Phase 2 line
    phase2_line = next(line for line in lines if line.startswith("Phase 2: "))
    assert phase2_line.endswith(" s") and "CPU" not in phase2_line
    cpu_lines = [line for line in lines if line.startswith("CPU (whole solve): ")]
    assert len(cpu_lines) == 1 and cpu_lines[0].endswith(" s")
    assert lines.index(cpu_lines[0]) == lines.index("Best: en   SOLVED (threshold -10.500)") - 1
    assert "Seed: 3" in err
    assert "[run 1/60 · round 0] L 7 " in err
    assert "[phase 1] L = 7: 60 restarts, best 0.091" in err
    assert "Candidates for phase 2: L = 7 (0.091" in err


@pytest.mark.usefixtures("fake_cli")
def test_not_solved_uses_all_runs(tmp_path: Path, synth_data: Path, cipher_file: Path,
                                  capsys: pytest.CaptureFixture[str]) -> None:
    """[S XB6] — SPEC_ADFGVX §8.6, §9.4: never solved → M runs, exit 1, NOT SOLVED line."""
    out = tmp_path / "o"
    code, stdout, _ = run(capsys, "solve", str(cipher_file), "--data-dir", str(synth_data),
                          "--out", str(out), "--threshold", "-1", "--max-runs", "8",
                          "--languages", "en,de", "--restarts", "2", "--workers", "1",
                          "--seed", "1", *FAST)
    assert code == 1
    assert "Best: en   NOT SOLVED (best avg -9.3" in stdout
    assert "Phase 2: 8 of max 8 runs (max runs used)" in stdout
    assert json.loads((out / "key.json").read_text())["runs"]["stop_round"] is None


def test_round_stops_at_first_solved_round(tmp_path: Path, synth_data: Path,
                                           cipher_file: Path) -> None:
    """[S XB6] — SPEC_ADFGVX §9.4: the run sequence ends with the first round that holds a
    solved run (here: only en solves; round 0 contains en)."""
    cfg = _cfg(cipher_file, synth_data, tmp_path, languages=("nl", "en"), max_runs=20)
    res = _solve(cfg)
    assert res.stop_round == 0 and len(res.runs) == 4  # type: ignore[attr-defined]


@pytest.mark.parametrize("workers", [1, 3, 12])
def test_results_do_not_depend_on_workers(tmp_path: Path, synth_data: Path,
                                          cipher_file: Path, workers: int) -> None:
    """Clarification C3, D18, D19 — SPEC_ADFGVX §13.2: identical phase-1 and phase-2 results
    for a seed and every --workers value (timings excluded)."""
    def strip(x: object) -> object:
        return replace(x, seconds=0.0, cpu_seconds=0.0)  # type: ignore[type-var]

    results = []
    for w in (1, workers):
        cfg = _cfg(cipher_file, synth_data, tmp_path, workers=w, threshold=-1.0, max_runs=14,
                   languages=("en", "de", "nl"))
        res = _solve(cfg)
        results.append(([strip(r) for r in res.phase1_runs],  # type: ignore[attr-defined]
                        [strip(r) for r in res.runs],  # type: ignore[attr-defined]
                        res.best.key))  # type: ignore[attr-defined]
    assert results[0] == results[1]
    assert len(results[0][1]) == 14


def test_failed_languages_and_minus_infinity(tmp_path: Path, synth_data: Path,
                                             cipher_file: Path) -> None:
    """SPEC_ADFGVX §9.5-9.6 (D28): languages whose runs all failed are listed last;
    full_avg = −inf when K40 raises (never solved)."""
    cfg = _cfg(cipher_file, synth_data, tmp_path, languages=("de", "en"), max_runs=4)
    res = _solve(cfg, search_substitution=fakes.failing_search_substitution)
    langs = res.languages  # type: ignore[attr-defined]
    assert [(s.language, s.best is None) for s in langs] == [("en", False), ("de", True)]
    res = _solve(cfg, symbol_average_score=fakes.raising_average_score)
    assert all(r.full_avg == -math.inf and not r.solved
               for r in res.runs)  # type: ignore[attr-defined]


def test_failed_key_length_is_not_ranked(tmp_path: Path, synth_data: Path,
                                         cipher_file: Path) -> None:
    """SPEC_ADFGVX §7.5: a key length whose climbs all failed has no result."""
    cfg = _cfg(cipher_file, synth_data, tmp_path, max_runs=2)
    res = _solve(cfg, climb_order=fakes.failing_climb_order)
    assert [c.key_length for c in res.candidates] == [4, 6]  # type: ignore[attr-defined]
    last = res.key_lengths[-1]  # type: ignore[attr-defined]
    assert (last.key_length, last.best) == (7, None)


def test_rotated_plaintext_is_shown_as_found(tmp_path: Path, synth_data: Path,
                                             cipher_file: Path) -> None:
    """[S XD15] (XD15b, infra), [S XB7 (a)] — SPEC_ADFGVX §9.8, §12.9: phase 1 returns an
    order whose (pre-recorded) plaintext is the true one rotated by one symbol: it is shown
    as found, no extra runs, no marking."""
    from src.adfgvx.output import format_summary, key_json

    cfg = _cfg(cipher_file, synth_data, tmp_path, languages=("en",), max_runs=6)
    res = _solve(cfg, polybius_decode=fakes.rotated_decode,
                 symbol_average_score=lambda t, tb, p: -9.3)
    assert res.best.plaintext == fakes.ROTATED_PLAINTEXT  # type: ignore[attr-defined]
    assert len(res.runs) == 2 and res.stop_round == 0  # type: ignore[attr-defined]
    summary = format_summary(res).replace(str(tmp_path), "")  # type: ignore[arg-type]
    assert f"Plaintext (as decrypted): {fakes.ROTATED_PLAINTEXT}" in summary
    assert "rotat" not in summary.lower()
    meta = json.dumps(key_json(res)).replace(str(tmp_path), "")  # type: ignore[arg-type]
    assert "rotat" not in meta.lower()


# ------------------------------------------------------------- CLI errors and flags

@pytest.mark.usefixtures("fake_cli")
@pytest.mark.parametrize("flags", [
    ["--digit-penalty", "1"], ["--t0", "0.1", "--t-step", "0.2"], ["--t0", "0"],
    ["--t-step", "-1"], ["--pair-weight", "-1"], ["--key-lengths", "0-3"],
    ["--key-lengths", "11"], ["--key-lengths", "3-x"], ["--restarts", "0"],
    ["--candidates", "0"], ["--max-runs", "0"], ["--iterations-per-step", "0"],
    ["--threshold", "nan"], ["--exhaustive"], ["--languages", "xx"], ["--workers", "0"],
])
def test_flag_validation(tmp_path: Path, synth_data: Path, cipher_file: Path, flags: list[str],
                         capsys: pytest.CaptureFixture[str]) -> None:
    """Answers QX03, QX07, D27 — SPEC_ADFGVX §11.1: invalid flags → exit 2 (also the
    absent --exhaustive)."""
    code, _, _ = run(capsys, "solve", str(cipher_file), "--data-dir", str(synth_data),
                     "--out", str(tmp_path / "o"), "--seed", "1", "--workers", "1", *flags)
    assert code == 2
    assert not (tmp_path / "o").exists()


@pytest.mark.usefixtures("fake_cli")
def test_key_lengths_forms(tmp_path: Path, synth_data: Path, cipher_file: Path,
                           capsys: pytest.CaptureFixture[str]) -> None:
    """D27 — SPEC_ADFGVX §11.1: `a-b` and comma lists."""
    assert cli.parse_key_lengths("3-5") == (3, 4, 5)
    assert cli.parse_key_lengths("7,2,7") == (7, 2)
    out = tmp_path / "o"
    code, _, err = run(capsys, "solve", str(cipher_file), "--data-dir", str(synth_data),
                       "--out", str(out), "--seed", "1", "--workers", "1", "--key-lengths",
                       "4,7", "--restarts", "2", *FAST)
    assert code == 0, err
    assert json.loads((out / "key.json").read_text())["phase1"]["climbs"] == 4


@pytest.mark.usefixtures("fake_cli")
def test_non_empty_out_needs_force(tmp_path: Path, synth_data: Path, cipher_file: Path,
                                   capsys: pytest.CaptureFixture[str]) -> None:
    """SPEC_ADFGVX §11.2: exit 2 unless --force."""
    out = tmp_path / "out"
    out.mkdir()
    (out / "x").write_text("x")
    args = ["solve", str(cipher_file), "--data-dir", str(synth_data), "--out", str(out),
            "--seed", "1", "--workers", "1", "--restarts", "1", *FAST]
    code, _, err = run(capsys, *args)
    assert code == 2 and "not empty" in err
    assert run(capsys, *args, "--force")[0] == 0


@pytest.mark.usefixtures("fake_cli")
def test_missing_data_is_exit_4(tmp_path: Path, cipher_file: Path,
                                capsys: pytest.CaptureFixture[str]) -> None:
    """SPEC_ADFGVX §9.1 step 4, §11.3."""
    code, _, err = run(capsys, "solve", str(cipher_file), "--data-dir", str(tmp_path / "none"),
                       "--out", str(tmp_path / "o"), "--seed", "1", "--workers", "1")
    assert code == 4 and "language data not found" in err
    assert not (tmp_path / "o").exists()


@pytest.mark.usefixtures("fake_cli")
def test_too_short_ciphertext_is_exit_3(tmp_path: Path, synth_data: Path,
                                        capsys: pytest.CaptureFixture[str]) -> None:
    """D26 — SPEC_ADFGVX §9.1 step 1: fewer than 8 letters → exit 3."""
    path = tmp_path / "short.txt"
    path.write_text("ADFGVX")
    code, _, err = run(capsys, "solve", str(path), "--data-dir", str(synth_data), "--out",
                       str(tmp_path / "o"), "--workers", "1")
    assert code == 3 and "solve needs at least 8 (4 symbols)" in err


@pytest.mark.usefixtures("fake_cli")
def test_generated_seed_is_printed(tmp_path: Path, synth_data: Path, cipher_file: Path,
                                   capsys: pytest.CaptureFixture[str]) -> None:
    """SPEC_ADFGVX §9.1 step 2."""
    _, _, err = run(capsys, "solve", str(cipher_file), "--data-dir", str(synth_data),
                    "--out", str(tmp_path / "o"), "--workers", "1", "--restarts", "1", *FAST)
    assert "(generated; pass --seed " in err


@pytest.mark.usefixtures("fake_cli")
def test_split_words(tmp_path: Path, synth_data: Path, cipher_file: Path,
                     capsys: pytest.CaptureFixture[str]) -> None:
    """Answer QX05 — SPEC_ADFGVX §9.8, §11.2: plaintext_words.txt with its header line."""
    pytest.importorskip("wordninja")
    out = tmp_path / "o"
    code, stdout, err = run(capsys, "solve", str(cipher_file), "--data-dir", str(synth_data),
                            "--out", str(out), "--seed", "1", "--workers", "1",
                            "--restarts", "1", "--split-words", *FAST)
    assert code == 0, err
    lines = (out / "plaintext_words.txt").read_text().splitlines()
    assert lines[0] == WORDS_HEADER and len(lines) == 2 and lines[1].strip()
    assert stdout.splitlines()[-1].endswith(", phase1.csv, plaintext_words.txt")


@pytest.mark.usefixtures("fake_cli")
def test_split_words_without_wordninja(tmp_path: Path, synth_data: Path, cipher_file: Path,
                                       monkeypatch: pytest.MonkeyPatch,
                                       capsys: pytest.CaptureFixture[str]) -> None:
    """Answer QX05 — SPEC_ADFGVX §9.8: missing wordninja → exit 2 before any work."""
    monkeypatch.setitem(sys.modules, "wordninja", None)
    code, _, err = run(capsys, "solve", str(tmp_path / "missing.txt"), "--split-words",
                       "--out", str(tmp_path / "o"))
    assert code == 2
    assert err == "Error: --split-words needs the package wordninja (pip install wordninja)\n"


def test_numpy_check_before_any_work(tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
                                     capsys: pytest.CaptureFixture[str]) -> None:
    """Answer QX06 — SPEC_ADFGVX §2.2, §9.1 step 0: exit 2, the message of §2.2."""
    monkeypatch.setitem(sys.modules, "numpy", None)
    code, _, err = run(capsys, "solve", str(tmp_path / "missing.txt"), "--out",
                       str(tmp_path / "o"))
    assert code == 2
    assert err == "Error: solve needs the package numpy (pip install .[adfgvx])\n"
    assert not (tmp_path / "o").exists()


@pytest.mark.usefixtures("fake_cli")
def test_check_result_dir(tmp_path: Path, synth_data: Path, cipher_file: Path,
                          capsys: pytest.CaptureFixture[str]) -> None:
    """[S XC5] — SPEC_ADFGVX §11.1: check --result DIR after a solve."""
    out = tmp_path / "o"
    assert run(capsys, "solve", str(cipher_file), "--data-dir", str(synth_data), "--out",
               str(out), "--seed", "1", "--workers", "1", "--restarts", "1", *FAST)[0] == 0
    code, stdout, _ = run(capsys, "check", str(cipher_file), "--result", str(out))
    assert code == 0 and stdout.splitlines()[-1] == "re-encryption: OK"


def _no_op(*args: object, **kwargs: object) -> None:
    return None


def test_preflight_reaches_letter_digrams(synth_data: Path) -> None:
    """Decision S05 — SPEC_ADFGVX §9.10, §12.10: with every other kernel a no-op, a stub
    K42 is named by the preflight (exit 5)."""
    funcs = {name: _no_op for name in default_kernel_functions()}
    funcs["letter_digrams"] = shared_fakes.stub("letter_digrams")
    with pytest.raises(KernelNotImplemented) as info:
        preflight(load_table(synth_data, "en", 4), load_table(synth_data, "en", 1), funcs)
    assert (info.value.kernel_id, info.value.name) == ("K42", "letter_digrams")


# ------------------------------------------------- Ctrl-C (SPEC_ADFGVX §11.3, AUD3-8)

def _interrupt_cli(monkeypatch: pytest.MonkeyPatch, **overrides: object) -> None:
    kernels = fakes.fake_kernels(**overrides)  # type: ignore[arg-type]
    monkeypatch.setattr(cli, "KERNEL_FACTORY", lambda: kernels)
    monkeypatch.setattr(cli, "PREFLIGHT", None)
    monkeypatch.setattr(cli, "REQUIRE_NUMPY", False)


def test_interrupt_in_phase1_writes_nothing(tmp_path: Path, synth_data: Path,
                                            cipher_file: Path,
                                            monkeypatch: pytest.MonkeyPatch,
                                            capsys: pytest.CaptureFixture[str]) -> None:
    """SPEC_ADFGVX §11.3: Ctrl-C during phase 1 (workers = 1) → exit 130, nothing written,
    and the empty output directory created by this call is removed."""
    _interrupt_cli(monkeypatch, climb_order=fakes.interrupting_climb_order)
    out = tmp_path / "out"
    code, stdout, err = run(capsys, "solve", str(cipher_file), "--data-dir", str(synth_data),
                            "--out", str(out), "--seed", "1", "--workers", "1",
                            "--restarts", "1", *FAST)
    assert code == 130
    assert "Error: interrupted" in err and stdout == ""
    assert not out.exists()


def test_interrupt_in_phase2_writes_completed_runs(tmp_path: Path, synth_data: Path,
                                                   cipher_file: Path,
                                                   monkeypatch: pytest.MonkeyPatch,
                                                   capsys: pytest.CaptureFixture[str]) -> None:
    """SPEC_ADFGVX §11.3: Ctrl-C during the second phase-2 run (language de; workers = 1)
    → the files with the completed run and "interrupted": true, exit 130."""
    _interrupt_cli(monkeypatch, search_substitution=fakes.interrupting_search_substitution)
    out = tmp_path / "out"
    code, stdout, err = run(capsys, "solve", str(cipher_file), "--data-dir", str(synth_data),
                            "--out", str(out), "--seed", "1", "--workers", "1",
                            "--restarts", "1", "--languages", "en,de", *FAST)
    assert code == 130
    assert "interrupted; writing the results of the completed runs" in err
    meta = json.loads((out / "key.json").read_text())
    assert meta["interrupted"] is True and meta["runs"]["completed"] == 1
    assert meta["language"] == "en"
    assert len(list(csv.reader((out / "runs.csv").open()))) == 2
    assert (out / "plaintext.txt").is_file() and (out / "phase1.csv").is_file()
    assert "(interrupted)" in stdout


def test_interrupt_in_phase2_without_completed_run(tmp_path: Path, synth_data: Path,
                                                   cipher_file: Path,
                                                   monkeypatch: pytest.MonkeyPatch,
                                                   capsys: pytest.CaptureFixture[str]) -> None:
    """SPEC_ADFGVX §11.3: Ctrl-C during the first phase-2 run (language de first) → no run
    completed: exit 130 and nothing written (the empty output directory is removed)."""
    _interrupt_cli(monkeypatch, search_substitution=fakes.interrupting_search_substitution)
    out = tmp_path / "out"
    code, stdout, err = run(capsys, "solve", str(cipher_file), "--data-dir", str(synth_data),
                            "--out", str(out), "--seed", "1", "--workers", "1",
                            "--restarts", "1", "--languages", "de,en", *FAST)
    assert code == 130
    assert "Error: interrupted" in err and stdout == ""
    assert not out.exists()


# ------------------------------------------------------- CPU time (SPEC §11.2, AUD3-12)

def test_phase1_cpu_is_measured_per_climb(tmp_path: Path, synth_data: Path,
                                          cipher_file: Path) -> None:
    """SPEC_ADFGVX §11.2 (change 12): a phase-1 climb carries its own CPU time; with
    workers > 1 the whole-solve CPU adds the climbs' CPU time, not their wall time (the
    fake climb sleeps 0.2 s, which costs wall time and almost no CPU)."""
    cfg = _cfg(cipher_file, synth_data, tmp_path, workers=2, languages=("en",), max_runs=1,
               phase1=Phase1Params(key_lengths=(2, 3, 4, 5), restarts=2))
    res = _solve(cfg, climb_order=fakes.sleeping_climb_order)
    climbs = res.phase1_runs  # type: ignore[attr-defined]
    assert len(climbs) == 8
    assert all(r.seconds >= 0.2 and 0.0 <= r.cpu_seconds < 0.1 for r in climbs)
    others = sum(r.cpu_seconds for r in climbs) + sum(
        r.cpu_seconds for r in res.runs)  # type: ignore[attr-defined]
    assert res.cpu_seconds >= others  # type: ignore[attr-defined]
    assert res.cpu_seconds < sum(r.seconds for r in climbs)  # type: ignore[attr-defined]
