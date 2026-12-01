"""Benchmark of the ADFGVX kernels and projection of the full solve time (SPEC_ADFGVX.md §13.4).

Usage: python -m src.benchmarks.bench_adfgvx [--workers N] [--languages en] [--quick] [--seed 1]

Needs the student kernels, data/ct2 and numpy (checked first: exit 2, answer QX06). Uses a
SYNTHETIC ciphertext (fixture text, 1 733 symbols, seeded random square, random order with
L = 10, the student's own encryption) — never the Opgave 3 file. Writes a table to stdout
and src/benchmarks/results/bench-adfgvx-<timestamp>.json.
"""

import argparse
import concurrent.futures as cf
import importlib.metadata
import json
import math
import os
import platform
import statistics
import sys
import time
from collections.abc import Callable
from datetime import datetime
from pathlib import Path

from src.adfgvx.cipher import encrypt_text
from src.adfgvx.config import CANDIDATES, LANGUAGES, MAX_RUNS, RESTARTS
from src.adfgvx.kernels import AdfgvxKernels
from src.adfgvx.phase2 import Phase2Params, mutate_substitution
from src.adfgvx.square import random_square
from src.common.cli_common import default_workers, parse_languages, positive_int
from src.common.errors import CodetheorieError, KernelNotImplemented
from src.common.langdata import load_table
from src.common.order_search import random_positions
from src.common.rng import derive_seed, make_rng
from src.kernels import kernel_for_stub

REPO = Path(__file__).resolve().parents[2]
TARGET_SECONDS = 1200.0  # [S XC2]
REPETITIONS = 5
SYMBOLS_USED = 1733  # the Opgave 3 length (docs/ADFGVX_MODEL.md §7)
BENCH_KEY_LENGTH = 10
CLIMB_LENGTHS = (6, 7, 8, 9, 10)
FULL_ITERATIONS = 60_000


def rate(func: Callable[[], object], *, min_seconds: float = 0.3) -> float:
    """Calls per second: median of REPETITIONS timed batches."""
    rates = []
    for _ in range(REPETITIONS):
        n = 0
        start = time.perf_counter()
        while (elapsed := time.perf_counter() - start) < min_seconds or n == 0:
            func()
            n += 1
        rates.append(n / elapsed)
    return statistics.median(rates)


def synthetic(language: str, seed: int) -> tuple[str, str, tuple[int, ...]]:
    """(ciphertext, square, order) of the synthetic message."""
    text = (REPO / "tests" / "fixtures" / f"text_{language}.txt").read_text().strip()
    rng = make_rng(derive_seed(seed, "bench-adfgvx", language))
    square = random_square(rng)
    order = random_positions(rng, BENCH_KEY_LENGTH)
    return encrypt_text(text[:SYMBOLS_USED], square, order, AdfgvxKernels.default()), square, order


def timed_run(intermediate: str, data_dir: str, language: str, seed: int,
              iterations_per_step: int) -> float:
    """Wall seconds of one phase-2 run (K38 + K41); module level: used in worker processes."""
    kernels = AdfgvxKernels.default()
    table4 = load_table(Path(data_dir), language, 4)
    table1 = load_table(Path(data_dir), language, 1)
    start = time.perf_counter()
    initial = kernels.frequency_rank_key(intermediate, table1)
    kernels.search_substitution(intermediate, table4, initial, make_rng(seed),
                                Phase2Params(iterations_per_step=iterations_per_step))
    return time.perf_counter() - start


def timed_climb(cipher: str, length: int, seed: int) -> float:
    kernels = AdfgvxKernels.default()
    rng = make_rng(seed)
    initial = random_positions(rng, length)
    start = time.perf_counter()
    kernels.climb_order(initial, lambda q: kernels.transposition_score(cipher, q, 1.0), rng)
    return time.perf_counter() - start


def run(args: argparse.Namespace) -> dict[str, object]:
    lang = args.languages[0]
    data_dir = args.data_dir
    workers = args.workers
    kernels = AdfgvxKernels.default()
    table4 = load_table(data_dir, lang, 4)
    load_table(data_dir, lang, 1)
    cipher, square, order = synthetic(lang, args.seed)
    intermediate = kernels.untranspose(cipher, order)
    rng = make_rng(args.seed)

    results: dict[str, object] = {}
    results["untranspose_3466_per_s"] = rate(lambda: kernels.untranspose(cipher, order))
    results["transposition_score_per_s"] = rate(
        lambda: kernels.transposition_score(cipher, order, 1.0))
    climbs = {length: statistics.mean(timed_climb(cipher, length, args.seed + s)
                                      for s in range(5)) for length in CLIMB_LENGTHS}
    results["climb_seconds"] = {str(k): v for k, v in climbs.items()}
    results["decode_and_score_per_s"] = rate(lambda: kernels.symbol_score(
        kernels.polybius_decode(intermediate, square), table4, -60.0))
    results["mutate_substitution_per_s"] = rate(lambda: mutate_substitution(square, rng))

    t_short = timed_run(intermediate, str(data_dir), lang, args.seed, 60)
    ips = 6000 / t_short
    results["phase2_iterations_per_s"] = ips
    if args.quick:
        t_run = FULL_ITERATIONS / ips
        results["t_run_measured"] = None
    else:
        t_run = timed_run(intermediate, str(data_dir), lang, args.seed + 1, 600)
        results["t_run_measured"] = t_run
    results["t_run"] = t_run

    with cf.ProcessPoolExecutor(max_workers=workers) as pool:
        futures = [pool.submit(timed_run, intermediate, str(data_dir), lang,
                               args.seed + 10 + i, 60) for i in range(workers)]
        parallel = [f.result() for f in futures]
    t_parallel = statistics.mean(parallel)
    slowdown = t_parallel / t_short
    results["t_run_parallel_6k"] = t_parallel
    results["parallel_slowdown"] = slowdown

    # phase 1: L = 1..5 are bounded by the measured time of L = 6 (fewer, cheaper climbs)
    sum_t1 = sum(climbs[length] if length in climbs else climbs[min(CLIMB_LENGTHS)]
                 for length in range(1, 11))
    phase1 = RESTARTS * sum_t1 / workers  # §13.3: R · Σ t₁(L) / W
    per_round = CANDIDATES * len(LANGUAGES)
    batches = math.ceil(per_round / workers)
    rounds = math.ceil(MAX_RUNS / per_round)
    t_loaded = t_run * slowdown
    best = phase1 + batches * t_loaded
    worst = phase1 + rounds * batches * t_loaded
    results.update(projected_phase1_seconds=phase1, projected_best_seconds=best,
                   projected_worst_seconds=worst)
    return {
        "results": results,
        "pass": worst <= TARGET_SECONDS,
        "target_seconds": TARGET_SECONDS,
        "parameters": {"language": lang, "workers": workers, "quick": args.quick,
                       "seed": args.seed, "symbols": SYMBOLS_USED,
                       "key_length": BENCH_KEY_LENGTH, "restarts": RESTARTS,
                       "candidates": CANDIDATES, "languages_per_round": len(LANGUAGES),
                       "max_runs": MAX_RUNS, "repetitions": REPETITIONS},
        "environment": {"python": platform.python_version(),
                        "process_cpu_count": os.process_cpu_count(),
                        "cpu_model": cpu_model(), "platform": platform.platform(),
                        "numpy": importlib.metadata.version("numpy")},
        "timestamp": datetime.now().isoformat(timespec="seconds"),
    }


def cpu_model() -> str | None:
    try:
        for line in Path("/proc/cpuinfo").read_text().splitlines():
            if line.startswith("model name"):
                return line.split(":", 1)[1].strip()
    except OSError:
        pass
    return platform.processor() or None


def format_table(report: dict[str, object]) -> str:
    r: dict[str, object] = report["results"]  # type: ignore[assignment]
    p: dict[str, object] = report["parameters"]  # type: ignore[assignment]

    def num(key: str, fmt: str = "{:,.0f}") -> str:
        value = r[key]
        return "-" if value is None else fmt.format(value)

    climbs: dict[str, float] = r["climb_seconds"]  # type: ignore[assignment]
    lines = [
        f"ADFGVX benchmark ({p['language']}, workers {p['workers']}, seed {p['seed']})",
        f"1. untranspose 3 466 letters / s    {num('untranspose_3466_per_s')}",
        f"2. transposition_score / s          {num('transposition_score_per_s')}",
        "3. one climb, seconds (L = 6..10)   "
        + "  ".join(f"{k}: {v:.2f}" for k, v in climbs.items()),
        f"4. decode + symbol_score / s        {num('decode_and_score_per_s')}"
        f"   mutate_substitution / s {num('mutate_substitution_per_s')}",
        f"5. phase-2 iterations / s           {num('phase2_iterations_per_s')}",
        f"6. t_run (60 000 iterations)        {num('t_run', '{:.1f} s')}"
        + ("  (extrapolated, --quick)" if r["t_run_measured"] is None else ""),
        f"7. t_run,parallel (6 000 it.)       {num('t_run_parallel_6k', '{:.1f} s')}"
        f"   slowdown {num('parallel_slowdown', '{:.2f}')}x",
        f"8. projected phase 1 {num('projected_phase1_seconds', '{:.0f} s')}; full solve: "
        f"best {num('projected_best_seconds', '{:.0f} s')}, worst "
        f"{num('projected_worst_seconds', '{:.0f} s')} → "
        f"{'PASS' if report['pass'] else 'FAIL'} (target {TARGET_SECONDS:.0f} s)",
    ]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("--workers", type=positive_int, default=default_workers())
    parser.add_argument("--languages", type=parse_languages, default=("en",))
    parser.add_argument("--quick", action="store_true",
                        help="skip the full 60 000-iteration run (extrapolate)")
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--data-dir", type=Path, default=Path("data"))
    args = parser.parse_args(argv)
    try:
        import numpy  # noqa: F401 - answer QX06: the benchmark needs numpy
    except ImportError:
        print("Error: solve needs the package numpy (pip install .[adfgvx])", file=sys.stderr)
        return 2
    try:
        report = run(args)
    except NotImplementedError as exc:
        ref = kernel_for_stub(exc)
        if ref is None:
            raise
        error = KernelNotImplemented(ref.id, ref.function, ref.module)
        print(f"Error: {error}", file=sys.stderr)
        return error.exit_code
    except CodetheorieError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return exc.exit_code
    out_dir = REPO / "src" / "benchmarks" / "results"
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"bench-adfgvx-{datetime.now().strftime('%Y%m%d-%H%M%S')}.json"
    path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(format_table(report))
    print(f"Written: {path.relative_to(REPO)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
