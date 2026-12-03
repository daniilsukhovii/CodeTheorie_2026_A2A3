"""``solve`` output files and the screen summary (SPEC_ADFGVX.md §11.2, D25, D34).

Files: ``key.json``, ``plaintext.txt``, ``runs.csv``, ``phase1.csv``, and
``plaintext_words.txt`` only with ``--split-words`` (answer QX05).
"""

import importlib.metadata
import platform
from pathlib import Path
from typing import Final

from src import __version__
from src.adfgvx.config import NGRAM_N, PREVIEW_SYMBOLS, PREVIEW_SYMBOLS_CSV
from src.adfgvx.solve import (
    KeyLengthSummary,
    LanguageSummary,
    Phase1Run,
    RunResult,
    SolveResult,
)
from src.adfgvx.square import format_square, format_square_marked
from src.common.results import write_csv, write_json
from src.common.transposition import Positions, positions_to_abc_keyword

SCHEMA: Final[str] = "codetheorie.adfgvx.solve/1"
WORDS_HEADER: Final[str] = ("# HEURISTIC word split (wordninja, English model; SPEC_ADFGVX 9.8): "
                            "for reading only, not accurate")
RUNS_HEADER: Final[tuple[str, ...]] = (
    "index", "round", "candidate", "key_length", "positions", "language", "restart", "seed",
    "status", "iterations", "accepted", "seconds", "search_score", "full_sum", "full_avg",
    "full_ngrams", "digits", "solved", "key", "preview")
PHASE1_HEADER: Final[tuple[str, ...]] = (
    "key_length", "restart", "seed", "status", "initial", "positions", "score", "evaluations",
    "improvements", "seconds")
FILES: Final[tuple[str, ...]] = ("key.json", "plaintext.txt", "runs.csv", "phase1.csv")
WORDS_FILE: Final[str] = "plaintext_words.txt"
SCORE_UNIT: Final[str] = ("natural log, CT2 4-grams projected to A-Z; digit penalty per digit; "
                          "full_avg = full_sum / (symbols - 3)")


def positions_text(p: Positions) -> str:
    return " ".join(map(str, p))


def numpy_version() -> str | None:
    try:
        return importlib.metadata.version("numpy")
    except importlib.metadata.PackageNotFoundError:
        return None


def files_written(result: SolveResult) -> tuple[str, ...]:
    return FILES + ((WORDS_FILE,) if result.config.split_words else ())


def _key_length_entry(s: KeyLengthSummary, rank: int | None) -> dict[str, object]:
    best = s.best
    return {"key_length": s.key_length,
            "best_score": best.score if best else None,
            "best_restart": best.restart if best else None,
            "positions": list(best.positions) if best else None,
            "restarts": s.restarts, "rank": rank}


def _language_entry(s: LanguageSummary) -> dict[str, object]:
    if s.best is None:
        return {"language": s.language, "runs": s.runs, "solved_runs": 0, "best_avg": None,
                "best_key_length": None, "preview": None, "status": "failed"}
    return {"language": s.language, "runs": s.runs, "solved_runs": s.solved_runs,
            "best_avg": s.best.full_avg, "best_key_length": s.best.key_length,
            "preview": s.best.plaintext[:PREVIEW_SYMBOLS], "status": "done"}


def key_json(result: SolveResult) -> dict[str, object]:
    cfg = result.config
    best = result.best
    p1, p2 = cfg.phase1, cfg.phase2
    v = result.ciphertext
    done = [r for r in result.runs if r.status == "done"]
    ranked = [s for s in result.key_lengths if s.best is not None]
    return {
        "schema": SCHEMA,
        "ciphertext": {"file": str(cfg.ciphertext_path), "sha256": result.ciphertext_sha256,
                       "format": str(v.format), "morse_mode": v.morse_mode,
                       "letters": len(v.text), "symbols": len(v.text) // 2,
                       "warnings": list(v.warnings)},
        "seed": cfg.seed, "seed_generated": cfg.seed_generated,
        "parameters": {"languages": list(cfg.languages), "key_lengths": list(p1.key_lengths),
                       "restarts": p1.restarts, "pair_weight": p1.pair_weight,
                       "candidates": cfg.candidates, "max_runs": cfg.max_runs,
                       "threshold": cfg.threshold, "digit_penalty": p2.digit_penalty,
                       "t0": p2.t0, "t_step": p2.t_step,
                       "iterations_per_step": p2.iterations_per_step, "ngram_n": NGRAM_N,
                       "workers": cfg.workers, "split_words": cfg.split_words},
        "solved": result.solved,
        "language": best.language,
        "transposition": {"key_length": best.key_length, "positions": list(best.positions),
                          "keyword_abc": positions_to_abc_keyword(best.positions),
                          "phase1_score": next(c.phase1_score for c in result.candidates
                                               if c.rank == best.candidate)},
        "square": {"key": best.key, "table": format_square(best.key),
                   "unused_digrams": list(result.unused_digrams),
                   "digit_cells": list(result.digit_cells)},
        "score": {"full_avg": best.full_avg, "full_sum": best.full_sum,
                  "full_ngrams": best.full_ngrams, "digits": best.digits,
                  "search_score": best.search_score, "unit": SCORE_UNIT},
        "reencrypt_ok": result.reencrypt_ok,
        "phase1": {"climbs": len(result.phase1_runs),
                   "seconds": round(result.phase1_seconds, 3),
                   "key_lengths": [_key_length_entry(s, ranked.index(s) if s in ranked
                                                     else None)
                                   for s in result.key_lengths],
                   "candidates": [{"rank": c.rank, "key_length": c.key_length,
                                   "positions": list(c.positions),
                                   "phase1_score": c.phase1_score}
                                  for c in result.candidates]},
        "languages": [_language_entry(s) for s in result.languages],
        "runs": {"planned": cfg.max_runs, "completed": len(result.runs),
                 "stop_round": result.stop_round, "terminated": result.terminated},
        "timing": {"phase1_seconds": round(result.phase1_seconds, 3),
                   "phase2_seconds": round(result.phase2_seconds, 3),
                   "wall_seconds": round(result.wall_seconds, 3),
                   "cpu_seconds": round(result.cpu_seconds, 3),
                   "mean_run_seconds": round(sum(r.seconds for r in done)
                                             / max(1, len(done)), 3)},
        "environment": {"python": platform.python_version(), "ct2_commit": result.ct2_commit,
                        "numpy": numpy_version(), "program": f"codetheorie {__version__}"},
        "interrupted": result.interrupted,
    }


def run_row(r: RunResult) -> list[object]:
    return [r.index, r.round, r.candidate, r.key_length, positions_text(r.positions),
            r.language, r.restart, r.seed, r.status, r.iterations, r.accepted, r.seconds,
            r.search_score, r.full_sum, r.full_avg, r.full_ngrams, r.digits, r.solved, r.key,
            r.plaintext[:PREVIEW_SYMBOLS_CSV]]


def phase1_row(r: Phase1Run) -> list[object]:
    return [r.key_length, r.restart, r.seed, r.status, positions_text(r.initial),
            positions_text(r.positions), r.score, r.evaluations, r.improvements, r.seconds]


def write_solve_outputs(result: SolveResult) -> list[Path]:
    """Write the files of §11.2 into ``result.config.out_dir``."""
    out = result.config.out_dir
    out.mkdir(parents=True, exist_ok=True)
    paths = [out / name for name in files_written(result)]
    write_json(paths[0], key_json(result))
    paths[1].write_text(result.best.plaintext + "\n", encoding="utf-8")
    write_csv(paths[2], RUNS_HEADER, (run_row(r) for r in result.runs))
    phase1 = sorted(result.phase1_runs, key=lambda r: (r.key_length, r.restart))
    write_csv(paths[3], PHASE1_HEADER, (phase1_row(r) for r in phase1))
    if result.config.split_words:
        paths[4].write_text(f"{WORDS_HEADER}\n{result.words or ''}\n", encoding="utf-8")
    return paths


def format_summary(result: SolveResult) -> str:
    """The screen summary of §11.2 (stdout)."""
    cfg = result.config
    best = result.best
    v = result.ciphertext
    n = len(v.text)
    fmt = "Morse" if str(v.format) == "morse" else "letters"
    lengths = cfg.phase1.key_lengths
    lines = [
        f"ADFGVX solve: {cfg.ciphertext_path} ({fmt}, {n} letters, {n // 2} symbols), "
        f"seed {cfg.seed}",
        f"Phase 1: {len(result.phase1_runs)} climbs ({len(lengths)} key lengths × "
        f"{cfg.phase1.restarts} restarts), wall {result.phase1_seconds:.1f} s",
        f"  {'L':<4}{'best score':<12}{'restart':<9}positions",
    ]
    for s in result.key_lengths:
        if s.best is None:
            lines.append(f"  {s.key_length:<4}{'failed':<12}{'-':<9}(all restarts failed)")
        else:
            lines.append(f"  {s.key_length:<4}{s.best.score:<12.6f}{s.best.restart:<9}"
                         f"{positions_text(s.best.positions)}")
    lines.append("  Candidates for phase 2: "
                 + ", ".join(f"L = {c.key_length}" for c in result.candidates))
    if result.interrupted:
        how = "interrupted"
    elif result.stop_round is not None:
        how = f"stopped after round {result.stop_round}"
    else:
        how = "max runs used"
    lines += [
        f"Phase 2: {len(result.runs)} of max {cfg.max_runs} runs ({how}), workers "
        f"{cfg.workers}, wall {result.phase2_seconds:.1f} s",
        f"{'lang':<6}{'L':<4}{'best avg/4gram':<16}{'runs':<6}{'solved':<8}"
        f"plaintext (first {PREVIEW_SYMBOLS} symbols)",
    ]
    for s in result.languages:
        if s.best is None:
            lines.append(f"{s.language:<6}{'-':<4}{'failed':<16}{s.runs:<6}{0:<8}"
                         "(all runs failed)")
            continue
        lines.append(f"{s.language:<6}{s.best.key_length:<4}{s.best.full_avg:<16.3f}"
                     f"{s.runs:<6}{s.solved_runs:<8}{s.best.plaintext[:PREVIEW_SYMBOLS]}")
    if best.solved:
        verdict = f"SOLVED (threshold {cfg.threshold:.3f})"
    else:
        verdict = f"NOT SOLVED (best avg {best.full_avg:.3f} < threshold {cfg.threshold:.3f})"
    lines += [
        f"CPU (whole solve): {result.cpu_seconds:.1f} s",
        f"Best: {best.language:<4} {verdict}",
        f"Transposition key: L = {best.key_length}, positions {positions_text(best.positions)}"
        f", keyword (A, B, C, …) {positions_to_abc_keyword(best.positions)}",
        "Square:",
        *format_square_marked(best.key, result.unused_digrams, result.digit_cells),
        f"Re-encryption check: {'OK' if result.reencrypt_ok else 'MISMATCH'}",
        f"Plaintext (as decrypted): {best.plaintext}",
        f"Files: {cfg.out_dir}/" + ", ".join(files_written(result)),
    ]
    return "\n".join(lines)
