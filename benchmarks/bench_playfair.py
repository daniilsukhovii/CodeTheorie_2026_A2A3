"""Benchmark of the Playfair kernels and projection of the full solve time (SPEC.md §12.4).

Usage: python -m benchmarks.bench_playfair [--workers N] [--languages en] [--quick] [--seed 1]

Needs the student kernels and data/ct2. Uses a SYNTHETIC ciphertext (fixture text, seeded
random square, the student's own encryption) — never the Opgave 2 file. Writes a table to
stdout and benchmarks/results/bench-<timestamp>.json.
"""

import argparse
import concurrent.futures as cf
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

from codetheorie.common.cli_common import default_workers, parse_languages, positive_int
from codetheorie.common.errors import CodetheorieError, KernelNotImplemented
from codetheorie.common.langdata import load_table
from codetheorie.common.rng import derive_seed, make_rng
from codetheorie.common.scoring import ngram_score
from codetheorie.kernels import kernel_for_stub
from codetheorie.playfair.attack import SearchParams, search_one
from codetheorie.playfair.cipher import decrypt_text, encrypt_prepared
from codetheorie.playfair.config import MAX_RUNS, NGRAM_N, SCORE_LETTERS
from codetheorie.playfair.mutations import mutate_key
from codetheorie.playfair.prepare import prepare_plaintext
from codetheorie.playfair.square import make_square, random_key

REPO = Path(__file__).resolve().parents[1]
TARGET_SECONDS = 1200.0  # [S C2]
REPETITIONS = 5
FULL_ITERATIONS = 300_000
SEARCH_ITERATIONS = 20_000  # 100 steps × 200
PARALLEL_ITERATIONS = 30_000  # 100 steps × 300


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


def synthetic_ciphertext(language: str, seed: int) -> str:
    text = (REPO / "tests" / "fixtures" / f"text_{language}.txt").read_text().strip()
    key = random_key(make_rng(derive_seed(seed, "bench", language)))
    return encrypt_prepared(make_square(key), prepare_plaintext(text[:3400]))


def timed_search(ciphertext: str, data_dir: str, language: str, seed: int,
                 iterations_per_step: int) -> float:
    """Wall seconds of one search_one (module level: used in worker processes)."""
    table = load_table(Path(data_dir), language, NGRAM_N)
    rng = make_rng(seed)
    start = time.perf_counter()
    search_one(ciphertext, table, random_key(rng), rng,
               SearchParams(iterations_per_step=iterations_per_step))
    return time.perf_counter() - start


def run(args: argparse.Namespace) -> dict[str, object]:
    lang = args.languages[0]
    data_dir = args.data_dir
    table = load_table(data_dir, lang, NGRAM_N)
    cipher = synthetic_ciphertext(lang, args.seed)
    prefix = cipher[:SCORE_LETTERS]
    rng = make_rng(args.seed)
    square = make_square(random_key(rng))
    plain = decrypt_text(square, prefix)
    key = square.key
    workers = args.workers

    results: dict[str, float | None] = {}
    results["decrypt_600_per_s"] = rate(lambda: decrypt_text(square, prefix))
    results["ngram_score_600_per_s"] = rate(lambda: ngram_score(plain, table))
    results["mutate_key_per_s"] = rate(lambda: mutate_key(key, rng))

    t_search = timed_search(cipher, str(data_dir), lang, args.seed, SEARCH_ITERATIONS // 100)
    ips = SEARCH_ITERATIONS / t_search
    results["search_iterations_per_s"] = ips
    if args.quick:
        t_run = FULL_ITERATIONS / ips
        results["t_run_measured"] = None
    else:
        t_run = timed_search(cipher, str(data_dir), lang, args.seed + 1, 3000)
        results["t_run_measured"] = t_run
    results["t_run"] = t_run

    t_single = PARALLEL_ITERATIONS / ips
    with cf.ProcessPoolExecutor(max_workers=workers) as pool:
        futures = [pool.submit(timed_search, cipher, str(data_dir), lang, args.seed + 10 + i,
                               PARALLEL_ITERATIONS // 100) for i in range(workers)]
        parallel = [f.result() for f in futures]
    t_parallel = statistics.mean(parallel)
    slowdown = t_parallel / t_single
    results["t_run_parallel_30k"] = t_parallel
    results["parallel_slowdown"] = slowdown

    t_loaded = t_run * slowdown
    best = math.ceil(6 / workers) * t_loaded
    worst = math.ceil(MAX_RUNS / workers) * t_loaded
    results["projected_best_seconds"] = best
    results["projected_worst_seconds"] = worst
    return {
        "results": results,
        "pass": worst <= TARGET_SECONDS,
        "target_seconds": TARGET_SECONDS,
        "parameters": {"language": lang, "workers": workers, "quick": args.quick,
                       "seed": args.seed, "score_letters": SCORE_LETTERS,
                       "max_runs": MAX_RUNS, "repetitions": REPETITIONS},
        "environment": {"python": platform.python_version(),
                        "process_cpu_count": os.process_cpu_count(),
                        "cpu_model": cpu_model(), "platform": platform.platform()},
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
    r: dict[str, float | None] = report["results"]  # type: ignore[assignment]
    p: dict[str, object] = report["parameters"]  # type: ignore[assignment]

    def num(key: str, fmt: str = "{:,.0f}") -> str:
        value = r[key]
        return "-" if value is None else fmt.format(value)

    lines = [
        f"Playfair benchmark ({p['language']}, workers {p['workers']}, seed {p['seed']})",
        f"1. decrypt_text 600 letters / s     {num('decrypt_600_per_s')}",
        f"2. ngram_score 600 letters / s      {num('ngram_score_600_per_s')}",
        f"3. mutate_key / s                   {num('mutate_key_per_s')}",
        f"4. search iterations / s            {num('search_iterations_per_s')}",
        f"5. t_run (300 000 iterations)       {num('t_run', '{:.1f} s')}"
        + ("  (extrapolated, --quick)" if r["t_run_measured"] is None else ""),
        f"6. t_run,parallel (30 000 it.)      {num('t_run_parallel_30k', '{:.1f} s')}"
        f"   slowdown {num('parallel_slowdown', '{:.2f}')}x",
        f"7. projected full solve: best {num('projected_best_seconds', '{:.0f} s')}, "
        f"worst {num('projected_worst_seconds', '{:.0f} s')} → "
        f"{'PASS' if report['pass'] else 'FAIL'} (target {TARGET_SECONDS:.0f} s)",
    ]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--workers", type=positive_int, default=default_workers())
    parser.add_argument("--languages", type=parse_languages, default=("en",))
    parser.add_argument("--quick", action="store_true", help="skip the full 300 000-iteration run")
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--data-dir", type=Path, default=Path("data"))
    args = parser.parse_args(argv)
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
    out_dir = REPO / "benchmarks" / "results"
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"bench-{datetime.now().strftime('%Y%m%d-%H%M%S')}.json"
    path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(format_table(report))
    print(f"Written: {path.relative_to(REPO)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
