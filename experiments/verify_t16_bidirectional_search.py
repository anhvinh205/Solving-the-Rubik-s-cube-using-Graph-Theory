"""Reproducible T16/M3 acceptance check (not the T19 timing experiment)."""

import argparse
import random
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from cube import SOLVED, apply_sequence, random_scramble
from search import bidirectional_solve, iddfs_solve


def cases(seed: int):
    rng = random.Random(seed)
    seen = set()
    for length in range(1, 11):
        accepted = 0
        while accepted < 10:
            scramble = random_scramble(length, seed=rng.getrandbits(32))
            state = apply_sequence(SOLVED, scramble)
            if state not in seen:
                seen.add(state)
                accepted += 1
                yield length, scramble, state


def check(case):
    length, scramble, state = case
    solution, _ = bidirectional_solve(state, max_depth=length)
    if solution is None or len(solution) > length or apply_sequence(state, solution) != SOLVED:
        raise AssertionError(f"Invalid solution for {scramble!r}: {solution!r}")

    if length <= 7:
        reference, _ = iddfs_solve(state, max_depth=length)
        if (reference is None or apply_sequence(state, reference) != SOLVED
                or len(reference) != len(solution)):
            raise AssertionError(f"IDDFS mismatch for {scramble!r}: {reference!r} vs {solution!r}")
    return length, len(solution)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=2026)
    parser.add_argument("--workers", type=int, default=1)
    args = parser.parse_args()
    if args.workers < 1:
        parser.error("--workers must be at least 1")
    inputs = list(cases(args.seed))
    # Start the largest IDDFS check and the largest BFS checks first.
    inputs.sort(key=lambda case: max(case[0] if case[0] <= 7 else 0, (case[0] + 1) // 2),
                reverse=True)

    if args.workers == 1:
        results = list(map(check, inputs))
    else:
        with ProcessPoolExecutor(max_workers=args.workers) as pool:
            results = list(pool.map(check, inputs))

    for depth in range(1, 11):
        lengths = [dist for scramble_length, dist in results if scramble_length == depth]
        extra = " | matched IDDFS" if depth <= 7 else ""
        print(f"{depth:2} moves: {len(lengths)}/10 solved | shortest lengths "
              f"{min(lengths)}–{max(lengths)}{extra}")
    matches = sum(length <= 7 for length, _ in results)
    print(f"T16: {len(results)}/100 replayed to SOLVED; "
          f"{matches}/70 match IDDFS (seed={args.seed}).")


if __name__ == "__main__":
    main()
