"""Order moves and the climb: K30-K35 (kernel) and random_positions (infra).

SPEC_ADFGVX §3.2.2, §7.2-7.3, §12.5. Expected values: the examples of §7.2; the rest are
properties (a move returns a permutation of its input). K34 is checked against the union of
the four move kernels (composition, not a second implementation).
"""

import itertools

import pytest

from src.common.order_search import (
    climb_order,
    move_column_block,
    move_one_column,
    order_neighbours,
    random_positions,
    swap_column_blocks,
    swap_two_columns,
)
from src.common.rng import derive_seed, make_rng
from src.common.transposition import Positions

P = (7, 8, 10, 5, 1, 6, 3, 4, 2, 9)


def rng(*tag: str | int) -> object:
    return make_rng(derive_seed(2026, "adfgvx-test", *tag))


def all_moves(p: Positions) -> list[Positions]:
    """Every result of K30-K33 with valid arguments (with repetitions)."""
    n = len(p)
    out = [swap_two_columns(p, i, j) for i, j in itertools.combinations(range(n), 2)]
    out += [move_one_column(p, i, j) for i in range(n) for j in range(n) if i != j]
    out += [swap_column_blocks(p, i) for i in range(n - 3)]
    out += [move_column_block(p, i, j) for i in range(n - 1) for j in range(n - 1) if i != j]
    return out


@pytest.mark.kernel
def test_move_examples() -> None:
    """SPEC_ADFGVX §7.2, §12.5: the four examples."""
    assert swap_two_columns(P, 0, 9) == (9, 8, 10, 5, 1, 6, 3, 4, 2, 7)
    assert move_one_column(P, 0, 9) == (8, 10, 5, 1, 6, 3, 4, 2, 9, 7)
    assert swap_column_blocks(P, 0) == (10, 5, 7, 8, 1, 6, 3, 4, 2, 9)
    assert move_column_block(P, 0, 8) == (10, 5, 1, 6, 3, 4, 2, 9, 7, 8)


@pytest.mark.kernel
@pytest.mark.parametrize(("move", "args"), [
    (swap_two_columns, (0, 0)), (swap_two_columns, (-1, 2)), (swap_two_columns, (0, 10)),
    (move_one_column, (3, 3)), (move_one_column, (10, 0)), (move_one_column, (0, -1)),
    (swap_column_blocks, (7,)), (swap_column_blocks, (-1,)),
    (move_column_block, (2, 2)), (move_column_block, (9, 0)), (move_column_block, (0, 9)),
])
def test_invalid_arguments(move: object, args: tuple[int, ...]) -> None:
    """SPEC_ADFGVX §7.2, §12.5: invalid arguments → ValueError."""
    with pytest.raises(ValueError):
        move(P, *args)  # type: ignore[operator]


@pytest.mark.kernel
def test_moves_return_permutations() -> None:
    """SPEC_ADFGVX §7.2, §12.5: 500 random p, all valid arguments: a permutation of 1..L,
    ≠ p, input unchanged."""
    r = rng("moves")
    for _ in range(500):
        p = random_positions(r, r.randint(1, 10))  # type: ignore[arg-type,attr-defined]
        before = tuple(p)
        for q in all_moves(p):
            assert sorted(q) == list(range(1, len(p) + 1)) and q != p
            assert isinstance(q, tuple)
        assert p == before


@pytest.mark.kernel
def test_neighbours_are_the_union_of_the_moves() -> None:
    """SPEC_ADFGVX §7.2, §12.5: no duplicates, p excluded, equal to the union of K30-K33."""
    r = rng("neighbours")
    for length in range(1, 11):
        for _ in range(5):
            p = random_positions(r, length)  # type: ignore[arg-type]
            got = order_neighbours(p, r)  # type: ignore[arg-type]
            assert len(got) == len(set(got)) and p not in got
            assert set(got) == set(all_moves(p)) - {p}
    assert order_neighbours((1,), make_rng(0)) == []


@pytest.mark.kernel
def test_neighbours_are_deterministic_for_a_seed() -> None:
    """SPEC_ADFGVX §7.2, §12.5: the same seed gives the same list."""
    assert order_neighbours(P, make_rng(5)) == order_neighbours(P, make_rng(5))


def toy_score(q: Positions) -> float:
    return -float(sum(1 for j, x in enumerate(q) if x != j + 1))


def constant_score(q: Positions) -> float:
    return 1.0


@pytest.mark.kernel
@pytest.mark.parametrize("length", range(2, 11))
def test_climb_reaches_the_toy_optimum(length: int) -> None:
    """SPEC_ADFGVX §7.3, §12.5: toy score −#misplaced, 5 seeds: result (1, …, L), score 0."""
    for seed in range(5):
        r = make_rng(seed)
        res = climb_order(random_positions(r, length), toy_score, r)
        assert res.positions == tuple(range(1, length + 1)) and res.score == 0
        assert res.evaluations >= 1 + res.improvements


@pytest.mark.kernel
def test_climb_with_constant_score() -> None:
    """SPEC_ADFGVX §7.3, §12.5: result = initial, evaluations = 1 + len(neighbours),
    improvements = 0."""
    res = climb_order(P, constant_score, make_rng(3))
    assert res.positions == P and res.improvements == 0 and res.score == 1.0
    assert res.evaluations == 1 + len(order_neighbours(P, make_rng(3)))


# ----------------------------------------------------------------- infrastructure

def test_random_positions() -> None:
    """SPEC_ADFGVX §3.2.2, §12.10: a permutation; same seed → same result."""
    for length in range(1, 11):
        p = random_positions(make_rng(length), length)
        assert sorted(p) == list(range(1, length + 1))
        assert p == random_positions(make_rng(length), length)
    with pytest.raises(ValueError):
        random_positions(make_rng(0), 0)
