"""run_rounds: stop rules, determinism, failures, exhaustive mode (SPEC §8.4, §11.12)."""

import pytest

from codetheorie.common.orchestration import StopScope, Task, classify, run_rounds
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


def test_terminated_counts_discarded_speculative_tasks() -> None:
    tasks = grid({("a", 0): True}, rounds=6, sleep=True)
    out = run_rounds(tasks, fakes.outcome_worker, workers=3, is_success=fakes.is_success)
    assert out.stop_round == 0 and len(out.results) == 3
    assert out.terminated >= 0
    single = run_rounds(tasks, fakes.outcome_worker, workers=1, is_success=fakes.is_success)
    assert single.terminated == 0


def test_classify_is_monotone_unknown_until_resolved() -> None:
    tasks = grid({}, rounds=2)
    statuses = classify(tasks, {}, StopScope.ALL, None)
    assert [s.value for s in statuses] == ["in"] * 3 + ["unknown"] * 3
    statuses = classify(tasks, {0: False, 1: False, 2: False}, StopScope.ALL, None)
    assert [s.value for s in statuses] == ["in"] * 6
    statuses = classify(tasks, {0: False, 1: True}, StopScope.ALL, None)
    assert [s.value for s in statuses] == ["in"] * 3 + ["out"] * 3
