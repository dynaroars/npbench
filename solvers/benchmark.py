"""Run paired, independently checked heuristic trials on normalized NPBench graphs."""
import argparse
import csv
import hashlib
import json
import os
from concurrent.futures import ThreadPoolExecutor
from itertools import combinations
from pathlib import Path
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
sys.path.insert(0, str(ROOT / "scripts"))
from parse_graph import load_graph_edges

# Use one encoding per graph and disjoint instances for development and evaluation.
SUITES = {
    "clique": {
        "dev": "brock200_2 brock400_2 p_hat300-1 p_hat700-3 hamming8-4 hamming10-4 "
               "c-fat200-1 keller4 keller5 MANN_a27 san200_0.9_3 san400_0.7_2 sanr400_0.7 C500.9 frb30-15-1 frb50-23-1",
        "eval": "brock200_4 brock400_4 brock800_2 p_hat500-3 san400_0.9_1 sanr200_0.9 "
                "gen400_p0.9_65 C1000.9 DSJC500.5 johnson16-2-4 frb35-17-2 frb56-25-3",
    },
    "coloring": {
        "dev": "DSJC125.5 DSJC250.9 DSJC500.5 queen8_8 queen13_13 queen16_16 "
               "myciel7 le450_5a le450_15c le450_25d school1 school1_nsh 3-FullIns_4 flat300_28_0 flat1000_76_0 mulsol.i.1",
        "eval": "DSJC250.5 DSJC500.1 DSJC500.9 DSJC1000.5 DSJR500.5 queen12_12 "
                "le450_15d le450_25c flat300_26_0 2-Insertions_5 miles1500 latin_square_10",
    },
}
SOLVERS = {"clique": "cliquefox", "coloring": "colorbee"}
BASE = {"clique": "numvc", "coloring": "HybridEA"}


def prepare(problem, name):
    if problem == "clique":
        candidates = [f"clique/DIMACS_cliques/{name}.clq.b", f"clique/benchmarks/{name}.clq.b",
                      f"clique/Additional_cliques/{name}.clq", f"clique/benchmarks/{name}.clq"]
    else:
        candidates = [f"coloring/graph_color/{name}.col", f"coloring/graph_color_bin_format/{name}.col.b"]
    source = next(ROOT / "instances" / p for p in candidates if (ROOT / "instances" / p).exists())
    n, raw, loops = load_graph_edges(str(source))
    if loops or not n:
        raise ValueError(f"not a simple graph: {source}")
    edges = {tuple(sorted(e)) for e in raw}
    if any(not 1 <= u < v <= n for u, v in edges):
        raise ValueError(source)
    path = BUILD / "graphs" / (name + ".dimacs")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w") as stream:
        stream.write(f"p edge {n} {len(edges)}\n")
        for u, v in sorted(edges):
            stream.write(f"e {u} {v}\n")
    if problem == "clique":
        with path.with_suffix(".mis").open("w") as stream:
            stream.write(f"p edge {n} {n * (n - 1) // 2 - len(edges)}\n")
            for u, v in combinations(range(1, n + 1), 2):
                if (u, v) not in edges:
                    stream.write(f"e {u} {v}\n")
    return n, edges, path


def verify(problem, n, edges, witness):
    if not witness or any(type(v) is not int for v in witness):
        raise ValueError("empty or noninteger witness")
    if problem == "clique":
        if not (1 <= min(witness) <= max(witness) <= n) or any(
                pair not in edges for pair in combinations(sorted(witness), 2)):
            raise ValueError("invalid clique")
        return len(witness)
    if len(witness) != n or any(witness[u-1] == witness[v-1] for u, v in edges):
        raise ValueError("invalid coloring")
    return len(set(witness))


def run(problem, graph, solver, seconds, seed, *, threads=1, mode=None, trace_file=None):
    n, edges, path = graph
    binary = BUILD / solver
    if solver == "numvc":
        cmd = [binary, path.with_suffix(".mis"), "0", str(seed), str(seconds)]
    elif solver == "thirdclique":
        from build_clique_baseline import BINARY
        cmd = [BINARY, "--input", path, "--format", "dimacs1992", "--algorithm", "local-search",
               "--time-limit", str(seconds), "--seed", str(seed), "--verbosity-level", "0",
               "--certificate", "solution.cert"]
    elif solver == "HybridEA":
        cmd = [binary, path, "-s", "9000000000000000000", "-r", str(seed)]
    else:
        cmd = [binary, path, str(seconds), str(seed)]
        if threads != 1:
            cmd.extend(["--threads", str(threads)])
        if mode is not None:
            cmd.extend(["--mode", mode])
        if trace_file is not None:
            cmd.append("--trace")
    with tempfile.TemporaryDirectory() as cwd:
        checkpointed = solver in ("HybridEA", "thirdclique")
        start = time.monotonic()
        try:
            result = subprocess.run(cmd, cwd=cwd, text=True, stdout=subprocess.PIPE,
                                    stderr=trace_file or subprocess.PIPE, check=True,
                                    timeout=seconds if checkpointed else seconds + 2)
        except subprocess.TimeoutExpired:
            if not checkpointed:
                raise
        elapsed = time.monotonic() - start
        if solver == "HybridEA":
            size, *witness = map(int, (Path(cwd) / "solution.txt").read_text().split())
            if size != n:
                raise ValueError("wrong coloring size")
        elif solver == "thirdclique":
            witness = [int(v) + 1 for v in (Path(cwd) / "solution.cert").read_text().split()]
        elif solver == "numvc":
            line = result.stdout.split("the found independent set.\n")[1].splitlines()[0]
            witness = list(map(int, line.split()))
        else:
            data = json.loads(result.stdout)
            witness = data["vertices" if problem == "clique" else "colors"]
        value = verify(problem, n, edges, witness)
        if solver not in ("numvc", "HybridEA", "thirdclique") and data["value"] != value:
            raise ValueError("incorrect objective")
        return value, round(elapsed, 4), witness


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seconds", type=int, default=1)
    parser.add_argument("--seeds", type=int, default=5)
    parser.add_argument("--split", choices=["dev", "eval", "all"], default="all")
    parser.add_argument("--problem", choices=SUITES)
    parser.add_argument("--cpus", help="comma-separated Linux CPU IDs, one worker per core")
    parser.add_argument("--out", type=Path, default=BUILD / "trials.csv")
    parser.add_argument("--prepare-only", action="store_true")
    args = parser.parse_args()
    if min(args.seconds, args.seeds) < 1:
        parser.error("seconds and seeds must be positive")
    jobs = [(p, split, name) for p, suites in SUITES.items() if args.problem in (None, p)
            for split, names in suites.items() if args.split in ("all", split) for name in names.split()]
    cpus = [int(x) for x in args.cpus.split(",")] if args.cpus else [None]

    def worker(index):
        if cpus[index] is not None:
            os.sched_setaffinity(0, {cpus[index]})
        rows = []
        for problem, split, name in jobs[index::len(cpus)]:
            graph = prepare(problem, name)
            digest = hashlib.sha256(graph[2].read_bytes()).hexdigest()
            print(problem, name, flush=True)
            if args.prepare_only:
                continue
            for seed in range(1, args.seeds + 1):
                solvers = [SOLVERS[problem], BASE[problem]]
                if seed % 2 == 0:
                    solvers.reverse()
                for solver in solvers:
                    value, elapsed, witness = run(problem, graph, solver, args.seconds, seed)
                    rows.append((problem, split, name, digest, seed, solver, args.seconds, value, elapsed, witness))
        return rows

    with ThreadPoolExecutor(len(cpus)) as pool:
        results = list(pool.map(worker, range(len(cpus))))
    if args.prepare_only:
        return
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow("problem split graph sha256 seed solver budget_s value elapsed_s witness".split())
        writer.writerows(sorted(row for group in results for row in group))


if __name__ == "__main__":
    main()
