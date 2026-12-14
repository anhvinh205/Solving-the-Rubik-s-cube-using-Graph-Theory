"""Verify shortest solution lengths by exhaustive BFS without calling the measured solvers."""
import argparse
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from cube import MOVE_NAMES, SOLVED, apply_move, apply_sequence
from experiments.benchmark_search_algorithms import validate_phase


def expand(frontier, seen):
    layer = []
    for state in frontier:
        for move in MOVE_NAMES:
            child = apply_move(state, move)
            if child not in seen:
                seen.add(child)
                layer.append(child)
    return layer


def goal_distances(radius):
    seen = {SOLVED}
    frontier = [SOLVED]
    distances = {SOLVED: 0}
    for depth in range(1, radius + 1):
        frontier = expand(frontier, seen)
        distances.update(dict.fromkeys(frontier, depth))
    return distances


def check_lower_bound(state, length, goal, radius):
    # The replay already gives a path of length L. Every shorter path would
    # enter the goal ball by step L - 1 - radius, or start in the ball.
    if state in goal:
        return length == goal[state]
    if length <= radius:
        return False
    frontier, seen = [state], {state}
    for _ in range(length - 1 - radius):
        frontier = expand(frontier, seen)
        if any(child in goal for child in frontier):
            return False
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_dir", type=Path)
    out = parser.parse_args().run_dir
    rows, _ = validate_phase(out, "main", measure=False)
    with (out / "results.csv").open(encoding="utf-8", newline="") as f:
        if rows != list(csv.DictReader(f)):
            raise ValueError("Combined CSV differs from validated records")

    radius = 5
    goal = goal_distances(radius)
    if len(goal) != 621649:
        raise ValueError("Unexpected BFS count within five moves")
    checked = {}
    solved = 0
    for row in rows:
        if row["timed_out"] == "True":
            continue
        state = apply_sequence(SOLVED, row["scramble"])
        length = int(row["solution_length"])
        if state not in checked:
            if not check_lower_bound(state, length, goal, radius):
                raise ValueError(f"Shortest distance check failed for {row['scramble']}")
            checked[state] = length
        if checked[state] != length:
            raise ValueError(f"Inconsistent solution length for {row['scramble']}")
        solved += 1
    print(f"Verified {solved} shortest solutions on {len(checked)} distinct states.")


if __name__ == "__main__":
    main()
