import time

from cube import SOLVED, apply_sequence, is_solved, random_scramble
from search import bfs_solve

scramble = random_scramble(5, seed=1)
state = apply_sequence(SOLVED, scramble)

start_time = time.time()
solution, nodes = bfs_solve(state)
seconds = time.time() - start_time

print("Scramble:", scramble)
print("Solution:", " ".join(solution))
print("Moves:", len(solution), "| nodes expanded:", nodes, "| time: %.2f s" % seconds)
print("Check solved:", is_solved(apply_sequence(state, solution)))
