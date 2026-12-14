"""Layer-synchronous bidirectional BFS in the half-turn metric."""

from cube import MOVE_NAMES, SOLVED, apply_move

from .backtree import invert_move, reconstruct_path
from .bfs import get_path

# The backward tree uses T12's convention: its stored move goes to the parent.
_BACKWARD_MOVES = {move: invert_move(move) for move in MOVE_NAMES}


def bidirectional_solve(start: bytes, max_depth: int = 10) -> tuple[list[str] | None, int]:
    """Return a shortest solution within max_depth and expansions on both sides.

    A node counts as expanded when its successors start being examined.
    """
    if max_depth < 0:
        raise ValueError("max_depth must be non-negative")
    if start == SOLVED:
        return [], 0

    front = {start: None}
    back = {SOLVED: (None, None)}
    front_layer = [start]
    back_layer = [SOLVED]
    expanded = 0

    # After d completed layers, the two visited balls have radii summing
    # to d. If they are disjoint, no path of length <= d exists: any such
    # path has a vertex reachable within both radii. The next layer can
    # produce a path of length <= d+1, so its first collision is optimal.
    for depth in range(max_depth):
        forward = depth % 2 == 0
        own, other = (front, back) if forward else (back, front)
        layer = front_layer if forward else back_layer
        if not layer:
            break

        next_layer = []
        for state in layer:
            expanded += 1
            # Traverse the actual graph, not a history-dependent move subset.
            for move in MOVE_NAMES:
                child = apply_move(state, move)
                if child in own:
                    continue
                own[child] = (state, move if forward else _BACKWARD_MOVES[move])
                if child in other:
                    return get_path(front, child) + reconstruct_path(child, back), expanded
                next_layer.append(child)

        if forward:
            front_layer = next_layer
        else:
            back_layer = next_layer

    return None, expanded
