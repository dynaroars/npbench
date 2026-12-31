"""Additional evaluation on instances reserved after the first comparison."""
import argparse
import csv
import hashlib
import os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from benchmark import BASE, BUILD, SOLVERS, prepare, run

GRAPHS = {
    "clique": "brock400_1 brock800_4 gen400_p0.9_75 C250.9 DSJC1000.5 frb40-19-3 frb50-23-4 frb59-26-5",
    "coloring": "DSJC125.9 DSJC1000.1 DSJC1000.9 flat300_20_0 le450_25a queen15_15 DSJR500.1c wap05a",
}
FIELDS = "problem graph sha256 seed solver budget_s value elapsed_s witness".split()


def worker(job):
    cpu, problem, name, variants, budgets, seeds = job
    if cpu is not None:
        os.sched_setaffinity(0, {cpu})
    graph = prepare(problem, name)
    digest = hashlib.sha256(graph[2].read_bytes()).hexdigest()
    solvers = {"new": SOLVERS[problem], "old": problem + "-v1", "base": BASE[problem],
               "extra": "third" + problem}
    rows = []
    for seconds in budgets:
        for seed in range(1, seeds + 1):
            for variant in variants if seed % 2 else reversed(variants):
                solver = solvers[variant]
                value, elapsed, witness = run(problem, graph, solver, seconds, seed)
                rows.append((problem, name, digest, seed, solver, seconds, value, elapsed, witness))
    print(problem, name, "checked", len(rows), flush=True)
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--variants", nargs="+", choices=["old", "base", "new", "extra"],
                        default=["new", "base"])
    parser.add_argument("--problem", choices=GRAPHS)
    parser.add_argument("--seconds", nargs="+", type=int, default=[1, 5])
    parser.add_argument("--seeds", type=int, default=3)
    parser.add_argument("--cpus", type=int, nargs="+")
    parser.add_argument("--out", type=Path, default=BUILD / "challenge.csv")
    args = parser.parse_args()
    if "extra" in args.variants and args.problem != "clique":
        parser.error("extra requires --problem clique. Use fixed_targets.py for AHEAD.")
    if min(*args.seconds, args.seeds) <= 0:
        parser.error("seconds and seeds must be positive")
    cpus = args.cpus or [None]
    jobs = [(cpus[i % len(cpus)], p, name, args.variants, args.seconds, args.seeds)
            for p, names in GRAPHS.items() if args.problem in (None, p)
            for i, name in enumerate(names.split())]
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(len(cpus)) as pool, args.out.open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(FIELDS)
        for rows in pool.map(worker, jobs):
            writer.writerows(rows)
            stream.flush()


if __name__ == "__main__":
    main()
