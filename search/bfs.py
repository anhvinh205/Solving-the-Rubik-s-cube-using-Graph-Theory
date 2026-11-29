from cube import SOLVED, MOVE_NAMES, apply_move, is_solved


def get_path(parent, state):
    # follow the parent links from `state` back to the start
    # and collect the moves on the way
    moves = []
    while parent[state] is not None:
        previous_state, move = parent[state]
        moves.append(move)
        state = previous_state
    moves.reverse()
    return moves


def bfs_solve(start, max_depth=6):
    if is_solved(start):
        return [], 0

    # parent[state] = (previous state, move used to get here)
    # it is also our "visited" set: a state is visited if it is in parent
    parent = {start: None}

    current_layer = [start]          # all states at the current depth
    nodes_expanded = 0

    for depth in range(max_depth):
        next_layer = []

        for state in current_layer:
            nodes_expanded += 1

            for move in MOVE_NAMES:
                new_state = apply_move(state, move)

                if new_state in parent:
                    continue         # already seen, so not shorter this way

                parent[new_state] = (state, move)

                if is_solved(new_state):
                    return get_path(parent, new_state), nodes_expanded

                next_layer.append(new_state)

        current_layer = next_layer

    return None, nodes_expanded


def count_states_by_depth(max_depth):
    visited = {SOLVED}
    current_layer = [SOLVED]
    counts = [1]

    for depth in range(max_depth):
        next_layer = []
        for state in current_layer:
            for move in MOVE_NAMES:
                new_state = apply_move(state, move)
                if new_state not in visited:
                    visited.add(new_state)
                    next_layer.append(new_state)
        counts.append(len(next_layer))
        current_layer = next_layer

    return counts

