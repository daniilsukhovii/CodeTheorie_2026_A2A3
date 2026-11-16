"""Generic round-based parallel runner (SPEC.md §3.9, §8.2-8.4).

Candidate tasks are given in index order, grouped into rounds (one task per group, e.g.
per language, per round). Which candidates form the *run sequence* depends only on the
results (never on timing), so the outcome is identical for every ``workers`` value:

- ``StopScope.ALL`` (default mode): a candidate of round r belongs to the sequence iff no
  round < r contains a success; the search stops at the end of the first such round.
- ``StopScope.GROUP`` (``--exhaustive``): a candidate of round r belongs to the sequence
  iff its group has no success in rounds < r; other groups continue round by round.

In both scopes the sequence holds at most ``max_tasks`` candidates (in index order).
Execution is speculative: up to ``workers`` candidates are in flight, chosen in index
order among those that are, or may still turn out to be, in the sequence. A candidate that
turns out not to be in it is cancelled or its result discarded; when the sequence is
complete, still-running workers are stopped with ``terminate_workers()`` (Python 3.14).
"""

import concurrent.futures as cf
import enum
import itertools
from collections import defaultdict
from collections.abc import Callable, Sequence
from concurrent.futures.process import BrokenProcessPool
from dataclasses import dataclass
from enum import StrEnum

from codetheorie.common.errors import CodetheorieError


class StopScope(StrEnum):
    ALL = "all"
    GROUP = "group"


@dataclass(frozen=True, slots=True)
class Task[P]:
    index: int
    round: int
    group: str
    payload: P


@dataclass(frozen=True, slots=True)
class RoundsOutcome[R]:
    results: list[R]  # results of the run sequence, in index order
    stop_round: int | None  # round after which the success condition held; None otherwise
    terminated: int  # submitted tasks that were cancelled, terminated or discarded


class RunInterrupted(Exception):
    """Ctrl-C during :func:`run_rounds`; carries the results completed so far."""

    def __init__(self, outcome: RoundsOutcome[object]) -> None:
        super().__init__("interrupted")
        self.outcome = outcome


class Status(enum.Enum):
    IN = "in"  # belongs to the run sequence
    OUT = "out"  # does not belong to it
    UNKNOWN = "unknown"  # depends on results that are not known yet


_PENDING = None  # marker in ``outcomes``: not complete


def classify[P](
    tasks: Sequence[Task[P]],
    outcomes: dict[int, bool],
    scope: StopScope,
    max_tasks: int | None,
) -> list[Status]:
    """Status of every candidate given the successes known so far.

    ``outcomes[index]`` is True/False for a completed task (success or not); a missing
    index means "not complete". Statuses are monotone: UNKNOWN only ever becomes IN or OUT.
    """
    statuses: list[Status] = []
    known: dict[str, bool] = defaultdict(bool)  # per group (or "" for scope ALL)
    possible: dict[str, bool] = defaultdict(bool)
    round_known: dict[str, bool] = defaultdict(bool)
    round_possible: dict[str, bool] = defaultdict(bool)
    count_in = 0
    count_maybe = 0
    current_round: int | None = None
    for task in tasks:
        if task.round != current_round:
            for key, value in round_known.items():
                known[key] = known[key] or value
            for key, value in round_possible.items():
                possible[key] = possible[key] or value
            round_known.clear()
            round_possible.clear()
            current_round = task.round
        key = "" if scope is StopScope.ALL else task.group
        if known[key] or (max_tasks is not None and count_in >= max_tasks):
            status = Status.OUT
        elif possible[key]:
            status = Status.UNKNOWN
        elif max_tasks is None or count_in + count_maybe < max_tasks:
            status = Status.IN
        else:
            status = Status.UNKNOWN
        result = outcomes.get(task.index, _PENDING)
        if status is Status.IN:
            count_in += 1
            if result is True:
                round_known[key] = True
            elif result is _PENDING:
                round_possible[key] = True
        elif status is Status.UNKNOWN:
            count_maybe += 1
            if result is not False:
                round_possible[key] = True
        statuses.append(status)
    return statuses


def _stop_round[P](
    tasks: Sequence[Task[P]], included: list[Task[P]], outcomes: dict[int, bool], scope: StopScope
) -> int | None:
    successes = [t for t in included if outcomes.get(t.index) is True]
    if scope is StopScope.ALL:
        return min((t.round for t in successes), default=None)
    first: dict[str, int] = {}
    for t in successes:
        first.setdefault(t.group, t.round)
    groups = {t.group for t in tasks}
    if groups and set(first) == groups:
        return max(first.values())
    return None


def run_rounds[P, R](
    tasks: Sequence[Task[P]],
    worker: Callable[[P], R],
    *,
    workers: int,
    is_success: Callable[[R], bool],
    scope: StopScope = StopScope.ALL,
    max_tasks: int | None = None,
    initializer: Callable[..., None] | None = None,
    initargs: tuple[object, ...] = (),
    on_result: Callable[[Task[P], R], None] | None = None,
    on_error: Callable[[Task[P], BaseException], R] | None = None,
) -> RoundsOutcome[R]:
    """Run the run sequence defined in the module docstring; see SPEC.md §8.4.

    ``workers == 1`` runs in-process (no pool, no initializer). ``on_error`` turns an
    exception of one task into a (failed, non-success) result; without it the exception
    propagates. Raises :class:`RunInterrupted` on KeyboardInterrupt.
    """
    if workers < 1:
        raise ValueError("workers must be >= 1")
    ordered = sorted(tasks, key=lambda t: t.index)
    if any(b.round < a.round for a, b in itertools.pairwise(ordered)):
        raise ValueError("task rounds must be non-decreasing in index order")
    position = {t.index: i for i, t in enumerate(ordered)}
    results: dict[int, R] = {}
    outcomes: dict[int, bool] = {}
    submitted: set[int] = set()

    def record(task: Task[P], result: R) -> None:
        results[task.index] = result
        outcomes[task.index] = bool(is_success(result))
        if on_result is not None:
            on_result(task, result)

    def execute_inline(task: Task[P]) -> R:
        try:
            return worker(task.payload)
        except Exception as exc:
            if on_error is None:
                raise
            return on_error(task, exc)

    def outcome(statuses: list[Status]) -> RoundsOutcome[R]:
        included = [t for t, s in zip(ordered, statuses, strict=True)
                    if s is Status.IN and t.index in results]
        discarded = sum(1 for t, s in zip(ordered, statuses, strict=True)
                        if s is not Status.IN and t.index in submitted)
        return RoundsOutcome(
            results=[results[t.index] for t in included],
            stop_round=_stop_round(ordered, included, outcomes, scope),
            terminated=discarded,
        )

    def finished(statuses: list[Status]) -> bool:
        return all(s is Status.OUT or (s is Status.IN and t.index in results)
                   for t, s in zip(ordered, statuses, strict=True))

    def next_candidates(statuses: list[Status]) -> list[Task[P]]:
        return [t for t, s in zip(ordered, statuses, strict=True)
                if s is not Status.OUT and t.index not in submitted]

    if workers == 1:
        try:
            while True:
                statuses = classify(ordered, outcomes, scope, max_tasks)
                if finished(statuses):
                    return outcome(statuses)
                task = next_candidates(statuses)[0]
                submitted.add(task.index)
                record(task, execute_inline(task))
        except KeyboardInterrupt:
            raise RunInterrupted(outcome(classify(ordered, outcomes, scope, max_tasks))) from None

    executor = cf.ProcessPoolExecutor(max_workers=workers, initializer=initializer,
                                      initargs=initargs)
    active: dict[cf.Future[R], Task[P]] = {}
    zombies: set[cf.Future[R]] = set()  # running futures whose task turned out to be OUT
    clean = False
    try:
        while True:
            statuses = classify(ordered, outcomes, scope, max_tasks)
            if finished(statuses):
                clean = not active and not zombies
                return outcome(statuses)
            for future, task in list(active.items()):
                if statuses[position[task.index]] is Status.OUT:
                    del active[future]
                    if not future.cancel():
                        zombies.add(future)
            for task in next_candidates(statuses):
                if len(active) + len(zombies) >= workers:
                    break
                submitted.add(task.index)
                active[executor.submit(worker, task.payload)] = task
            done, _ = cf.wait(set(active) | zombies, return_when=cf.FIRST_COMPLETED)
            for future in done:
                if future in zombies:
                    zombies.discard(future)
                    continue
                task = active.pop(future)
                try:
                    result = future.result()
                except BrokenProcessPool as exc:
                    raise CodetheorieError(f"a worker process died: {exc}") from exc
                except Exception as exc:
                    if on_error is None:
                        raise
                    result = on_error(task, exc)
                record(task, result)
    except KeyboardInterrupt:
        raise RunInterrupted(outcome(classify(ordered, outcomes, scope, max_tasks))) from None
    finally:
        if clean:
            executor.shutdown(wait=True)
        else:
            executor.terminate_workers()
