from .dls import dls_solve


def iddfs_solve(start: bytes, max_depth: int = 6) -> tuple[list[str] | None, int]:
    "Find a shortest solution and count expansions across all depth limits"
    if max_depth < 0:
        raise ValueError("max_depth must be non-negative")

    total_expanded = 0
    for limit in range(max_depth + 1):
        solution, expanded = dls_solve(start, limit)
        total_expanded += expanded
        if solution is not None:
            return solution, total_expanded
    return None, total_expanded
