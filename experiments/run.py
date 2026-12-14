import argparse
import csv
import multiprocessing as mp
import random
import sys
import time
import tracemalloc
from pathlib import Path
from queue import Empty

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from cube.cube import SOLVED, apply_sequence, is_solved, parse, random_scramble
from search import bfs_solve, bidirectional_solve, iddfs_solve


def get_solver(name: str):
    solvers = {
        "bfs": bfs_solve,
        "iddfs": iddfs_solve,
        "bidirectional": bidirectional_solve,
    }
    if name not in solvers:
        raise ValueError(f"Unsupported algorithm: {name}")
    return solvers[name]


def generate_scrambles(lengths: list[int], num_per_length: int, seed: int):
    master_rng = random.Random(seed)
    dataset = []
    for length in lengths:
        for trial in range(num_per_length):
            sub_seed = master_rng.randint(0, 2**32 - 1)
            scramble_str = random_scramble(length, seed=sub_seed)
            state = apply_sequence(SOLVED, scramble_str)
            dataset.append((length, trial, scramble_str, state))
    return dataset


def _worker(algo_name: str, state: bytes, max_depth: int, queue: mp.Queue):
    try:
        solver = get_solver(algo_name)
        tracemalloc.start()
        t0 = time.perf_counter()

        solution, nodes_expanded = solver(state, max_depth=max_depth)

        elapsed = time.perf_counter() - t0
        _, peak_bytes = tracemalloc.get_traced_memory()
        tracemalloc.stop()

        queue.put({
            "error": None,
            "solution": solution,
            "nodes_expanded": nodes_expanded,
            "time_sec": elapsed,
            "peak_memory_kb": peak_bytes / 1024.0,
        })
    except Exception as exc:
        if tracemalloc.is_tracing():
            tracemalloc.stop()
        queue.put({"error": repr(exc)})


def run_with_timeout(algo_name: str, state: bytes, max_depth: int, time_limit: float):
    queue = mp.Queue()
    proc = mp.Process(
        target=_worker,
        args=(algo_name, state, max_depth, queue),
    )
    proc.start()
    proc.join(timeout=time_limit)

    if proc.is_alive():
        proc.terminate()
        proc.join()
        return {
            "solved": False,
            "valid": False,
            "timed_out": True,
            "solution_length": "",
            "time_sec": round(time_limit, 6),
            "nodes_expanded": "",
            "peak_memory_kb": "",
        }

    try:
        res = queue.get(timeout=1.0)
    except Empty:
        raise RuntimeError(f"Worker exited unexpectedly with code {proc.exitcode}")
    if res.get("error"):
        raise RuntimeError(f"Worker failed: {res['error']}")

    sol = res["solution"]
    if sol is not None:
        moves = parse(sol)
        sol_len = len(moves)
        valid = is_solved(apply_sequence(state, moves))
    else:
        sol_len = ""
        valid = False

    return {
        "solved": sol is not None,
        "valid": valid,
        "timed_out": False,
        "solution_length": sol_len,
        "time_sec": round(res["time_sec"], 6),
        "nodes_expanded": res["nodes_expanded"],
        "peak_memory_kb": round(res["peak_memory_kb"], 2),
    }


def parse_args():
    parser = argparse.ArgumentParser(description="Benchmark Rubik's Cube search algorithms.")
    parser.add_argument("--algo", default="bfs", choices=["bfs", "iddfs", "bidirectional"])
    parser.add_argument("--min-len", type=int, default=1)
    parser.add_argument("--max-len", type=int, default=4)
    parser.add_argument("--num-scrambles", type=int, default=50)
    parser.add_argument("--seed", type=int, default=2026)
    parser.add_argument("--time-limit", type=float, default=120.0)
    parser.add_argument("--output", type=Path, default=Path("results.csv"))
    parser.add_argument("--append", action="store_true", help="Append to existing output CSV instead of overwriting")
    return parser.parse_args()


def main():
    args = parse_args()
    lengths = list(range(args.min_len, args.max_len + 1))
    dataset = generate_scrambles(lengths, args.num_scrambles, args.seed)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "algorithm",
        "scramble_length",
        "trial",
        "seed",
        "scramble",
        "solved",
        "valid",
        "timed_out",
        "solution_length",
        "time_sec",
        "nodes_expanded",
        "peak_memory_kb",
    ]

    mode = "a" if args.append else "w"
    write_header = (not args.append) or (not args.output.exists()) or (args.output.stat().st_size == 0)
    with args.output.open(mode, newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        if write_header:
            writer.writeheader()

        for length, trial, scramble_str, state in dataset:
            metrics = run_with_timeout(
                args.algo,
                state,
                max_depth=length,
                time_limit=args.time_limit,
            )
            writer.writerow({
                "algorithm": args.algo,
                "scramble_length": length,
                "trial": trial,
                "seed": args.seed,
                "scramble": scramble_str,
                **metrics,
            })
            f.flush()

    print(f"Completed {len(dataset)} runs -> {args.output}")

if __name__ == "__main__":
    main()