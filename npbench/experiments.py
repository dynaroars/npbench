"""Run and check one solver on a versioned clique or coloring suite."""

import csv
import hashlib
import json
import math
import os
import random
import shlex
import shutil
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import npbench
from npbench.bundle import resolve

PROBLEMS = {"maximum-clique": "clique", "graph-coloring": "coloring"}
FIELDS = ("suite", "version", "problem", "id", "name", "sha256", "solver", "binary_sha256",
          "timeout_s", "seed", "elapsed_s", "status", "bks", "value", "witness", "detail")


def register(sub):
    run = sub.add_parser("run", help="run a solver on a clique or coloring suite")
    source = run.add_mutually_exclusive_group(required=True)
    source.add_argument("--suite")
    source.add_argument("--manifest", type=Path)
    run.add_argument("--solver", help="command with {instance} and optional {seed} (default: seeded greedy)")
    run.add_argument("--timeout", type=float, default=60, help="external process limit in seconds")
    run.add_argument("--seeds", type=int, default=1, help="use seeds 1 through N")
    run.add_argument("--out", type=Path, default=Path("results.csv"))
    run.set_defaults(func=run_suite)

    report = sub.add_parser("report", help="summarize run CSVs, including unsuccessful trials")
    report.add_argument("results", type=Path)
    report.add_argument("--format", choices=["csv", "latex"], default="csv")
    report.set_defaults(func=print_report)


def greedy(problem, n, edges, seed):
    order = list(range(1, n + 1))
    random.Random(seed).shuffle(order)
    if problem == "clique":
        clique = []
        for v in order:
            if all((min(u, v), max(u, v)) in edges for u in clique):
                clique.append(v)
        return sorted(clique)
    neighbors = [[] for _ in range(n + 1)]
    for u, v in edges:
        neighbors[u].append(v)
        neighbors[v].append(u)
    colors = [0] * n
    for v in order:
        used = {colors[u - 1] for u in neighbors[v]}
        colors[v - 1] = next(c for c in range(1, n + 1) if c not in used)
    return colors


def trial(problem, n, edges, graph, command, timeout, seed):
    from solvers.benchmark import verify

    start = time.monotonic()
    try:
        if command:
            args = [arg.replace("{instance}", str(graph)).replace("{seed}", str(seed))
                    for arg in command]
            proc = subprocess.run(args, check=False, capture_output=True, timeout=timeout,
                                  env=dict(os.environ, NPBENCH_SEED=str(seed)))
            elapsed = time.monotonic() - start
            if proc.returncode:
                return elapsed, "error", None, "", f"exit {proc.returncode}"
            data = json.loads(proc.stdout)
            key = "vertices" if problem == "clique" else "colors"
            if not isinstance(data, dict) or not isinstance(data.get(key), list):
                raise ValueError(f"expected a JSON object with a {key} array")
            witness = data[key]
        else:
            witness = greedy(problem, n, edges, seed)
            elapsed = time.monotonic() - start
        value = verify(problem, n, edges, witness)
        if command and "value" in data and (type(data["value"]) is not int or data["value"] != value):
            raise ValueError("incorrect objective")
        return elapsed, "valid", value, json.dumps(witness), ""
    except subprocess.TimeoutExpired:
        return time.monotonic() - start, "timeout", None, "", ""
    except (ValueError, RecursionError) as error:
        return time.monotonic() - start, "invalid", None, "", str(error)


def run_suite(args):
    try:
        suite = npbench.suite(args.suite) if args.suite else json.loads(args.manifest.read_text())
        if not isinstance(suite, dict):
            raise TypeError("expected a selection manifest")
        records = list(resolve(suite))
        objectives = {objective for _, objective in records}
        if len(objectives) != 1 or not objectives <= PROBLEMS.keys():
            raise ValueError("select one objective, maximum clique or graph coloring")
        objective = objectives.pop()
        if len({r["id"] for r, _ in records}) != len(records):
            raise ValueError("duplicate instance in selection")
        if any(r["format"]["name"] != "DIMACS" for r, _ in records):
            raise ValueError("run requires DIMACS graphs")
        if args.seeds < 1 or not math.isfinite(args.timeout) or args.timeout <= 0:
            raise ValueError("seeds and timeout must be positive and finite")
        command = shlex.split(args.solver) if args.solver is not None else []
        if args.solver is not None and (not command or "{instance}" not in args.solver):
            raise ValueError("--solver requires an {instance} argument")
        binary = shutil.which(command[0]) if command else __file__
        if not binary:
            raise ValueError(f"cannot find executable {command[0]}")
        digest = hashlib.sha256(Path(binary).read_bytes()).hexdigest()
        problem = PROBLEMS[objective]
        failed = False
        with args.out.open("x", newline="") as stream, tempfile.TemporaryDirectory() as directory:
            writer = csv.writer(stream)
            writer.writerow(FIELDS)
            for (record, _), item in zip(records, suite["instances"]):
                identifier = item["id"]
                bks = (item.get("bks") if args.suite else
                       record["solution"].get("results", {}).get(objective, {}).get("bks"))
                sha = hashlib.sha256(Path(npbench.path(identifier)).read_bytes()).hexdigest()
                if sha != item["sha256"]:
                    raise ValueError(f"suite mismatch for {identifier}")
                n, raw, loops = npbench.load(identifier)
                if loops or not n:
                    raise ValueError(f"expected a simple nonempty graph for {identifier}")
                edges = {tuple(sorted(e)) for e in raw}
                del raw
                graph = Path(directory) / "input.dimacs"
                if command:
                    with graph.open("w") as file:
                        print("p edge", n, len(edges), file=file)
                        for u, v in sorted(edges):
                            print("e", u, v, file=file)
                for seed in range(1, args.seeds + 1):
                    elapsed, status, value, witness, detail = trial(
                        problem, n, edges, graph, command, args.timeout, seed)
                    writer.writerow((args.suite or args.manifest.name, suite.get("version"), objective,
                                     identifier, record["name"], sha, args.solver or "greedy", digest,
                                     args.timeout if command else "", seed, round(elapsed, 6),
                                     status, bks, value, witness, detail))
                    stream.flush()
                    failed |= status != "valid"
                del edges
        print(f"Wrote {args.out}", file=sys.stderr)
        return int(failed)
    except (ValueError, OSError, KeyError, TypeError) as error:
        print(f"Run failed: {error}", file=sys.stderr)
        return 1


def summarize(stream):
    reader = csv.DictReader(stream)
    if reader.fieldnames != list(FIELDS):
        raise ValueError("expected a CSV from npbench run")
    groups = {}
    settings = set()
    for row in reader:
        if row["status"] not in {"valid", "invalid", "error", "timeout"} or row["detail"] is None:
            raise ValueError("invalid or incomplete trial row")
        settings.add(tuple(row[k] for k in ("suite", "version", "problem", "solver",
                                            "binary_sha256", "timeout_s")))
        if len(settings) != 1 or row["problem"] not in PROBLEMS:
            raise ValueError("expected one experiment per CSV")
        key = row["id"], row["name"], row["sha256"], row["bks"]
        groups.setdefault(key, []).append(row)
    if not groups:
        raise ValueError("no trials")
    for (_, name, _, bks), rows in groups.items():
        valid = [r for r in rows if r["status"] == "valid"]
        values = [int(r["value"]) for r in valid]
        clique = rows[0]["problem"] == "maximum-clique"
        best = (max if clique else min)(values, default=None)
        gap = None
        if bks and best is not None:
            gap = int(bks) - best if clique else best - int(bks)
        seconds = statistics.median(float(r["elapsed_s"]) for r in valid) if valid else None
        yield (name, len(rows), len(valid), bks, best, gap,
               statistics.median(values) if values else None,
               f"{seconds:.6f}" if valid else None)


def latex(value):
    if value in (None, ""):
        return "--"
    symbols = {"\\": r"\textbackslash{}", "^": r"\textasciicircum{}", "~": r"\textasciitilde{}"}
    return "".join(symbols.get(c, "\\" + c if c in "&%$#_{}" else c) for c in str(value))


def print_report(args):
    try:
        with args.results.open(newline="") as stream:
            rows = list(summarize(stream))
    except (ValueError, OSError, TypeError, csv.Error) as error:
        print(f"Report failed: {error}", file=sys.stderr)
        return 1
    headers = ("Graph", "Runs", "Valid", "BKS", "Best", "Gap", "Median", "Median (s)")
    if args.format == "csv":
        csv.writer(sys.stdout).writerows([headers, *rows])
    else:
        print(r"\begin{tabular}{@{}lrrrrrrr@{}}")
        print(" & ".join(headers), r"\\ \hline")
        for row in rows:
            print(" & ".join(map(latex, row)), r"\\")
        print(r"\end{tabular}")
    return 0
