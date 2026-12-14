import pytest

from cube import SOLVED, apply_sequence
from search import bfs_solve, bidirectional_solve, iddfs_solve


@pytest.mark.parametrize("scramble", ["U2", "R U", "R U F", "U D' L2 B", "R U F L D"])
def test_shortest_path_and_inclusive_depth_limit(scramble):
    # Odd and even depths exercise collisions on both sides. Primes and a
    # half-turn exercise back-tree move inversion and direction.
    state = apply_sequence(SOLVED, scramble)
    limit = len(scramble.split())
    solution, expanded = bidirectional_solve(state, limit)
    bfs, _ = bfs_solve(state, limit)
    iddfs, _ = iddfs_solve(state, limit)
    assert solution is not None and bfs is not None and iddfs is not None
    assert len(solution) == len(bfs) == len(iddfs) == limit
    assert apply_sequence(state, solution) == SOLVED
    assert expanded > 0
    assert bidirectional_solve(state, limit - 1)[0] is None


def test_scramble_length_is_not_the_optimal_distance():
    state = apply_sequence(SOLVED, "R R")
    assert bidirectional_solve(state, 2)[0] == ["R2"]


def test_solved_and_zero_depth():
    assert bidirectional_solve(SOLVED, 0) == ([], 0)
    assert bidirectional_solve(apply_sequence(SOLVED, "R"), 0) == (None, 0)


def test_negative_depth():
    with pytest.raises(ValueError, match="max_depth must be non-negative"):
        bidirectional_solve(SOLVED, -1)
