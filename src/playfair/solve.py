"""Orchestration of a full ``solve`` (SPEC.md §8).

Infrastructure only: it plans runs, starts processes, evaluates and selects results.
Every cryptanalytic step is a student kernel called through :class:`PlayfairKernels`.
"""

import functools
import hashlib
import math
import random
import time
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from pathlib import Path

from src.common.alphabet import PLAYFAIR25
from src.common.annealing import StepInfo
from src.common.errors import (
    CodetheorieError,
    InputError,
    KernelNotImplemented,
    UsageError,
)
from src.common.langdata import NGramTable, load_table, load_tables
from src.common.orchestration import (
    RoundsOutcome,
    RunInterrupted,
    StopScope,
    Task,
    run_rounds,
)
from src.common.progress import Progress, Stopwatch
from src.common.rng import derive_seed, make_rng
from src.kernels import KERNELS, kernel_for_stub
from src.playfair.attack import SearchParams
from src.playfair.check import ValidatedCiphertext, validate_ciphertext
from src.playfair.config import FILLER, FILLER_ERROR, NGRAM_N
from src.playfair.kernels import PlayfairKernels
from src.playfair.square import (
    KeywordGuess,
    Square,
    canonical_key,
    random_key,
    recognise_keyword,
)

PALMERSTON_KEY = "PALMERSTONBCDFGHIKQUVWXYZ"


@dataclass(frozen=True, slots=True)
class RunPayload:
    language: str
    restart: int
    seed: int
    ciphertext: str
    params: SearchParams
    data_dir: Path
    index: int = 0
    round: int = 0


@dataclass(frozen=True, slots=True)
class RunResult:
    index: int
    round: int
    language: str
    restart: int
    seed: int
    key: str
    key_canonical: str
    search_score: float  # best 600-letter sum (nats)
    full_sum: float
    full_avg: float
    full_ngrams: int
    solved: bool
    iterations: int
    accepted: int
    seconds: float
    plaintext: str  # full decryption (prepared form)
    status: str = "done"  # done | failed
    error: str = ""
    cpu_seconds: float = 0.0


@dataclass(frozen=True, slots=True)
class SolveConfig:
    ciphertext_path: Path
    languages: tuple[str, ...]
    max_runs: int
    threshold: float
    tie_margin: float
    seed: int
    seed_generated: bool
    workers: int
    params: SearchParams
    data_dir: Path
    out_dir: Path
    exhaustive: bool = False
    filler: str = FILLER  # K03/K20 filler letter (SPEC §7.5, change 02b)


@dataclass(frozen=True, slots=True)
class LanguageSummary:
    language: str
    runs: int
    solved_runs: int
    best: RunResult | None  # None: every run of this language failed (change 05)

    @property
    def failed(self) -> bool:
        return self.best is None


@dataclass(frozen=True, slots=True)
class SolveResult:
    config: SolveConfig
    ciphertext: ValidatedCiphertext
    ciphertext_sha256: str
    runs: list[RunResult]
    stop_round: int | None
    terminated: int
    languages: list[LanguageSummary]  # K10 order; then failed languages (config order)
    best: RunResult
    alternatives: list[RunResult]
    keyword: KeywordGuess
    clean_plaintext: str
    reencrypt_ok: bool
    wall_seconds: float
    cpu_seconds: float
    warnings: list[str] = field(default_factory=list)
    ct2_commit: str | None = None
    interrupted: bool = False

    @property
    def solved(self) -> bool:
        return any(r.solved for r in self.runs)


# ---------------------------------------------------------------------------- helpers

def square_of(key: str, kernels: PlayfairKernels) -> Square:
    """Square(key, K02(key)) through the kernel bundle."""
    return Square(key, kernels.letter_positions(key))


def step_count(params: SearchParams) -> int:
    return max(1, round(params.t0 / params.t_step))


def validate_params(cfg: SolveConfig) -> None:
    """SPEC §8.1 step 3: UsageError (exit 2) for invalid parameters."""
    p = cfg.params
    if not cfg.languages:
        raise UsageError("no language selected")
    if cfg.workers < 1:
        raise UsageError("--workers must be >= 1")
    if cfg.max_runs < 1:
        raise UsageError("--max-runs must be >= 1")
    if p.score_letters < 2 or p.score_letters % 2:
        raise UsageError(f"--score-letters must be an even number >= 2, got {p.score_letters}")
    if not (p.t0 > 0 and p.t_step > 0 and math.isfinite(p.t0) and math.isfinite(p.t_step)):
        raise UsageError("--t0 and --t-step must be positive")
    if round(p.t0 / p.t_step) < 1:
        raise UsageError(f"--t0 {p.t0} and --t-step {p.t_step} give round(t0 / t_step) = "
                         f"{round(p.t0 / p.t_step)} temperature steps; at least 1 is needed")
    if p.iterations_per_step < 1:
        raise UsageError("--iterations-per-step must be >= 1")
    if not math.isfinite(cfg.threshold):
        raise UsageError("--threshold must be a finite number")
    if not (cfg.tie_margin >= 0 and math.isfinite(cfg.tie_margin)):
        raise UsageError("--tie-margin must be >= 0")
    if len(cfg.filler) != 1 or cfg.filler not in PLAYFAIR25:
        raise UsageError(FILLER_ERROR)


# ------------------------------------------------------------------------- preflight

def _toy_score(state: int) -> float:
    return float(state)


def _toy_mutate(state: int, rng: random.Random) -> int:
    return 1 - state


def default_kernel_functions() -> dict[str, Callable[..., object]]:
    return {ref.function: ref.resolve() for ref in KERNELS}


def preflight(table: NGramTable, funcs: Mapping[str, Callable[..., object]] | None = None) -> None:
    """Call every kernel once, in SPEC §8.7 order; the first stub -> KernelNotImplemented.

    Only checks that the kernels run; any other exception is ignored here (the real run
    reports it).
    """
    f = funcs if funcs is not None else default_kernel_functions()
    key = PALMERSTON_KEY

    def square() -> Square:
        try:
            pos = f["letter_positions"](key)
        except Exception:  # noqa: BLE001 - any failure: use an empty map
            pos = {}
        return Square(key, pos)  # type: ignore[arg-type]

    calls: list[tuple[str, Callable[[], object]]] = [
        ("square_from_keyword", lambda: f["square_from_keyword"]("PALMERSTON")),
        ("letter_positions", lambda: f["letter_positions"](key)),
        ("prepare_plaintext", lambda: f["prepare_plaintext"]("AB", FILLER)),
        ("encrypt_digraph", lambda: f["encrypt_digraph"](square(), "S", "N")),
        ("decrypt_digraph", lambda: f["decrypt_digraph"](square(), "T", "R")),
        ("encrypt_prepared", lambda: f["encrypt_prepared"](square(), "SN")),
        ("decrypt_text", lambda: f["decrypt_text"](square(), "TR")),
        ("ngram_score", lambda: f["ngram_score"]("ABCDE", table)),
        ("average_ngram_score", lambda: f["average_ngram_score"]("ABCDE", table)),
        ("choose_language", lambda: f["choose_language"]({"en": -9.0, "nl": -10.0})),
        ("swap_letters", lambda: f["swap_letters"](key, 0, 1)),
        ("swap_rows", lambda: f["swap_rows"](key, 0, 1)),
        ("swap_columns", lambda: f["swap_columns"](key, 0, 1)),
        ("mutate_key", lambda: f["mutate_key"](key, make_rng(0))),
        ("accept", lambda: f["accept"](-1.0, 1.0, make_rng(0))),
        ("linear_schedule", lambda: f["linear_schedule"](0.46, 0.46, 1)),
        ("anneal", lambda: f["anneal"](0, _toy_score, _toy_mutate, [(0.46, 1)], make_rng(0))),
        ("search_one", lambda: f["search_one"](
            "MTTBBNESWHTLMPTCUSGNBRPSOX", table, key, make_rng(0),
            SearchParams(t0=0.46, t_step=0.46, iterations_per_step=1, score_letters=26))),
        ("clean_plaintext", lambda: f["clean_plaintext"]("LORDGRANVILXLESDINNERPARTY",
                                                         FILLER)),
    ]
    for _name, call in calls:
        try:
            call()
        except NotImplementedError as exc:
            ref = kernel_for_stub(exc)
            if ref is None:
                raise
            raise KernelNotImplemented(ref.id, ref.function, ref.module) from None
        except Exception:  # noqa: BLE001 - correctness is not checked here
            continue


# ------------------------------------------------------------------- plan and runs

def plan_runs(cfg: SolveConfig, ciphertext: str) -> list[Task[RunPayload]]:
    """Candidate grid: rounds 0 .. max_runs − 1 × languages, index = round·L + j (§8.2)."""
    tasks: list[Task[RunPayload]] = []
    n_lang = len(cfg.languages)
    for rnd in range(cfg.max_runs):
        for j, lang in enumerate(cfg.languages):
            index = rnd * n_lang + j
            if not cfg.exhaustive and index >= cfg.max_runs:
                return tasks
            seed = derive_seed(cfg.seed, "playfair", lang, rnd)
            payload = RunPayload(lang, rnd, seed, ciphertext, cfg.params, cfg.data_dir,
                                 index, rnd)
            tasks.append(Task(index, rnd, lang, payload))
    return tasks


def run_one(p: RunPayload, *, index: int, round: int, kernels: PlayfairKernels,
            threshold: float,
            on_step: Callable[[StepInfo], None] | None = None) -> RunResult:
    """Evaluate one run (§8.5): random start → K19 → full decryption → scores."""
    wall0 = time.perf_counter()
    cpu0 = time.process_time()
    table = load_table(p.data_dir, p.language, NGRAM_N)
    rng = make_rng(p.seed)
    initial = random_key(rng)
    res = kernels.search_one(p.ciphertext, table, initial, rng, p.params, on_step)
    key = res.best_state
    plaintext = kernels.decrypt_text(square_of(key, kernels), p.ciphertext, p.params.variant)
    full_sum = kernels.ngram_score(plaintext, table)
    full_avg = kernels.average_ngram_score(plaintext, table)
    return RunResult(
        index=index, round=round, language=p.language, restart=p.restart, seed=p.seed,
        key=key, key_canonical=canonical_key(key), search_score=res.best_score,
        full_sum=full_sum, full_avg=full_avg, full_ngrams=max(0, len(plaintext) - table.n + 1),
        solved=full_avg >= threshold, iterations=res.iterations, accepted=res.accepted,
        seconds=time.perf_counter() - wall0, plaintext=plaintext,
        cpu_seconds=time.process_time() - cpu0,
    )


def run_payload(p: RunPayload, *, kernels: PlayfairKernels, threshold: float,
                on_step: Callable[[StepInfo], None] | None = None) -> RunResult:
    """Worker entry point (module level, picklable through functools.partial)."""
    return run_one(p, index=p.index, round=p.round, kernels=kernels, threshold=threshold,
                   on_step=on_step)


def init_worker(data_dir: Path, languages: tuple[str, ...]) -> None:
    """Pool initializer: load the tables once per worker process (§8.3)."""
    load_tables(data_dir, languages, NGRAM_N)


def failed_result(task: Task[RunPayload], exc: BaseException) -> RunResult:
    p = task.payload
    nan = math.nan
    ref = kernel_for_stub(exc)
    message = (f"student kernel '{ref.function}' is not implemented yet" if ref is not None
               else f"{type(exc).__name__}: {exc}")
    return RunResult(task.index, task.round, p.language, p.restart, p.seed, "", "", nan, nan,
                     nan, 0, False, 0, 0, 0.0, "", status="failed", error=message)


# ------------------------------------------------------------------------ selection

def best_of(runs: list[RunResult]) -> RunResult:
    """Highest full_avg; ties -> lower index."""
    return min(runs, key=lambda r: (-r.full_avg, r.index))


def summarise_languages(runs: list[RunResult], languages: tuple[str, ...],
                        kernels: PlayfairKernels) -> list[LanguageSummary]:
    """Languages with a completed run in K10 order, then the languages whose runs all
    failed, in configuration order (no score, not passed to K10; SPEC §8.6, change 05)."""
    summaries: dict[str, LanguageSummary] = {}
    failed: list[LanguageSummary] = []
    for lang in languages:
        own = [r for r in runs if r.language == lang]
        done = [r for r in own if r.status == "done"]
        if done:
            summaries[lang] = LanguageSummary(lang, len(own), sum(r.solved for r in done),
                                              best_of(done))
        elif own:
            failed.append(LanguageSummary(lang, len(own), 0, None))
    order = kernels.choose_language({lang: s.best.full_avg for lang, s in summaries.items()
                                     if s.best is not None})
    return [summaries[lang] for lang in order] + failed


def alternatives_of(runs: list[RunResult], best: RunResult, margin: float) -> list[RunResult]:
    """[S D15], answer Q04: all runs within the margin, one per canonical key, sorted
    alphabetically by canonical key; [] if fewer than 2 distinct keys."""
    per_key: dict[str, RunResult] = {}
    for r in runs:
        if r.status != "done" or r.full_avg < best.full_avg - margin:
            continue
        current = per_key.get(r.key_canonical)
        if current is None or (-r.full_avg, r.index) < (-current.full_avg, current.index):
            per_key[r.key_canonical] = r
    if len(per_key) < 2:
        return []
    return [per_key[k] for k in sorted(per_key)]


def format_run_line(r: RunResult, done: int, planned: int, best: RunResult | None,
                    elapsed: float, *, speculative: bool = False) -> str:
    """Progress line of SPEC §8.6. ``done`` counts the completed runs of the run sequence;
    a speculative completion (not, or not yet, in the sequence) is labelled as such and
    does not get a run number (change 05)."""
    head = (f"[speculative · round {r.round}]" if speculative
            else f"[run {done}/{planned} · round {r.round}]")
    if r.status != "done":
        return f"{head} {r.language} restart {r.restart}  FAILED: {r.error}"
    best_part = f"best so far: {best.language} {best.full_avg:.3f}; " if best else ""
    return (f"{head} {r.language} restart {r.restart}  "
            f"avg {r.full_avg:.3f}  {'solved' if r.solved else 'not solved'}  "
            f"{r.seconds:.1f} s  ({best_part}elapsed {elapsed:.0f} s)")


def progress_line(r: RunResult, completed: Mapping[int, RunResult], sequence: frozenset[int],
                  planned: int, elapsed: float) -> str:
    """The progress line for the completion of ``r``: run number and "best so far" count
    only the completed runs whose index is in ``sequence`` (SPEC §8.6, change 05)."""
    in_sequence = [completed[i] for i in sorted(sequence) if i in completed]
    done = [x for x in in_sequence if x.status == "done"]
    return format_run_line(r, len(in_sequence), planned, best_of(done) if done else None,
                           elapsed, speculative=r.index not in sequence)


# ---------------------------------------------------------------------------- solve

def read_ciphertext(path: Path) -> tuple[ValidatedCiphertext, str]:
    from src.common.cli_common import read_text_file

    raw = read_text_file(path)
    return validate_ciphertext(raw), hashlib.sha256(path.read_bytes()).hexdigest()


def solve(cfg: SolveConfig, kernels: PlayfairKernels | None = None,
          progress: Progress | None = None,
          run_preflight: Callable[[NGramTable], None] | None = preflight) -> SolveResult:
    """Steps 1-8 of SPEC §8.1 (writing the files is done by the caller, §10.2)."""
    kernels = kernels if kernels is not None else PlayfairKernels.default()
    progress = progress if progress is not None else Progress()
    watch = Stopwatch().__enter__()

    ciphertext, digest = read_ciphertext(cfg.ciphertext_path)
    warnings = list(ciphertext.warnings)
    for w in warnings:
        progress.warn(w)
    suffix = (f" (generated; pass --seed {cfg.seed} to reproduce)" if cfg.seed_generated
              else "")
    progress.info(f"Seed: {cfg.seed}{suffix}")
    validate_params(cfg)
    if len(ciphertext.text) < cfg.params.score_letters:
        raise InputError(f"ciphertext has {len(ciphertext.text)} letters; solve needs at least "
                         f"{cfg.params.score_letters}")
    tables = load_tables(cfg.data_dir, cfg.languages, NGRAM_N)
    if run_preflight is not None:
        run_preflight(next(iter(tables.values())))

    tasks = plan_runs(cfg, ciphertext.text)
    on_step: Callable[[StepInfo], None] | None = None
    if progress.verbose and cfg.workers == 1:
        total = step_count(cfg.params)

        def on_step(info: StepInfo) -> None:
            progress.debug(f"step {info.step + 1}/{total}  T {info.temperature:.2f}  "
                           f"current {info.current_score:.1f}  best {info.best_score:.1f}")

    worker = functools.partial(run_payload, kernels=kernels, threshold=cfg.threshold,
                               on_step=on_step)
    completed: dict[int, RunResult] = {}

    def on_result(task: Task[RunPayload], r: RunResult, sequence: frozenset[int]) -> None:
        completed[r.index] = r
        progress.run_done(progress_line(r, completed, sequence, cfg.max_runs, watch.elapsed()))
        if r.status != "done":
            progress.warn(f"run {r.index} ({r.language} restart {r.restart}) failed: {r.error}")

    interrupted = False
    try:
        outcome: RoundsOutcome[RunResult] = run_rounds(
            tasks, worker, workers=cfg.workers, is_success=lambda r: r.solved,
            scope=StopScope.GROUP if cfg.exhaustive else StopScope.ALL,
            max_tasks=cfg.max_runs, initializer=init_worker,
            initargs=(cfg.data_dir, cfg.languages), on_result=on_result,
            on_error=failed_result,
        )
    except RunInterrupted as exc:
        interrupted = True
        outcome = exc.outcome  # type: ignore[assignment]
        progress.warn("interrupted; writing the results of the completed runs")

    runs = outcome.results
    if not any(r.status == "done" for r in runs):
        if interrupted:
            raise KeyboardInterrupt
        first = runs[0].error if runs else "no run was planned"
        raise CodetheorieError(f"no run completed successfully; first error: {first}")

    languages = summarise_languages(runs, cfg.languages, kernels)
    best = next(s.best for s in languages if s.best is not None)
    alternatives = alternatives_of(runs, best, cfg.tie_margin)
    best_square = square_of(best.key, kernels)
    try:
        reencrypt_ok = kernels.encrypt_prepared(best_square, best.plaintext,
                                                cfg.params.variant) == ciphertext.text
    except ValueError:
        reencrypt_ok = False
    if not reencrypt_ok:
        warnings.append("re-encryption of the best plaintext does not give the ciphertext "
                        "back (a bug in the cipher kernels)")
        progress.warn(warnings[-1])
    clean = kernels.clean_plaintext(best.plaintext, cfg.filler)
    keyword = recognise_keyword(best.key)
    watch.stop()
    cpu = watch.cpu + sum(r.cpu_seconds for r in runs) if cfg.workers > 1 else watch.cpu
    return SolveResult(
        config=cfg, ciphertext=ciphertext, ciphertext_sha256=digest, runs=runs,
        stop_round=outcome.stop_round, terminated=outcome.terminated, languages=languages,
        best=best, alternatives=alternatives, keyword=keyword, clean_plaintext=clean,
        reencrypt_ok=reencrypt_ok, wall_seconds=watch.wall, cpu_seconds=cpu,
        warnings=warnings, ct2_commit=tables[best.language].ct2_commit,
        interrupted=interrupted,
    )


__all__ = ["LanguageSummary", "RunPayload", "RunResult", "SolveConfig", "SolveResult",
           "alternatives_of", "best_of", "plan_runs", "preflight", "progress_line", "run_one",
           "solve", "summarise_languages"]
