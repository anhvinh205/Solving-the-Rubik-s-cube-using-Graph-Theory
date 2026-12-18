"""Benchmark BFS, IDDFS and bidirectional search or independently verify the files in a completed run."""
import argparse
import csv
import hashlib
import json
import math
import os
import platform
import random
import subprocess
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from cube import SOLVED, apply_sequence, random_scramble

ALGORITHMS = ("bfs", "iddfs", "bidirectional")
COLUMNS = ("algorithm scramble_length trial seed scramble solved valid timed_out "
           "solution_length time_sec nodes_expanded peak_memory_kb").split()
SEED = 2026


def now():
    return datetime.now().astimezone().isoformat(timespec="milliseconds")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def write_csv(path, fields, rows):
    with path.open("x", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def read_csv(path, fields):
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        check(reader.fieldnames == fields, f"Bad header: {path}")
        return list(reader)


def snapshot():
    paths = [ROOT / "experiments/run.py", Path(__file__).resolve(), ROOT / "results.csv"]
    for directory in ("cube", "search", "tests"):
        paths.extend(sorted((ROOT / directory).glob("*.py")))
    return {p.relative_to(ROOT).as_posix(): sha(p) for p in paths}


def matches_manifest(manifest):
    for rel, expected in manifest.items():
        path = ROOT / rel
        if not path.is_file():
            return False
        raw = path.read_bytes()
        lf = raw.replace(b"\r\n", b"\n")
        crlf = lf.replace(b"\n", b"\r\n")
        if expected not in {hashlib.sha256(b).hexdigest() for b in (raw, lf, crlf)}:
            return False
    return True


def record_environment(out):
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=ROOT)

    specs = {
        "started": now(), "CPU": platform.processor(), "OS": platform.platform(),
        "Python": platform.python_version(), "Git": git("rev-parse", "HEAD").decode().strip(),
        "Branch": git("branch", "--show-current").decode().strip(),
        "Config": f"seed={SEED}, length=1..10, trials=50, timeout=120s, stop on first timeout",
    }
    if os.name == "nt":
        script = ("$ErrorActionPreference='Stop';"
                  "(Get-CimInstance Win32_Processor).Name;"
                  "(Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory;"
                  "(Get-CimInstance Win32_OperatingSystem).Caption")
        cpu, ram, os_name = subprocess.check_output(
            ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", script],
            text=True, timeout=45).strip().splitlines()
        specs.update(CPU=cpu, RAM_GiB=round(int(ram)/2**30, 2), Windows=os_name)
    elif hasattr(os, "sysconf"):
        specs["RAM_GiB"] = round(os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / 2**30, 2)
    (out / "machine_specs.txt").write_text(
        "".join(f"{k} = {v}\n" for k, v in specs.items()), encoding="utf-8")
    (out / "source_hashes.json").write_text(json.dumps(snapshot(), indent=2), encoding="utf-8")
    (out / "runner_changes.patch").write_bytes(git("diff", "HEAD", "--", "experiments/run.py"))


def record_run(out, phase, algorithm, longest, trials, limit):
    prefix = out / f"{phase}_{algorithm}"
    command = [sys.executable, "-B", "-u", "-X", "utf8", "experiments/run.py",
               "--algo", algorithm, "--min-len", "1", "--max-len", str(longest),
               "--num-scrambles", str(trials), "--seed", str(SEED), "--time-limit", str(limit),
               "--stop-on-timeout", "--output", str(prefix.with_suffix(".csv")),
               "--evidence", str(prefix.with_suffix(".jsonl"))]
    with (out / "timeline.txt").open("a", encoding="utf-8") as events:
        print(now(), "START", phase, algorithm, file=events, flush=True)
        print(now(), phase, algorithm, flush=True)
        with prefix.with_suffix(".log").open("x", encoding="utf-8") as log:
            result = subprocess.run(command, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT)
        print(now(), "END", phase, algorithm, f"exit={result.returncode}", file=events, flush=True)
        print(prefix.with_suffix(".log").read_text(encoding="utf-8"), flush=True)
        result.check_returncode()


def validate_phase(out, phase, measure):
    """Generate the reference stream separately and replay every recorded move list."""
    longest, trials, limit = (3, 3, 10) if phase == "smoke" else (10, 50, 120)
    rng = random.Random(SEED)
    plan = [(n, i, random_scramble(n, rng.randrange(2**32)))
            for n in range(1, longest + 1) for i in range(trials)]
    distances = {}
    merged, coverage = [], []
    for algo in ALGORITHMS:
        if measure:
            record_run(out, phase, algo, longest, trials, limit)
        stem = out / f"{phase}_{algo}"
        rows = read_csv(stem.with_suffix(".csv"), COLUMNS)
        evidence = stem.with_suffix(".jsonl").read_text(encoding="utf-8").splitlines()
        check(0 < len(rows) == len(evidence) <= len(plan), f"{stem}: bad count")
        counts = Counter()
        for index, (row, line) in enumerate(zip(rows, evidence)):
            n, trial, scramble = plan[index]
            where = f"{phase} {algo}, length {n}, trial {trial}"
            proof = json.loads(line)
            moves = proof.pop("moves")
            check(row == {k: str(v) for k, v in proof.items()}, where + ": evidence mismatch")
            actual = tuple(row[k] for k in COLUMNS[:5])
            check(actual == (algo, str(n), str(trial), str(SEED), scramble), where + ": inputs")
            status = row["solved"], row["valid"], row["timed_out"]
            seconds = float(row["time_sec"])
            if status == ("False", "False", "True"):
                check(phase == "main" and index == len(rows)-1 and seconds == limit
                      and moves is None and all(row[k] == "" for k in
                      ("solution_length", "nodes_expanded", "peak_memory_kb")), where + ": timeout")
                counts[n, "timeout"] += 1
                continue
            check(status == ("True", "True", "False"), where + ": flags")
            length = int(row["solution_length"])
            check(isinstance(moves, list) and len(moves) == length <= n, where + ": path length")
            check(apply_sequence(apply_sequence(SOLVED, scramble), moves) == SOLVED, where + ": replay")
            check(distances.setdefault((n, trial), length) == length, where + ": disagreement")
            peak = float(row["peak_memory_kb"])
            check(math.isfinite(seconds) and seconds >= 0 and math.isfinite(peak)
                  and peak >= 0 and int(row["nodes_expanded"]) >= 0, where + ": metrics")
            counts[n, "valid"] += 1
        check(len(rows) == len(plan) or rows[-1]["timed_out"] == "True", f"Interrupted: {stem}")
        for n in range(1, longest+1):
            ok, to = counts[n, "valid"], counts[n, "timeout"]
            coverage.append(dict(algorithm=algo, scramble_length=str(n), attempted=str(ok+to),
                                 valid=str(ok), timed_out=str(to), not_run=str(trials-ok-to)))
        merged.extend(rows)
        print(f"{phase} {algo}: {len(rows)} rows checked", flush=True)
    return merged, coverage


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--verify", type=Path, help="Check an existing run without remeasuring")
    mode.add_argument("--output-dir", type=Path, default=ROOT / "search_benchmarks",
                      help="New or empty results directory (default: search_benchmarks)")
    args = parser.parse_args()
    measure = args.verify is None
    if measure:
        out = args.output_dir.resolve()
        if out.exists() and (not out.is_dir() or any(out.iterdir())):
            parser.error(f"{out} is not empty. Use --output-dir with a new directory.")
        out.mkdir(parents=True, exist_ok=True)
        print("Output:", out, flush=True)
        record_environment(out)
    else:
        out = args.verify.resolve()
    manifest = json.loads((out / "source_hashes.json").read_text(encoding="utf-8"))
    check(snapshot() == manifest if measure else matches_manifest(manifest),
          "Source files or the T09 CSV changed")
    validate_phase(out, "smoke", measure)
    rows, coverage = validate_phase(out, "main", measure)
    check(snapshot() == manifest if measure else matches_manifest(manifest),
          "Source files or the T09 CSV changed during execution")
    for filename, fields, data in [("results.csv", COLUMNS, rows),
                                   ("coverage.csv", list(coverage[0]), coverage)]:
        if measure:
            write_csv(out / filename, fields, data)
        check(read_csv(out / filename, fields) == data, f"Mismatch: {filename}")
    if measure:
        with (out / "machine_specs.txt").open("a", encoding="utf-8") as f:
            print("finished =", now(), file=f)
    print("Verified:", len(rows), "attempts,", sum(r["valid"] == "True" for r in rows),
          "solutions replayed,", 1500-len(rows), "unrun")


if __name__ == "__main__":
    main()
