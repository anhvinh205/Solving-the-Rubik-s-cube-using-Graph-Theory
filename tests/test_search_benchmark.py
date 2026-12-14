"""Regression tests for the solver benchmark, without running a long benchmark."""
import csv
import json
import sys
from pathlib import Path

import pytest

from cube import SOLVED, apply_sequence
from experiments import run


def test_consistent_inputs():
    plan = run.generate_scrambles(range(1, 11), 50, 2026)
    assert len(plan) == 500
    assert run.generate_scrambles(range(5, 11), 50, 2026) == plan[200:]
    assert run.generate_scrambles([], 50, 2026) == []
    with (Path(__file__).resolve().parents[1] / "results.csv").open(newline="") as f:
        reference = list(csv.DictReader(f))
    assert [(int(r["scramble_length"]), int(r["trial"]), r["scramble"]) for r in reference
            if r["algorithm"] == "bfs" and r["seed"] == "2026" and int(r["scramble_length"]) <= 4
            ] == [row[:3] for row in plan[:200]]


def test_defaults(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, "argv", ["run.py"])
    a = run.parse_args()
    assert (a.min_len, a.max_len, a.num_scrambles, a.seed) == (1, 10, 50, 2026)
    assert a.stop_on_timeout and a.time_limit == 120


@pytest.mark.parametrize("args", ["--min-len 0", "--min-len 5 --max-len 4", "--num-scrambles 0",
                                   "--time-limit 0", "--time-limit nan", "--time-limit inf"])
def test_reject_bad_config(args, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, "argv", ["run.py", *args.split()])
    with pytest.raises(SystemExit):
        run.parse_args()


@pytest.mark.parametrize("flags,expected", [([], 2), (["--no-stop-on-timeout"], 3)])
def test_timeout_evidence(tmp_path, monkeypatch, flags, expected):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, "argv", ["run.py", "--num-scrambles", "3", "--max-len", "1",
                                      "--evidence", "proof.jsonl", *flags])
    calls = []

    def solve(algo, state, **kw):
        calls.append(state)
        timeout = len(calls) == 2
        return dict(solved=not timeout, valid=not timeout, timed_out=timeout,
                    solution_length="" if timeout else 1, time_sec=120 if timeout else 0.1,
                    nodes_expanded="" if timeout else 1, peak_memory_kb="" if timeout else 1)

    monkeypatch.setattr(run, "run_with_timeout", solve)
    run.main()
    with Path("results.csv").open(newline="") as f:
        rows = list(csv.DictReader(f))
    proof = [json.loads(line) for line in Path("proof.jsonl").read_text().splitlines()]
    assert len(calls) == len(rows) == len(proof) == expected
    assert rows[1]["timed_out"] == "True" and proof[1]["moves"] is None


def test_no_overwrite_and_explicit_append(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    argv = ["run.py", "--num-scrambles", "1", "--max-len", "1"]
    monkeypatch.setattr(sys, "argv", argv + ["--evidence", "proof.jsonl"])
    run.main()
    first = Path("results.csv").read_bytes()
    proof = json.loads(Path("proof.jsonl").read_text())
    start = apply_sequence(SOLVED, proof["scramble"])
    assert apply_sequence(start, proof["moves"]) == SOLVED
    monkeypatch.setattr(sys, "argv", argv)
    with pytest.raises(SystemExit):
        run.main()
    assert Path("results.csv").read_bytes() == first
    monkeypatch.setattr(sys, "argv", argv + ["--algo", "iddfs", "--append"])
    run.main()
    with Path("results.csv").open(newline="") as f:
        assert [r["algorithm"] for r in csv.DictReader(f)] == ["bfs", "iddfs"]
