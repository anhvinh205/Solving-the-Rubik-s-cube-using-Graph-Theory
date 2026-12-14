import pytest

from cube import SOLVED, apply_sequence, random_scramble
from search import bfs_solve, dls_solve, iddfs_solve


def comparison_cases():
    # Use 100 distinct states, with a few deeper cases to keep BFS affordable.
    seen = set()
    for length, count in [(1, 12), (2, 35), (3, 30), (4, 20), (5, 3)]:
        seed = 2026
        accepted = 0
        while accepted < count:
            scramble = random_scramble(length, seed)
            seed += 1
            state = apply_sequence(SOLVED, scramble)
            if state in seen:
                continue
            seen.add(state)
            accepted += 1
            yield scramble


@pytest.mark.parametrize("scramble", list(comparison_cases()))
def test_matches_bfs(scramble):
    state = apply_sequence(SOLVED, scramble)
    limit = len(scramble.split())
    reference, _ = bfs_solve(state, limit)
    solution, expanded = iddfs_solve(state, limit)

    assert reference is not None and solution is not None
    assert len(solution) == len(reference)
    assert apply_sequence(state, solution) == SOLVED
    assert expanded > 0


def test_solved_and_zero_limit():
    assert iddfs_solve(SOLVED, 0) == ([], 0)
    assert iddfs_solve(apply_sequence(SOLVED, "R"), 0) == (None, 0)


def test_counts_all_iterations():
    state = apply_sequence(SOLVED, "R U F")
    assert iddfs_solve(state, 2) == (None, 1 + 19)

    solution, expanded = dls_solve(state, 3)
    assert solution is not None
    assert iddfs_solve(state, 4) == (solution, 1 + 19 + expanded)


def test_negative_limit():
    with pytest.raises(ValueError, match="max_depth"):
        iddfs_solve(SOLVED, -1)
