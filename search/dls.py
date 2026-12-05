from cube import allowed_after, apply_move, is_solved


def dls_solve(start: bytes, max_depth: int = 6) -> tuple[list[str] | None, int]:
    """Return the first solution within the move limit and the nodes expanded."""
    if max_depth < 0:
        raise ValueError("max_depth must be non-negative")

    path: list[str] = []
    nodes_expanded = 0

    def visit(state: bytes, remaining: int) -> bool:
        nonlocal nodes_expanded
        if is_solved(state):
            return True
        if remaining == 0:
            return False

        # Count a node when we start trying its successors.
        nodes_expanded += 1
        last_move = path[-1] if path else None
        for move in allowed_after(last_move):
            path.append(move)
            if visit(apply_move(state, move), remaining - 1):
                return True
            path.pop()
        return False

    found = visit(start, max_depth)
    return (path if found else None), nodes_expanded
