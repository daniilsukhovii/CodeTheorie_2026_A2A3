"""Kernel tests K16-K18: acceptance, schedule, generic annealing (SPEC §7.3-7.4, §11.9)."""

import itertools
import math
import random

import pytest

from codetheorie.common.annealing import StepInfo, accept, anneal, linear_schedule
from codetheorie.common.rng import make_rng

pytestmark = pytest.mark.kernel


def test_linear_schedule_default() -> None:
    """SPEC §7.4, §11.9: 100 steps 46.0 → 0.46, 3 000 each, strictly decreasing, > 0."""
    s = linear_schedule(46.0, 0.46, 3000)
    assert len(s) == 100
    assert s[0][0] == pytest.approx(46.0, abs=1e-9) and s[-1][0] == pytest.approx(0.46, abs=1e-9)
    assert all(m == 3000 for _, m in s) and sum(m for _, m in s) == 300_000
    temps = [t for t, _ in s]
    assert all(a > b for a, b in itertools.pairwise(temps)) and min(temps) > 0


def test_linear_schedule_preflight_case() -> None:
    """SPEC §8.7: (0.46, 0.46, 1) is one step."""
    s = linear_schedule(0.46, 0.46, 1)
    assert len(s) == 1 and s[0][0] == pytest.approx(0.46) and s[0][1] == 1


def test_accept_never_rejects_improvements() -> None:
    """SPEC §7.3, §11.9."""
    rng = make_rng(3)
    assert all(accept(0.0, 1.0, rng) for _ in range(1000))
    assert all(accept(5.0, 1.0, rng) for _ in range(1000))


def test_accept_frequency() -> None:
    """SPEC §11.9: Δ = −T·ln 2 → 0.5 ± 0.02 over 20 000 seeded trials."""
    rng = make_rng(4)
    t = 3.0
    freq = sum(accept(-t * math.log(2), t, rng) for _ in range(20_000)) / 20_000
    assert abs(freq - 0.5) <= 0.02


def test_accept_rejects_hopeless() -> None:
    """SPEC §11.9: Δ = −50, T = 0.46 → never accepted in 1 000 trials."""
    rng = make_rng(5)
    assert not any(accept(-50.0, 0.46, rng) for _ in range(1000))


def _fixed_points(state: tuple[int, ...]) -> float:
    return float(sum(1 for i, v in enumerate(state) if i == v))


def _swap_two(state: tuple[int, ...], rng: random.Random) -> tuple[int, ...]:
    i, j = rng.sample(range(len(state)), 2)
    s = list(state)
    s[i], s[j] = s[j], s[i]
    return tuple(s)


@pytest.mark.parametrize("seed", [0, 1, 2, 3, 4])
def test_anneal_toy_problem(seed: int) -> None:
    """SPEC §11.9: permutation of 0..9, score = fixed points, 20 steps × 200."""
    rng = make_rng(seed)
    initial = tuple(rng.sample(range(10), 10))
    steps: list[StepInfo] = []
    schedule = [(2.0 - k * (1.9 / 19), 200) for k in range(20)]
    res = anneal(initial, _fixed_points, _swap_two, schedule, rng, steps.append)
    assert res.best_score == 10 and res.best_state == tuple(range(10))
    assert res.iterations == 4000
    assert res.best_score >= res.final_score
    assert res.final_score == _fixed_points(res.final_state)
    assert len(steps) == 20 and steps[-1].iterations_done == 4000
    assert [s.step for s in steps] == list(range(20))


def test_anneal_is_reproducible_for_a_seed() -> None:
    """SPEC §3.4, §3.8: randomness only through the explicit rng (CLAUDE.md)."""
    schedule = [(1.0, 100)]
    a = anneal(tuple(range(9, -1, -1)), _fixed_points, _swap_two, schedule, make_rng(9))
    b = anneal(tuple(range(9, -1, -1)), _fixed_points, _swap_two, schedule, make_rng(9))
    assert a == b
