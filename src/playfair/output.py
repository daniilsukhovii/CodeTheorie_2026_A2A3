"""``solve`` output files and the screen summary (SPEC.md §10.2)."""

import platform
from pathlib import Path

from src import __version__
from src.common.results import write_csv, write_json
from src.playfair.config import FILLER, NGRAM_N
from src.playfair.solve import LanguageSummary, RunResult, SolveResult
from src.playfair.square import format_square

SCHEMA = "codetheorie.playfair.solve/1"


def clean_header(filler: str) -> str:
    """Line 1 of plaintext_clean.txt (SPEC §10.2.3, change 02b): names the filler letter."""
    return (f"# HEURISTIC clean-up (SPEC 5.10, filler {filler}): {filler} between equal "
            f"letters of consecutive pairs and a final {filler} removed; I may stand for J")


CLEAN_HEADER = clean_header(FILLER)  # the header for the default filler X
RUNS_HEADER = ("index", "round", "language", "restart", "seed", "status", "iterations",
               "accepted", "seconds", "search_score", "full_sum", "full_avg", "solved",
               "key_found", "key_canonical", "equivalent_to_best", "preview")
FILES = ("key.json", "plaintext.txt", "plaintext_clean.txt", "runs.csv")


def _blocks(key: str) -> str:
    return " ".join(key[i:i + 5] for i in range(0, len(key), 5))


def key_json(result: SolveResult) -> dict[str, object]:
    cfg = result.config
    best = result.best
    p = cfg.params
    kw = result.keyword
    runs_done = [r for r in result.runs if r.status == "done"]
    return {
        "schema": SCHEMA,
        "ciphertext": {"file": str(cfg.ciphertext_path), "sha256": result.ciphertext_sha256,
                       "letters": len(result.ciphertext.text),
                       "warnings": list(result.ciphertext.warnings)},
        "variant": str(p.variant),
        "seed": cfg.seed, "seed_generated": cfg.seed_generated,
        "parameters": {"languages": list(cfg.languages), "max_runs": cfg.max_runs,
                       "threshold": cfg.threshold, "tie_margin": cfg.tie_margin,
                       "t0": p.t0, "t_step": p.t_step,
                       "iterations_per_step": p.iterations_per_step,
                       "score_letters": p.score_letters, "ngram_n": NGRAM_N,
                       "workers": cfg.workers, "exhaustive": cfg.exhaustive,
                       "filler": cfg.filler},
        "solved": result.solved,
        "language": best.language,
        "key_found": best.key,
        "key_canonical": best.key_canonical,
        "square": format_square(best.key_canonical),
        "keyword": {"keyword": kw.keyword, "tail": kw.tail, "tail_length": len(kw.tail),
                    "shifted_key": kw.shifted_key, "verdict": kw.verdict},
        "score": {"full_avg": best.full_avg, "full_sum": best.full_sum,
                  "full_ngrams": best.full_ngrams, "search_score": best.search_score,
                  "unit": "natural log, CT2 4-grams projected to A-Z"},
        "reencrypt_ok": result.reencrypt_ok,
        "languages": [_language_entry(s) for s in result.languages],
        "alternatives": [{"key_canonical": r.key_canonical, "language": r.language,
                          "full_avg": r.full_avg, "run": r.index}
                         for r in result.alternatives],
        "runs": {"planned": cfg.max_runs, "completed": len(result.runs),
                 "stop_round": result.stop_round, "terminated": result.terminated},
        "timing": {"wall_seconds": round(result.wall_seconds, 3),
                   "cpu_seconds": round(result.cpu_seconds, 3),
                   "mean_run_seconds": round(sum(r.seconds for r in runs_done)
                                             / max(1, len(runs_done)), 3)},
        "environment": {"python": platform.python_version(), "ct2_commit": result.ct2_commit,
                        "program": f"codetheorie {__version__}"},
        "interrupted": result.interrupted,
    }


def _language_entry(s: LanguageSummary) -> dict[str, object]:
    """One entry of key.json ``languages``; a language whose runs all failed has
    ``status`` "failed" and no score (SPEC §10.2.1, change 05)."""
    if s.best is None:
        return {"language": s.language, "runs": s.runs, "solved_runs": 0, "best_avg": None,
                "best_key_canonical": None, "preview": None, "status": "failed"}
    return {"language": s.language, "runs": s.runs, "solved_runs": s.solved_runs,
            "best_avg": s.best.full_avg, "best_key_canonical": s.best.key_canonical,
            "preview": s.best.plaintext[:60], "status": "done"}


def run_row(r: RunResult, best: RunResult) -> list[object]:
    return [r.index, r.round, r.language, r.restart, r.seed, r.status, r.iterations, r.accepted,
            r.seconds, r.search_score, r.full_sum, r.full_avg, r.solved, r.key, r.key_canonical,
            r.status == "done" and r.key_canonical == best.key_canonical, r.plaintext[:40]]


def write_solve_outputs(result: SolveResult) -> list[Path]:
    """Write the four files of SPEC §10.2 into ``result.config.out_dir``."""
    out = result.config.out_dir
    out.mkdir(parents=True, exist_ok=True)
    paths = [out / name for name in FILES]
    write_json(paths[0], key_json(result))
    paths[1].write_text(result.best.plaintext + "\n", encoding="utf-8")
    paths[2].write_text(f"{clean_header(result.config.filler)}\n{result.clean_plaintext}\n",
                        encoding="utf-8")
    write_csv(paths[3], RUNS_HEADER, (run_row(r, result.best) for r in result.runs))
    return paths


def keyword_line(result: SolveResult) -> str:
    kw = result.keyword
    t = len(kw.tail)
    if kw.verdict == "keyword":
        return f"Keyword: {kw.keyword} (alphabetical tail of {t} letters)"
    if kw.verdict == "possible":
        return f"Keyword (possible, uncertain): {kw.keyword} (alphabetical tail of {t} letters)"
    return f"Keyword: none recognised (longest alphabetical tail {t} letters)"


def format_summary(result: SolveResult) -> str:
    cfg = result.config
    best = result.best
    if cfg.exhaustive:
        how = (f"exhaustive; stopped after round {result.stop_round}"
               if result.stop_round is not None else "exhaustive; max runs used")
    else:
        how = (f"stopped after round {result.stop_round}" if result.stop_round is not None
               else "max runs used")
    if result.interrupted:
        how = "interrupted"
    lines = [
        f"Playfair solve: {cfg.ciphertext_path} ({len(result.ciphertext.text)} letters), "
        f"variant {cfg.params.variant}, seed {cfg.seed}",
        f"Runs: {len(result.runs)} of max {cfg.max_runs} ({how}), workers {cfg.workers}, "
        f"wall {result.wall_seconds:.1f} s, CPU {result.cpu_seconds:.1f} s",
        f"{'lang':<6}{'best avg/4gram':<16}{'runs':<6}{'solved':<8}plaintext (first 60 letters)",
    ]
    for s in result.languages:
        if s.best is None:
            lines.append(f"{s.language:<6}{'failed':<16}{s.runs:<6}{s.solved_runs:<8}"
                         "(all runs failed)")
            continue
        lines.append(f"{s.language:<6}{s.best.full_avg:<16.3f}{s.runs:<6}{s.solved_runs:<8}"
                     f"{s.best.plaintext[:60]}")
    status = "SOLVED" if best.solved else "NOT SOLVED"
    lines += [
        f"Best: {best.language:<4} {status} (threshold {cfg.threshold:.3f})",
        f"Key (canonical): {_blocks(best.key_canonical)}   raw: {_blocks(best.key)}",
        keyword_line(result),
        f"Re-encryption check: {'OK' if result.reencrypt_ok else 'MISMATCH'}",
        f"Clean plaintext (heuristic, filler {cfg.filler}): {result.clean_plaintext}",
    ]
    if result.alternatives:
        alts = "; ".join(f"{_blocks(r.key_canonical)} ({r.language} {r.full_avg:.3f})"
                         for r in result.alternatives)
        lines.append(f"Alternatives (non-equivalent squares within {cfg.tie_margin:.3f} of the "
                     f"best, alphabetical): {alts}")
    else:
        lines.append(f"Alternatives (non-equivalent squares within {cfg.tie_margin:.3f} of the "
                     "best): none")
    lines.append(f"Files: {cfg.out_dir}/" + ", ".join(FILES))
    return "\n".join(lines)
