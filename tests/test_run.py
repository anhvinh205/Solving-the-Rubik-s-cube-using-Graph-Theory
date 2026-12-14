import csv
import sys
import pytest

from cube import SOLVED, apply_sequence
from experiments.run import generate_scrambles, get_solver, main, run_with_timeout

EXPECTED_COLUMNS = [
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


def test_get_solver_returns_bfs_and_rejects_unknown():
    solver = get_solver("bfs")
    assert callable(solver)

    with pytest.raises(ValueError, match="Unsupported algorithm"):
        get_solver("unknown_algo")


def test_generate_scrambles_is_deterministic():
    ds1 = generate_scrambles([1, 2], num_per_length=3, seed=2026)
    ds2 = generate_scrambles([1, 2], num_per_length=3, seed=2026)

    assert ds1 == ds2
    assert len(ds1) == 6
    assert [row[0] for row in ds1] == [1, 1, 1, 2, 2, 2]

    for length, trial, scramble_str, state in ds1:
        assert len(scramble_str.split()) == length
        assert state == apply_sequence(SOLVED, scramble_str)


@pytest.mark.parametrize("algorithm", ["bfs", "iddfs", "bidirectional"])
def test_run_with_timeout_solves_short_scramble(algorithm):
    state = apply_sequence(SOLVED, "R U")
    res = run_with_timeout(algorithm, state, max_depth=2, time_limit=10.0)

    assert res["solved"] is True
    assert res["valid"] is True
    assert res["timed_out"] is False
    assert res["solution_length"] == 2
    assert res["nodes_expanded"] > 0
    assert res["time_sec"] >= 0
    assert res["peak_memory_kb"] >= 0


def test_run_with_timeout_unsolved_within_max_depth():
    state = apply_sequence(SOLVED, "R U F")
    res = run_with_timeout("bfs", state, max_depth=1, time_limit=10.0)

    assert res["solved"] is False
    assert res["valid"] is False
    assert res["timed_out"] is False
    assert res["solution_length"] == ""
    assert res["nodes_expanded"] > 0


def test_run_with_timeout_handles_timeout():
    state = apply_sequence(SOLVED, "R U F' L D")
    res = run_with_timeout("bfs", state, max_depth=5, time_limit=0.0001)

    assert res["timed_out"] is True
    assert res["solved"] is False
    assert res["valid"] is False
    assert res["solution_length"] == ""
    assert res["nodes_expanded"] == ""
    assert res["peak_memory_kb"] == ""


def test_main_writes_expected_csv(tmp_path, monkeypatch):
    out_csv = tmp_path / "results.csv"
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "run.py",
            "--algo",
            "bfs",
            "--min-len",
            "1",
            "--max-len",
            "2",
            "--num-scrambles",
            "2",
            "--seed",
            "2026",
            "--time-limit",
            "10",
            "--output",
            str(out_csv),
        ],
    )

    main()

    assert out_csv.exists()
    with out_csv.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        assert reader.fieldnames == EXPECTED_COLUMNS
        rows = list(reader)

    assert len(rows) == 4
    for row in rows:
        assert row["algorithm"] == "bfs"
        assert row["seed"] == "2026"
        assert row["solved"] == "True"
        assert row["valid"] == "True"
        assert row["timed_out"] == "False"
        assert int(row["solution_length"]) <= int(row["scramble_length"])