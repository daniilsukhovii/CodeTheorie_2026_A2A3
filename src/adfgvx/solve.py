"""Orchestration of a full ADFGVX ``solve`` (SPEC_ADFGVX.md §4.9, §7.4-7.5, §9).

Infrastructure only: it plans the climbs and runs, starts processes, evaluates and selects
results. Every cryptanalytic step is a student kernel called through
:class:`AdfgvxKernels`. ``solve()`` does not import numpy (D30): the ``solve`` command of
``cli.py`` checks it before any work.

Phase 1: all ``|key_lengths| × R`` climbs run (``run_rounds`` with no success), so the
result set does not depend on ``--workers``; the selection is a deterministic function of
the results (D18). Phase 2: rounds of ``k_eff × Λ`` runs, stop at the end of the first round
with a solved run or after ``M`` runs (D19).
"""

import functools
import hashlib
import math
import random
import time
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from pathlib import Path

from src.adfgvx.check import ValidatedCiphertext, validate_ciphertext, verify_reencryption
from src.adfgvx.config import DIGITS, MIN_SOLVE_LETTERS, NGRAM_N
from src.adfgvx.kernels import AdfgvxKernels
from src.adfgvx.phase1 import Phase1Params
from src.adfgvx.phase2 import Phase2Params
from src.adfgvx.square import digit_cells, unused_digrams
from src.common.annealing import StepInfo
from src.common.cli_common import read_text_file
from src.common.errors import CodetheorieError, InputError, KernelNotImplemented, UsageError
from src.common.langdata import NGramTable, load_table, load_tables
from src.common.orchestration import RoundsOutcome, RunInterrupted, StopScope, Task, run_rounds
from src.common.order_search import random_positions
from src.common.progress import Progress, Stopwatch
from src.common.rng import derive_seed, make_rng
from src.common.transposition import MAX_KEY_LENGTH, Positions
from src.kernels import ALL_KERNELS, kernel_for_stub

SQ = "KZWR1F9B6CL5Q7JPGXEVY3AN8ODH02U4ISTM"  # square of [N] Ex. 1.8 (preflight input)
PREFLIGHT_INTERMEDIATE = "FGAGVDVFXADGXVDGXFFGVGGAAGXG"
PREFLIGHT_LETTER_DIGRAMS = frozenset({0, 1})  # SQ holds letters (K, Z) there; S05, §9.10


# --------------------------------------------------------------------- data types

@dataclass(frozen=True, slots=True)
class Phase1Payload:
    key_length: int
    restart: int
    seed: int
    ciphertext: str
    pair_weight: float


@dataclass(frozen=True, slots=True)
class Phase1Run:
    key_length: int
    restart: int
    seed: int
    initial: Positions
    positions: Positions
    score: float
    evaluations: int
    improvements: int
    seconds: float
    status: str = "done"  # done | failed
    error: str = ""
    cpu_seconds: float = 0.0  # process_time of the climb; not written to phase1.csv


@dataclass(frozen=True, slots=True)
class KeyLengthSummary:
    key_length: int
    restarts: int
    best: Phase1Run | None  # None: every restart failed


@dataclass(frozen=True, slots=True)
class Candidate:
    rank: int  # 0-based rank among the key lengths (§7.5)
    key_length: int
    positions: Positions
    phase1_score: float
    intermediate: str  # K24(ciphertext, positions), computed once (D32)


@dataclass(frozen=True, slots=True)
class Phase2Payload:
    candidate: Candidate
    language: str
    restart: int
    seed: int
    params: Phase2Params
    data_dir: Path
    threshold: float
    index: int
    round: int


@dataclass(frozen=True, slots=True)
class RunResult:
    index: int
    round: int
    candidate: int
    key_length: int
    positions: Positions
    language: str
    restart: int
    seed: int
    key: str  # the square found (36 symbols)
    search_score: float  # best K39 sum during the search (nats)
    full_sum: float  # K39 of plaintext
    full_avg: float  # K40 of plaintext = full_sum / full_ngrams (answer QX04)
    full_ngrams: int  # len(plaintext) - 3, the denominator of K40 (answer QX04)
    digits: int
    solved: bool
    iterations: int
    accepted: int
    seconds: float
    cpu_seconds: float
    plaintext: str  # K26 of the candidate's intermediate text with ``key``
    status: str = "done"
    error: str = ""


@dataclass(frozen=True, slots=True)
class SolveConfig:
    ciphertext_path: Path
    languages: tuple[str, ...]
    phase1: Phase1Params
    candidates: int
    phase2: Phase2Params
    max_runs: int
    threshold: float
    seed: int
    seed_generated: bool
    workers: int
    data_dir: Path
    out_dir: Path
    split_words: bool = False


@dataclass(frozen=True, slots=True)
class LanguageSummary:
    language: str
    runs: int
    solved_runs: int
    best: RunResult | None  # None: every run of this language failed


@dataclass(frozen=True, slots=True)
class SolveResult:
    config: SolveConfig
    ciphertext: ValidatedCiphertext
    ciphertext_sha256: str
    phase1_runs: list[Phase1Run]
    key_lengths: list[KeyLengthSummary]  # ranked, then key lengths without a result
    candidates: list[Candidate]
    runs: list[RunResult]
    stop_round: int | None
    terminated: int
    languages: list[LanguageSummary]  # K10 order, then failed languages
    best: RunResult
    reencrypt_ok: bool
    words: str | None
    unused_digrams: tuple[str, ...]  # of best's candidate intermediate text (answer QX17)
    digit_cells: tuple[str, ...]  # of best.key (answer QX17)
    phase1_seconds: float
    phase2_seconds: float
    wall_seconds: float
    cpu_seconds: float
    warnings: list[str] = field(default_factory=list)
    ct2_commit: str | None = None
    interrupted: bool = False

    @property
    def solved(self) -> bool:
        return any(r.solved for r in self.runs)


@dataclass(frozen=True, slots=True)
class Phase1Outcome:
    runs: list[Phase1Run]  # (key_length, restart) order
    key_lengths: list[KeyLengthSummary]
    candidates: list[Candidate]
    seconds: float


@dataclass(frozen=True, slots=True)
class Phase2Outcome:
    runs: list[RunResult]  # the run sequence, index order
    stop_round: int | None
    terminated: int
    seconds: float
    interrupted: bool


# ------------------------------------------------------------------ parameters

def validate_params(cfg: SolveConfig) -> None:
    """§9.1 step 3, §11.1: UsageError (exit 2) for an invalid parameter."""
    p1, p2 = cfg.phase1, cfg.phase2
    if not cfg.languages:
        raise UsageError("no language selected")
    if not p1.key_lengths or any(not 1 <= x <= MAX_KEY_LENGTH for x in p1.key_lengths):
        raise UsageError(f"--key-lengths must lie within 1-{MAX_KEY_LENGTH}")
    for name, value in (("--workers", cfg.workers), ("--restarts", p1.restarts),
                        ("--candidates", cfg.candidates), ("--max-runs", cfg.max_runs),
                        ("--iterations-per-step", p2.iterations_per_step)):
        if value < 1:
            raise UsageError(f"{name} must be >= 1")
    if not (math.isfinite(p2.t0) and math.isfinite(p2.t_step) and p2.t0 > 0
            and p2.t_step > 0):
        raise UsageError("--t0 and --t-step must be positive")
    if p2.t0 < p2.t_step:
        raise UsageError(f"--t0 ({p2.t0}) must be >= --t-step ({p2.t_step})")
    if not (math.isfinite(p2.digit_penalty) and p2.digit_penalty <= 0):
        raise UsageError("--digit-penalty must be <= 0")
    if not (math.isfinite(p1.pair_weight) and p1.pair_weight >= 0):
        raise UsageError("--pair-weight must be >= 0")
    if not math.isfinite(cfg.threshold):
        raise UsageError("--threshold must be a finite number")


def step_count(params: Phase2Params) -> int:
    return max(1, round(params.t0 / params.t_step))


# ------------------------------------------------------------------- preflight

def _constant_score(positions: Positions) -> float:
    return 0.0


def _toy_score(state: int) -> float:
    return float(state)


def _toy_mutate(state: int, rng: random.Random) -> int:
    return 1 - state


def default_kernel_functions() -> dict[str, Callable[..., object]]:
    return {ref.function: ref.resolve() for ref in ALL_KERNELS}


def preflight(table4: NGramTable, table1: NGramTable,
              funcs: Mapping[str, Callable[..., object]] | None = None) -> None:
    """§9.10: call every kernel used by Opgave 3 once, in order; the first stub ->
    KernelNotImplemented (exit 5). Correctness is not checked here."""
    f = funcs if funcs is not None else default_kernel_functions()
    p = (1, 2, 3, 4)
    calls: list[tuple[str, Callable[[], object]]] = [
        ("keyword_positions", lambda: f["keyword_positions"]("DEUTSCH")),
        ("column_lengths", lambda: f["column_lengths"](28, 10)),
        ("transpose", lambda: f["transpose"]("ADFG", (2, 1))),
        ("untranspose", lambda: f["untranspose"]("ADFG", (2, 1))),
        ("polybius_encode", lambda: f["polybius_encode"]("PRODUCTCIPHERS", SQ)),
        ("polybius_decode", lambda: f["polybius_decode"](PREFLIGHT_INTERMEDIATE, SQ)),
        ("digram_ioc", lambda: f["digram_ioc"]("ADADFG")),
        ("digram_pair_ioc", lambda: f["digram_pair_ioc"]("ADADFG")),
        ("transposition_score", lambda: f["transposition_score"]("ADADFG", (2, 1), 1.0)),
        ("swap_two_columns", lambda: f["swap_two_columns"](p, 0, 1)),
        ("move_one_column", lambda: f["move_one_column"](p, 0, 3)),
        ("swap_column_blocks", lambda: f["swap_column_blocks"](p, 0)),
        ("move_column_block", lambda: f["move_column_block"](p, 0, 2)),
        ("order_neighbours", lambda: f["order_neighbours"](p, make_rng(0))),
        ("climb_order", lambda: f["climb_order"](p, _constant_score, make_rng(0))),
        ("ngram_score", lambda: f["ngram_score"]("ABCDE", table4)),
        ("choose_language", lambda: f["choose_language"]({"en": -9.0, "nl": -10.0})),
        ("accept", lambda: f["accept"](-1.0, 1.0, make_rng(0))),
        ("linear_schedule", lambda: f["linear_schedule"](0.2, 0.2, 1)),
        ("anneal", lambda: f["anneal"](0, _toy_score, _toy_mutate, [(0.2, 1)], make_rng(0))),
        ("swap_symbols", lambda: f["swap_symbols"](SQ, 0, 1)),
        # K42 before K37/K41, which use its result (decision S05, D36)
        ("letter_digrams", lambda: f["letter_digrams"](PREFLIGHT_INTERMEDIATE)),
        ("mutate_substitution", lambda: f["mutate_substitution"](
            SQ, make_rng(0), PREFLIGHT_LETTER_DIGRAMS)),
        ("frequency_rank_key", lambda: f["frequency_rank_key"]("ADADFG", table1)),
        ("symbol_score", lambda: f["symbol_score"]("ABCD1EFGH", table4, -60.0)),
        ("symbol_average_score", lambda: f["symbol_average_score"]("ABCD1EFGH", table4, -60.0)),
        ("search_substitution", lambda: f["search_substitution"](
            PREFLIGHT_INTERMEDIATE, table4, SQ, make_rng(0),
            Phase2Params(t0=0.2, t_step=0.2, iterations_per_step=1))),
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


# --------------------------------------------------------------------- phase 1

def order_score(positions: Positions, *, transposition_score: Callable[..., float],
                ciphertext: str, pair_weight: float) -> float:
    """The score passed to K35: K29 bound to the ciphertext and λ (picklable via partial)."""
    return transposition_score(ciphertext, positions, pair_weight)


def plan_phase1(cfg: SolveConfig, ciphertext: str) -> list[Task[Phase1Payload]]:
    """§9.3: index = restart · |key_lengths| + position of L; round = restart."""
    lengths = cfg.phase1.key_lengths
    tasks: list[Task[Phase1Payload]] = []
    for restart in range(cfg.phase1.restarts):
        for pos, length in enumerate(lengths):
            seed = derive_seed(cfg.seed, "adfgvx", "phase1", length, restart)
            payload = Phase1Payload(length, restart, seed, ciphertext, cfg.phase1.pair_weight)
            tasks.append(Task(restart * len(lengths) + pos, restart, f"L{length}", payload))
    return tasks


def run_phase1_one(p: Phase1Payload, *, kernels: AdfgvxKernels) -> Phase1Run:
    """One climb (§9.3): random initial order from the derived seed, then K35."""
    start = time.perf_counter()
    cpu0 = time.process_time()
    rng = make_rng(p.seed)
    initial = random_positions(rng, p.key_length)
    score = functools.partial(order_score, transposition_score=kernels.transposition_score,
                              ciphertext=p.ciphertext, pair_weight=p.pair_weight)
    res = kernels.climb_order(initial, score, rng)
    return Phase1Run(p.key_length, p.restart, p.seed, initial, tuple(res.positions),
                     float(res.score), res.evaluations, res.improvements,
                     time.perf_counter() - start, cpu_seconds=time.process_time() - cpu0)


def _error_text(exc: BaseException) -> str:
    ref = kernel_for_stub(exc)
    return (f"student kernel '{ref.function}' is not implemented yet" if ref is not None
            else f"{type(exc).__name__}: {exc}")


def phase1_failed(task: Task[Phase1Payload], exc: BaseException) -> Phase1Run:
    p = task.payload
    return Phase1Run(p.key_length, p.restart, p.seed, (), (), math.nan, 0, 0, 0.0,
                     status="failed", error=_error_text(exc))


def best_climb(runs: list[Phase1Run]) -> Phase1Run | None:
    """Highest score among the completed climbs; ties -> lower restart (D18)."""
    done = [r for r in runs if r.status == "done"]
    return min(done, key=lambda r: (-r.score, r.restart)) if done else None


def select_candidates(runs: list[Phase1Run], k: int, ciphertext: str,
                      kernels: AdfgvxKernels,
                      key_lengths: tuple[int, ...] | None = None,
                      ) -> tuple[list[KeyLengthSummary], list[Candidate]]:
    """§7.5: best climb per L; key lengths ranked by that score (ties: smaller L); the
    k_eff = min(k, ranked) best become candidates with their intermediate text (K24)."""
    lengths = key_lengths if key_lengths is not None else tuple(
        dict.fromkeys(r.key_length for r in runs))
    summaries = []
    for length in lengths:
        own = [r for r in runs if r.key_length == length]
        summaries.append(KeyLengthSummary(length, len(own), best_climb(own)))
    ranked = sorted((s for s in summaries if s.best is not None),
                    key=lambda s: (-s.best.score, s.key_length))  # type: ignore[union-attr]
    unranked = [s for s in summaries if s.best is None]
    candidates = []
    for rank, s in enumerate(ranked[:k]):
        assert s.best is not None
        candidates.append(Candidate(rank, s.key_length, s.best.positions, s.best.score,
                                    kernels.untranspose(ciphertext, s.best.positions)))
    return ranked + unranked, candidates


def phase1_line(length: int, runs: list[Phase1Run], elapsed: float) -> str:
    best = best_climb(runs)
    head = f"[phase 1] L = {length}: {len(runs)} restarts, "
    if best is None:
        return head + f"all failed  elapsed {elapsed:.1f} s"
    return head + f"best {best.score:.6f} (restart {best.restart})  elapsed {elapsed:.1f} s"


def run_phase1(cfg: SolveConfig, ciphertext: str, kernels: AdfgvxKernels,
               progress: Progress) -> Phase1Outcome:
    """Phase 1 (§7.4, §9.3): all climbs, then the selection of §7.5."""
    watch = Stopwatch().__enter__()
    tasks = plan_phase1(cfg, ciphertext)
    by_length: dict[int, list[Phase1Run]] = {x: [] for x in cfg.phase1.key_lengths}

    def on_result(task: Task[Phase1Payload], r: Phase1Run, sequence: frozenset[int]) -> None:
        own = by_length[r.key_length]
        own.append(r)
        if r.status != "done":
            progress.warn(f"phase 1 climb L = {r.key_length} restart {r.restart} failed: "
                          f"{r.error}")
        if len(own) == cfg.phase1.restarts:
            progress.info(phase1_line(r.key_length, own, watch.elapsed()))

    worker = functools.partial(run_phase1_one, kernels=kernels)
    try:
        outcome: RoundsOutcome[Phase1Run] = run_rounds(
            tasks, worker, workers=cfg.workers, is_success=lambda r: False,
            scope=StopScope.ALL, max_tasks=None, on_result=on_result, on_error=phase1_failed)
    except RunInterrupted:
        raise KeyboardInterrupt from None  # §11.3: in phase 1 nothing is written
    runs = sorted(outcome.results, key=lambda r: (r.key_length, r.restart))
    if not any(r.status == "done" for r in runs):
        first = runs[0].error if runs else "no climb was planned"
        raise CodetheorieError(f"phase 1: no climb completed successfully; first error: "
                               f"{first}")
    key_lengths, candidates = select_candidates(runs, cfg.candidates, ciphertext, kernels,
                                                cfg.phase1.key_lengths)
    progress.info("Candidates for phase 2: " + ", ".join(
        f"L = {c.key_length} ({c.phase1_score:.6f})" for c in candidates))
    watch.stop()
    return Phase1Outcome(runs, key_lengths, candidates, watch.wall)


# --------------------------------------------------------------------- phase 2

def plan_phase2(cfg: SolveConfig, candidates: list[Candidate]) -> list[Task[Phase2Payload]]:
    """§9.4: index = round · (k_eff · Λ) + rank · Λ + j; cut at index < M."""
    langs = cfg.languages
    per_round = len(candidates) * len(langs)
    tasks: list[Task[Phase2Payload]] = []
    if per_round == 0:
        return tasks
    for rnd in range(math.ceil(cfg.max_runs / per_round)):
        for cand in candidates:
            for j, lang in enumerate(langs):
                index = rnd * per_round + cand.rank * len(langs) + j
                if index >= cfg.max_runs:
                    return tasks
                seed = derive_seed(cfg.seed, "adfgvx", "phase2", cand.key_length, lang, rnd)
                payload = Phase2Payload(cand, lang, rnd, seed, cfg.phase2, cfg.data_dir,
                                        cfg.threshold, index, rnd)
                tasks.append(Task(index, rnd, f"L{cand.key_length}-{lang}", payload))
    return tasks


def run_phase2_one(p: Phase2Payload, *, kernels: AdfgvxKernels,
                   on_step: Callable[[StepInfo], None] | None = None) -> RunResult:
    """One phase-2 run (§9.5), in the worker."""
    wall0 = time.perf_counter()
    cpu0 = time.process_time()
    table4 = load_table(p.data_dir, p.language, NGRAM_N)
    table1 = load_table(p.data_dir, p.language, 1)
    rng = make_rng(p.seed)
    cand = p.candidate
    initial = kernels.frequency_rank_key(cand.intermediate, table1)
    res = kernels.search_substitution(cand.intermediate, table4, initial, rng, p.params,
                                      on_step)
    key = res.best_state
    plain = kernels.polybius_decode(cand.intermediate, key)
    full_sum = kernels.symbol_score(plain, table4, p.params.digit_penalty)
    try:
        full_avg = kernels.symbol_average_score(plain, table4, p.params.digit_penalty)
    except ValueError:
        full_avg = -math.inf  # D28: never solved
    return RunResult(
        index=p.index, round=p.round, candidate=cand.rank, key_length=cand.key_length,
        positions=cand.positions, language=p.language, restart=p.restart, seed=p.seed,
        key=key, search_score=res.best_score, full_sum=full_sum, full_avg=full_avg,
        full_ngrams=len(plain) - 3, digits=sum(1 for c in plain if c in DIGITS),
        solved=full_avg >= p.threshold, iterations=res.iterations, accepted=res.accepted,
        seconds=time.perf_counter() - wall0, cpu_seconds=time.process_time() - cpu0,
        plaintext=plain)


def init_worker(data_dir: Path, languages: tuple[str, ...]) -> None:
    """Pool initializer: load the 4-gram and 1-gram tables once per process (§9.4)."""
    load_tables(data_dir, languages, NGRAM_N)
    load_tables(data_dir, languages, 1)


def phase2_failed(task: Task[Phase2Payload], exc: BaseException) -> RunResult:
    p = task.payload
    nan = math.nan
    c = p.candidate
    return RunResult(p.index, p.round, c.rank, c.key_length, c.positions, p.language,
                     p.restart, p.seed, "", nan, nan, nan, 0, 0, False, 0, 0, 0.0, 0.0, "",
                     status="failed", error=_error_text(exc))


def best_of(runs: list[RunResult]) -> RunResult:
    """Highest full_avg; ties -> lower index (§9.6)."""
    return min(runs, key=lambda r: (-r.full_avg, r.index))


def summarise_languages(runs: list[RunResult], languages: tuple[str, ...],
                        kernels: AdfgvxKernels) -> list[LanguageSummary]:
    """Languages with a completed run in K10 order, then the languages whose runs all
    failed, in configuration order (§9.6)."""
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


def format_run_line(r: RunResult, done: int, planned: int, best: RunResult | None,
                    elapsed: float, *, speculative: bool = False) -> str:
    """Phase-2 progress line (§9.6), as SPEC.md §8.6."""
    head = (f"[speculative · round {r.round}]" if speculative
            else f"[run {done}/{planned} · round {r.round}]")
    what = f"L {r.key_length} {r.language} restart {r.restart}"
    if r.status != "done":
        return f"{head} {what}  FAILED: {r.error}"
    best_part = (f"best so far: L {best.key_length} {best.language} {best.full_avg:.3f}; "
                 if best else "")
    return (f"{head} {what}  avg {r.full_avg:.3f}  {'solved' if r.solved else 'not solved'}"
            f"  {r.seconds:.1f} s  ({best_part}elapsed {elapsed:.0f} s)")


def progress_line(r: RunResult, completed: Mapping[int, RunResult], sequence: frozenset[int],
                  planned: int, elapsed: float) -> str:
    in_sequence = [completed[i] for i in sorted(sequence) if i in completed]
    done = [x for x in in_sequence if x.status == "done"]
    return format_run_line(r, len(in_sequence), planned, best_of(done) if done else None,
                           elapsed, speculative=r.index not in sequence)


def run_phase2(cfg: SolveConfig, candidates: list[Candidate], kernels: AdfgvxKernels,
               progress: Progress) -> Phase2Outcome:
    """Phase 2 (§9.4-9.6): the round-based run sequence of run_rounds."""
    watch = Stopwatch().__enter__()
    tasks = plan_phase2(cfg, candidates)
    on_step: Callable[[StepInfo], None] | None = None
    if progress.verbose and cfg.workers == 1:
        total = step_count(cfg.phase2)

        def on_step(info: StepInfo) -> None:
            progress.debug(f"step {info.step + 1}/{total}  T {info.temperature:.2f}  "
                           f"current {info.current_score:.1f}  best {info.best_score:.1f}")

    worker = functools.partial(run_phase2_one, kernels=kernels, on_step=on_step)
    completed: dict[int, RunResult] = {}

    def on_result(task: Task[Phase2Payload], r: RunResult, sequence: frozenset[int]) -> None:
        completed[r.index] = r
        progress.run_done(progress_line(r, completed, sequence, len(tasks), watch.elapsed()))
        if r.status != "done":
            progress.warn(f"run {r.index} (L {r.key_length} {r.language} restart "
                          f"{r.restart}) failed: {r.error}")

    interrupted = False
    try:
        outcome: RoundsOutcome[RunResult] = run_rounds(
            tasks, worker, workers=cfg.workers, is_success=lambda r: r.solved,
            scope=StopScope.ALL, max_tasks=cfg.max_runs, initializer=init_worker,
            initargs=(cfg.data_dir, cfg.languages), on_result=on_result,
            on_error=phase2_failed)
    except RunInterrupted as exc:
        interrupted = True
        outcome = exc.outcome  # type: ignore[assignment]
        progress.warn("interrupted; writing the results of the completed runs")
    watch.stop()
    return Phase2Outcome(outcome.results, outcome.stop_round, outcome.terminated, watch.wall,
                         interrupted)


# ----------------------------------------------------------------------- solve

def read_ciphertext(path: Path) -> tuple[ValidatedCiphertext, str]:
    raw = read_text_file(path)
    return validate_ciphertext(raw), hashlib.sha256(path.read_bytes()).hexdigest()


def split_words(plaintext: str) -> str:
    """The heuristic word split (§9.8, answer QX05); wordninja is imported only here."""
    import wordninja  # optional dependency, checked by the CLI (§9.1 step 0)

    return " ".join(wordninja.split(plaintext))


def solve(cfg: SolveConfig, kernels: AdfgvxKernels | None = None,
          progress: Progress | None = None,
          run_preflight: Callable[[NGramTable, NGramTable], None] | None = preflight,
          ) -> SolveResult:
    """Steps 1-9 of §9.1 (step 0 is the CLI's; writing the files is the caller's, §11.2)."""
    kernels = kernels if kernels is not None else AdfgvxKernels.default()
    progress = progress if progress is not None else Progress()
    watch = Stopwatch().__enter__()

    ciphertext, digest = read_ciphertext(cfg.ciphertext_path)
    warnings = list(ciphertext.warnings)
    for w in warnings:
        progress.warn(w)
    if len(ciphertext.text) < MIN_SOLVE_LETTERS:
        raise InputError(f"the ciphertext has {len(ciphertext.text)} letters; solve needs at "
                         f"least {MIN_SOLVE_LETTERS} ({MIN_SOLVE_LETTERS // 2} symbols)")
    suffix = (f" (generated; pass --seed {cfg.seed} to reproduce)" if cfg.seed_generated
              else "")
    progress.info(f"Seed: {cfg.seed}{suffix}")
    validate_params(cfg)
    tables4 = load_tables(cfg.data_dir, cfg.languages, NGRAM_N)
    tables1 = load_tables(cfg.data_dir, cfg.languages, 1)
    if run_preflight is not None:
        first = cfg.languages[0]
        run_preflight(tables4[first], tables1[first])

    phase1 = run_phase1(cfg, ciphertext.text, kernels, progress)
    phase2 = run_phase2(cfg, phase1.candidates, kernels, progress)
    runs = phase2.runs
    if not any(r.status == "done" for r in runs):
        if phase2.interrupted:
            raise KeyboardInterrupt
        first_error = runs[0].error if runs else "no run was planned"
        raise CodetheorieError(f"no phase-2 run completed successfully; first error: "
                               f"{first_error}")

    languages = summarise_languages(runs, cfg.languages, kernels)
    best = next(s.best for s in languages if s.best is not None)
    mismatch = verify_reencryption(best.plaintext, best.key, best.positions, ciphertext.text,
                                   kernels)
    if mismatch is not None:
        warnings.append(f"re-encryption of the best plaintext does not give the ciphertext "
                        f"back (first mismatch at letter {mismatch}; a bug in the kernels)")
        progress.warn(warnings[-1])
    words = split_words(best.plaintext) if cfg.split_words else None
    intermediate = next(c.intermediate for c in phase1.candidates if c.rank == best.candidate)
    watch.stop()
    cpu = watch.cpu
    if cfg.workers > 1:  # CPU time of the climbs and runs done in other processes
        cpu += sum(r.cpu_seconds for r in runs) + sum(r.cpu_seconds for r in phase1.runs)
    return SolveResult(
        config=cfg, ciphertext=ciphertext, ciphertext_sha256=digest,
        phase1_runs=phase1.runs, key_lengths=phase1.key_lengths,
        candidates=phase1.candidates, runs=runs, stop_round=phase2.stop_round,
        terminated=phase2.terminated, languages=languages, best=best,
        reencrypt_ok=mismatch is None, words=words,
        unused_digrams=unused_digrams(intermediate), digit_cells=digit_cells(best.key),
        phase1_seconds=phase1.seconds, phase2_seconds=phase2.seconds,
        wall_seconds=watch.wall, cpu_seconds=cpu, warnings=warnings,
        ct2_commit=tables4[best.language].ct2_commit, interrupted=phase2.interrupted)


__all__ = ["Candidate", "KeyLengthSummary", "LanguageSummary", "Phase1Payload", "Phase1Run",
           "Phase2Payload", "RunResult", "SolveConfig", "SolveResult", "best_of",
           "plan_phase1", "plan_phase2", "preflight", "progress_line", "run_phase1",
           "run_phase1_one", "run_phase2", "run_phase2_one", "select_candidates", "solve",
           "summarise_languages"]
