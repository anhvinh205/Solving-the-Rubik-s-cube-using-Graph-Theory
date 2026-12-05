import pytest

from cube import SOLVED, apply_sequence
from search import dls_solve


def test_solved_at_depth_zero():
    assert dls_solve(SOLVED, 0) == ([], 0)


def test_cutoff_and_exact_limit():
    state = apply_sequence(SOLVED, "R U")
    assert dls_solve(state, 0) == (None, 0)
    assert dls_solve(state, 1) == (None, 1)

    solution, expanded = dls_solve(state, 2)
    assert solution is not None and len(solution) == 2
    assert apply_sequence(state, solution) == SOLVED
    assert expanded > 0


def test_allowed_after_prunes_successors():
    state = apply_sequence(SOLVED, "R U F L")
    # Depths 0, 1, 2 contain 1, 18, 243 canonical move prefixes.
    assert dls_solve(state, 3) == (None, 1 + 18 + 243)


def test_negative_limit():
    with pytest.raises(ValueError, match="max_depth"):
        dls_solve(SOLVED, -1)
