import pytest

from cube import SOLVED, apply_sequence, is_solved, random_scramble
from search import bfs_solve, count_states_by_depth


def test_solved_cube_needs_no_moves():
    solution, nodes = bfs_solve(SOLVED)
    assert solution == []


def test_one_move():
    state = apply_sequence(SOLVED, "R")
    solution, nodes = bfs_solve(state)
    assert solution == ["R'"]


def test_known_four_move_scramble():
    state = apply_sequence(SOLVED, "R U R' U'")
    solution, nodes = bfs_solve(state)
    assert len(solution) == 4
    assert is_solved(apply_sequence(state, solution))


@pytest.mark.parametrize("length", [1, 2, 3, 4])
@pytest.mark.parametrize("seed", range(10))
def test_random_scrambles(length, seed):
    scramble = random_scramble(length, seed)
    state = apply_sequence(SOLVED, scramble)

    solution, nodes = bfs_solve(state)

    # the solution must really solve the cube
    assert is_solved(apply_sequence(state, solution))
    # BFS gives a shortest solution, so it can never be longer than the scramble
    assert len(solution) <= length


def test_gives_up_after_max_depth():
    state = apply_sequence(SOLVED, "R U F")      # needs 3 moves
    solution, nodes = bfs_solve(state, max_depth=2)
    assert solution is None


def test_states_by_depth():
    # known numbers of states at distance 0..4 (half-turn metric)
    assert count_states_by_depth(4) == [1, 18, 243, 3240, 43239]
