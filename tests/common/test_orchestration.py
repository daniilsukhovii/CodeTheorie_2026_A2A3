"""run_rounds: stop rules, determinism, failures, exhaustive mode (SPEC §8.4, §11.12)."""

import os

import pytest

from src.common.errors import CodetheorieError
from src.common.orchestration import RunInterrupted, StopScope, Task, classify, run_rounds
from tests import fakes

GROUPS = ("a", "b", "c")


def grid(successes: dict[tuple[str, int], bool], rounds: int, max_tasks: int | None = None,
         *, sleep: bool = False) -> list[Task[tuple[str, int, bool, float]]]:
    tasks = []
    for r in range(rounds):
        for j, g in enumerate(GROUPS):
            index = r * len(GROUPS) + j
            if max_tasks is not None and index >= max_tasks:
                break
            delay = 0.01 * ((index * 7) % 5) if sleep else 0.0
            tasks.append(Task(index, r, g, (g, r, successes.get((g, r), False), delay)))
    return tasks


def run(tasks: list[Task[tuple[str, int, bool, float]]], workers: int, scope: StopScope,
        max_tasks: int | None, worker: object = fakes.outcome_worker) -> tuple[list, int | None]:
    out = run_rounds(tasks, worker, workers=workers, is_success=fakes.is_success,  # type: ignore[arg-type]
                     scope=scope, max_tasks=max_tasks,
                     on_error=lambda t, e: (t.group, t.round, False))
    return out.results, out.stop_round


def test_default_mode_stops_after_first_round_with_success() -> None:
    tasks = grid({("b", 1): True, ("a", 3): True}, rounds=5)
    results, stop = run(tasks, 1, StopScope.ALL, None)
    assert stop == 1
    assert results == [(g, r, (g, r) == ("b", 1)) for r in (0, 1) for g in GROUPS]


def test_default_mode_without_success_runs_everything_up_to_max() -> None:
    tasks = grid({}, rounds=5, max_tasks=8)
    results, stop = run(tasks, 1, StopScope.ALL, 8)
    assert stop is None and len(results) == 8
    assert results[-1] == ("b", 2, False)


def test_every_group_has_a_run_even_if_round_0_is_solved() -> None:
    results, stop = run(grid({("a", 0): True}, rounds=4), 1, StopScope.ALL, None)
    assert stop == 0 and [r[0] for r in results] == list(GROUPS)


def test_exhaustive_mode_solved_group_gets_no_more_runs() -> None:
    tasks = grid({("a", 0): True, ("c", 2): True, ("b", 4): True}, rounds=10)
    results, stop = run(tasks, 1, StopScope.GROUP, None)
    runs = [(g, r) for g, r, _ in results]
    assert [r for g, r in runs if g == "a"] == [0]
    assert [r for g, r in runs if g == "c"] == [0, 1, 2]
    assert [r for g, r in runs if g == "b"] == [0, 1, 2, 3, 4]
    assert stop == 4  # round of the last group's first success


def test_exhaustive_mode_respects_max_runs_in_round_order() -> None:
    tasks = grid({("a", 0): True}, rounds=10)
    results, stop = run(tasks, 1, StopScope.GROUP, 7)
    assert stop is None and len(results) == 7
    assert [(g, r) for g, r, _ in results] == [
        ("a", 0), ("b", 0), ("c", 0), ("b", 1), ("c", 1), ("b", 2), ("c", 2)]


@pytest.mark.parametrize("scope", [StopScope.ALL, StopScope.GROUP])
@pytest.mark.parametrize("max_tasks", [None, 7, 12])
def test_results_independent_of_workers(scope: StopScope, max_tasks: int | None) -> None:
    successes = {("b", 1): True, ("a", 2): True, ("c", 3): True}
    tasks = grid(successes, rounds=12, sleep=True)
    one = run(tasks, 1, scope, max_tasks)
    three = run(tasks, 3, scope, max_tasks)
    assert one == three


def test_failed_task_is_a_non_success_result() -> None:
    tasks = grid({("a", 1): True}, rounds=3)
    results, stop = run(tasks, 1, StopScope.ALL, None, worker=fakes.failing_worker)
    assert ("b", 0, False) in results and stop == 1
    results3, stop3 = run(tasks, 3, StopScope.ALL, None, worker=fakes.failing_worker)
    assert (results3, stop3) == (results, stop)


def test_failure_without_on_error_propagates() -> None:
    with pytest.raises(RuntimeError, match="boom"):
        run_rounds(grid({}, rounds=1), fakes.failing_worker, workers=1,
                   is_success=fakes.is_success)


def _timed_grid(sleeps: dict[int, float], successes: dict[int, bool],
                rounds: int) -> list[Task[tuple[str, int, bool, float]]]:
    """A grid over GROUPS where task ``i`` sleeps ``sleeps[i]`` seconds (default 0)."""
    return [Task(r * len(GROUPS) + j, r, g,
                 (g, r, successes.get(r * len(GROUPS) + j, False),
                  sleeps.get(r * len(GROUPS) + j, 0.0)))
            for r in range(rounds) for j, g in enumerate(GROUPS)]


def test_terminated_counts_discarded_speculative_tasks() -> None:
    """SPEC §3.9/§8.4: task 2 sleeps 1.5 s and succeeds; the round-1 tasks sleep 30 s.
    While task 2 runs, a and b of round 0 have failed, so round 1 is still possible and
    at least one round-1 task is submitted speculatively; when task 2 succeeds it is
    discarded and terminated."""
    sleeps = {2: 1.5} | {i: 30.0 for i in range(3, 9)}
    tasks = _timed_grid(sleeps, {2: True}, rounds=3)
    out = run_rounds(tasks, fakes.outcome_worker, workers=3, is_success=fakes.is_success)
    assert out.stop_round == 0 and len(out.results) == 3
    assert out.terminated >= 1
    single = run_rounds(_timed_grid({}, {2: True}, rounds=3), fakes.outcome_worker,
                        workers=1, is_success=fakes.is_success)
    assert single.terminated == 0


def test_on_result_reports_the_run_sequence() -> None:
    """SPEC §8.6 (AUD-19): ``on_result`` gets the indices of the completed tasks in the
    run sequence. Task 2 sleeps 1.5 s, so task 3 (round 1) completes while round 0 is
    open: it is speculative, and then discarded because task 2 succeeds."""
    seen: list[tuple[int, bool]] = []
    tasks = _timed_grid({2: 1.5} | {i: 30.0 for i in range(4, 9)}, {2: True}, rounds=3)
    out = run_rounds(tasks, fakes.outcome_worker, workers=3, is_success=fakes.is_success,
                     on_result=lambda t, r, seq: seen.append((t.index, t.index in seq)))
    assert len(out.results) == 3
    assert (3, False) in seen
    assert {i for i, in_seq in seen if in_seq} == {0, 1, 2}


def test_keyboard_interrupt_inline_keeps_completed_results() -> None:
    """SPEC §8.4 (AUD-17a): KeyboardInterrupt in run 1 with workers = 1 → RunInterrupted
    carrying run 0."""
    def worker(payload: tuple[str, int, bool, float]) -> tuple[str, int, bool]:
        if payload[0] == "b":
            raise KeyboardInterrupt
        return fakes.outcome_worker(payload)

    with pytest.raises(RunInterrupted) as info:
        run_rounds(grid({}, rounds=2), worker, workers=1, is_success=fakes.is_success)
    assert info.value.outcome.results == [("a", 0, False)]


def _ctrl_c_tasks(action: str) -> list[Task[tuple[str, int, int, str]]]:
    pid = os.getpid()
    return [Task(0, 0, "a", ("a", 0, pid, "")), Task(1, 0, "b", ("b", 0, pid, "")),
            Task(2, 0, "c", ("c", 0, pid, action))]


def test_workers_ignore_sigint_and_run_the_initializer() -> None:
    """SPEC §8.3/§8.4 (AUD-18): pool workers ignore SIGINT; the caller's initializer
    still runs in every worker."""
    tasks = [Task(i, 0, "g", i) for i in range(2)]
    out = run_rounds(tasks, fakes.sigint_report_worker, workers=2,
                     is_success=lambda r: False, initializer=fakes.set_marker,
                     initargs=("marked",))
    assert out.results == [(True, "marked"), (True, "marked")]


@pytest.mark.parametrize("action", ["interrupt", "interrupt-die"])
def test_ctrl_c_with_workers_gives_run_interrupted(action: str) -> None:
    """SPEC §8.4 (AUD-18): a Ctrl-C (SIGINT to the main process) while a worker runs →
    RunInterrupted with the completed runs, also when the worker dies afterwards
    (BrokenProcessPool after the interrupt)."""
    with pytest.raises(RunInterrupted) as info:
        run_rounds(_ctrl_c_tasks(action), fakes.ctrl_c_worker, workers=3,
                   is_success=fakes.is_success)
    assert info.value.outcome.results == [("a", 0, False), ("b", 0, False)]


def test_dead_worker_without_interrupt_is_an_error() -> None:
    """A worker that dies without a Ctrl-C is still an internal error (exit 10)."""
    with pytest.raises(CodetheorieError, match="a worker process died"):
        run_rounds(_ctrl_c_tasks("die"), fakes.ctrl_c_worker, workers=3,
                   is_success=fakes.is_success)


def test_classify_is_monotone_unknown_until_resolved() -> None:
    tasks = grid({}, rounds=2)
    statuses = classify(tasks, {}, StopScope.ALL, None)
    assert [s.value for s in statuses] == ["in"] * 3 + ["unknown"] * 3
    statuses = classify(tasks, {0: False, 1: False, 2: False}, StopScope.ALL, None)
    assert [s.value for s in statuses] == ["in"] * 6
    statuses = classify(tasks, {0: False, 1: True}, StopScope.ALL, None)
    assert [s.value for s in statuses] == ["in"] * 3 + ["out"] * 3
