## Solving the Rubik's cube using Graph Theory

## Setup
Python 3.10 or newer.

```
pip install pytest numpy scipy matplotlib
python -m pytest -q        # run the complete test suite
python demo.py             # scrambles a cube, prints it, undoes it
```

## The cube module (`cube/`)
| Function | What it does |
|---|---|
| `SOLVED` / `solved()` | The solved cube (a 54-byte `bytes` object) |
| `MOVE_NAMES` | The 18 moves: `U U2 U' D D2 D' F F2 F' B B2 B' L L2 L' R R2 R'` |
| `apply_move(state, "R'")` | State after one move |
| `apply_sequence(state, "R U2 F'")` | State after a sequence |
| `inverse("R U2 F'")` | The sequence that undoes it: `"F U2 R'"` |
| `is_solved(state)` | True if solved |
| `cost(state)` | Paper's cost: number of stickers of the wrong colour (0–48) |
| `allowed_after(last_move)` | Moves allowed next (no same face twice; opposite faces in fixed order) |
| `random_scramble(length, seed)` | Reproducible random scramble |
| `to_string(state)` | Prints the cube as a net |

A state is `bytes`, so it can be put directly into a `set` or used as a `dict` key
(BFS visited set, the paper's HashMap, ...).

Sticker numbering, colours and move directions are explained at the top of `cube/cube.py`.

## Repository plan
```
cube/          cube model 
search/        bfs.py, dls.py, iddfs.py, bidirectional.py, pipeline.py, ida_star.py
pdb/           corner pattern database
data/          datasetA_states.csv, datasetB_runs.csv
experiments/   E1–E6 scripts
analysis/      make_figures.py
tests/         pytest tests (add a test file for every new module)
demo/          interactive viewer
```

## Rules
- Never change `cube/` without telling the group and re-running all tests.
- One branch per person; merge by pull request reviewed by another member.
- `python -m pytest -q` must pass before every merge.

## M3: bidirectional search

`search.bidirectional_solve(state, max_depth=10)` uses alternating layers of
breadth-first search from the scramble and the solved cube. It returns a shortest
move list (or `None` within the depth limit) and the number of nodes expanded
across both frontiers.

Run the T16 acceptance check (seed 2026; 10 distinct scrambles at each length
1–10, with IDDFS comparisons through length 7):

```bash
python experiments/verify_t16_bidirectional_search.py --workers 4
```

Smoke-test the benchmark integration without replacing `results.csv`:

```bash
python experiments/run.py --algo bidirectional --min-len 1 --max-len 4 \
  --num-scrambles 2 --seed 2026 --output rubik_m3_smoke.csv
```

## Comparing BFS, IDDFS and bidirectional search (research question 2)

From the Git working tree, run the unit tests first. Then run the benchmark with
one command. A complete run can take over an hour.

```bash
python -B -m pytest -q -p no:cacheprovider
python -B -u experiments/benchmark_search_algorithms.py --output-dir my_benchmark
```

The published data is in [search_benchmarks](search_benchmarks/). The runner writes
directly to that directory by default and refuses to overwrite an existing run.
The example uses a separate folder named `my_benchmark` to protect the published data.
The runner records
the system, Git revision, source hashes and runner diff. It first runs nine small
cases per solver (lengths 1–3, three trials per length, 10 seconds per attempt).
Each returned solution is replayed. If every check passes, the main experiment
runs BFS, IDDFS and bidirectional BFS sequentially, each on the same seeded
sequence of 50 trials per length, lengths 1–10, seed 2026. Repeated scrambles
are allowed. A half turn is one move. A scramble's length is an upper bound
on its shortest solution.

Each solver stops at its first 120-second timeout. The timed-out trial is
recorded and the next solver starts independently. Unattempted trials appear
only in the coverage counts. A run can be complete under this rule with
fewer than 1,500 rows. Process errors and invalid solutions fail the check.
Keep the failed run for diagnosis and use a new output folder if retrying.

- `results.csv` **inside the run directory** contains the three main CSVs in
  execution order. Keep the root `results.csv` as the T09 reference.
- `coverage.csv` reports attempted, valid, timed out and unrun trials per length.
- `main_*.jsonl` records the actual move lists alongside metrics for replay.
  Timeout rows use null moves and blank solution lengths, node counts and memory.
- `machine_specs.txt`, `timeline.txt`, logs and hashes document the run.
  On Windows the **Windows** line is the OS name detected by CIM.

To recheck the published results without measuring again, use the commands
below. Verification checks every file recorded in `source_hashes.json` (allowing
LF or CRLF line endings across platforms). Keep the benchmarked source files
unchanged throughout the run and verification.

```bash
python -B experiments/benchmark_search_algorithms.py --verify search_benchmarks
python -B experiments/verify_shortest_solutions.py search_benchmarks
```

The second check uses exhaustive BFS over the 18 moves to rule out shorter
solutions. It works from the saved evidence and the cube model without calling
the three measured solvers. It may take several seconds.

For a single solver use a new CSV path, for example

```bash
python -B experiments/run.py --algo bfs --min-len 1 --max-len 4 --num-scrambles 50 --seed 2026 --time-limit 120 --stop-on-timeout --output sample.csv --evidence sample.jsonl
```

Keep seed and trial count fixed for consistent overlapping ranges. An existing
CSV is protected unless `--append` is explicitly supplied. Append does not skip
existing trials. Evidence files must always be new. `--no-stop-on-timeout`
continues after a timeout and changes the protocol.

`time_sec` measures successful solver calls with Python allocation tracing
enabled. The timeout caps the parent's wait for the worker and is not a
successful solve time. `peak_memory_kb` is the peak of allocations tracked
by Python's tracemalloc divided by 1024 (KiB), not total process RAM. For
head-to-head comparisons use matched, successful inputs only and report
coverage alongside the measurements.

## Figures and numbers for the report (T21)

`analysis/make_figures.py` builds the figures and numbers of analyses A1 and A2
from `data/layer_counts.csv` (T05) and `search_benchmarks/results.csv` (T19).
Run it from the repository root:

```bash
python -m pytest -q tests/test_make_figures.py
python analysis/make_figures.py --out report/figures
```

It writes to `report/figures/`:

| File | Content |
|---|---|
| `fig_state_counts.pdf/.png` | Exact positions per depth against the paper's 18·15^(d−1), and each estimate divided by the exact count |
| `fig_search_growth.pdf/.png` | Median time (with an exponential fit extended to k = 20) and median peak Python memory per scramble length |
| `summary_by_depth.csv` | Per algorithm and length: runs, success rate, median time, nodes, memory (KiB), solution length, effective branching factor |
| `fits.csv` | Each fit: range used, growth per move, R², value at k = 20 |
| `numbers.tex` | `\newcommand` macros for the report, for example `\GrowthExact`, `\BFSReach`, `\BidirTimeAtTwenty` |

A run counts as solved only if `solved` and `valid` are true and `timed_out` is
false. The time fit uses lengths 3 and up where every run was solved, because
at lengths with time-outs the median of the finished runs is too low
(`--fit-min-k`, `--fit-min-success`). Values at k = 20 are extrapolations far
beyond the data and only show the order of magnitude. Memory is the
`tracemalloc` peak in KiB, not total process RAM. The test data in
`tests/test_make_figures.py` is synthetic and must not be quoted.
