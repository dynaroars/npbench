"""Compare equal-width portfolios on additional NPBench instances."""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
import csv
import hashlib
import json
import math
import os
from pathlib import Path
import random
from statistics import median

from benchmark import BASE, BUILD, SOLVERS, prepare, run, verify

GRAPHS = {
    "clique": ("brock200_3 brock400_3 brock800_1 brock800_3 p_hat1000-3 p_hat1500-2 "
               "gen400_p0.9_55 san1000 san400_0.7_3 MANN_a45 frb35-17-5 frb40-19-5 "
               "frb45-21-2 frb50-23-3 frb53-24-4 frb59-26-1").split(),
    "coloring": ("DSJC250.1 DSJR500.1 flat1000_50_0 flat1000_60_0 le450_15a le450_25b "
                 "queen14_14 queen11_11 qg.order30 abb313GPIA wap01a wap02a wap06a "
                 "wap07a wap08a miles1000").split(),
}
QUALITY = {"clique": ["sanr400_0.5", "frb59-26-2"], "coloring": ["qg.order40", "wap03a"]}
SUITES = {"adaptive": GRAPHS, "quality": QUALITY, "diagnostic": {"clique": ["san1000"]}}
FIXED = {"clique": "cooperative", "coloring": "independent"}
FIELDS = "problem graph sha256 cpus solver mode threads budget_s seed value elapsed_s witness".split()


def configurations(problem, args):
    solver = SOLVERS[problem]
    if args.previous:
        yield "previous", "pre-adaptive/" + solver, FIXED[problem]
    yield "fixed", solver, FIXED[problem]
    yield args.mode, solver, args.mode
    yield "external", BASE[problem], "independent"


def worker(job):
    cpus, graphs, args = job
    os.sched_setaffinity(0, cpus)
    rows = []
    with ThreadPoolExecutor(args.threads) as pool:
        for problem, name in graphs:
            graph = prepare(problem, name)
            digest = hashlib.sha256(graph[2].read_bytes()).hexdigest()
            for seed in range(1, 1 + args.seeds * args.threads, args.threads):
                variants = list(configurations(problem, args))
                random.Random(name + str(seed)).shuffle(variants)
                for variant, solver, mode in variants:
                    if variant == "external":
                        futures = [pool.submit(run, problem, graph, solver, args.seconds, seed + i)
                                   for i in range(args.threads)]
                        trials = [f.result() for f in futures]
                    else:
                        trials = [run(problem, graph, solver, args.seconds, seed,
                                      threads=args.threads, mode=mode)]
                    for i, (value, elapsed, witness) in enumerate(trials):
                        rows.append((problem, name, digest, ",".join(map(str, cpus)), solver,
                                     mode, 1 if variant == "external" else args.threads,
                                     args.seconds, seed + i, value, elapsed,
                                     json.dumps(witness, separators=(",", ":"))))
            print(problem, name, "checked", flush=True)
    return rows


def experiment(args):
    cpus = args.cpus or sorted(os.sched_getaffinity(0))[:args.threads]
    if (len(set(cpus)) != len(cpus) or len(cpus) % args.threads or
            not set(cpus) <= os.sched_getaffinity(0)):
        raise ValueError("supply disjoint groups of available CPUs, one per worker")
    groups = [cpus[i:i + args.threads] for i in range(0, len(cpus), args.threads)]
    graphs = [(p, name) for p, names in args.graphs.items() for name in names]
    jobs = [(group, graphs[i::len(groups)], args) for i, group in enumerate(groups)]
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(len(groups)) as pool:
        batches = list(pool.map(worker, jobs))
    with args.out.open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(FIELDS)
        for rows in batches:
            writer.writerows(rows)


def check(path, args):
    groups = {}
    with path.open() as stream:
        for row in csv.DictReader(stream):
            group = groups.setdefault((row["problem"], row["graph"]), {})
            key = (row["solver"], row["mode"], int(row["seed"]))
            if key in group:
                raise ValueError(f"duplicate trial {key}")
            group[key] = row
    for problem, names in args.graphs.items():
        variants = list(configurations(problem, args))
        counts = {variant: Counter() for variant, _, _ in variants if variant != args.mode}
        take = max if problem == "clique" else min
        print(problem, *(v for v, _, _ in variants))
        for name in names:
            group = groups.pop((problem, name))
            n, edges, graph = prepare(problem, name)
            digest = hashlib.sha256(graph.read_bytes()).hexdigest()
            placements = {row["cpus"] for row in group.values()}
            cpus = list(map(int, next(iter(placements)).split(",")))
            if len(placements) != 1 or len(cpus) != args.threads or len(set(cpus)) != args.threads:
                raise ValueError(f"inconsistent CPU assignment on {name}")
            scores = {}
            for variant, solver, mode in variants:
                workers = args.threads if variant == "external" else 1
                values = []
                for seed in range(1, 1 + args.seeds * args.threads, args.threads):
                    batch = []
                    for i in range(workers):
                        row = group.pop((solver, mode, seed + i))
                        value = verify(problem, n, edges, json.loads(row["witness"]))
                        seconds = float(row["elapsed_s"])
                        if (row["sha256"] != digest or value != int(row["value"]) or
                                int(row["budget_s"]) != args.seconds or not math.isfinite(seconds)
                                or seconds <= 0 or int(row["threads"]) * workers != args.threads):
                            raise ValueError(f"invalid trial on {name}")
                        batch.append(value)
                    values.append(take(batch))
                scores[variant] = median(values)
            if group:
                raise ValueError(f"unexpected trials on {name}")
            print(name, *scores.values())
            for variant, tally in counts.items():
                a, b = scores[args.mode], scores[variant]
                tally["tie" if a == b else "win" if take(a, b) == a else "loss"] += 1
        for variant, tally in counts.items():
            print(args.mode, "vs", variant, dict(tally))
    if groups:
        raise ValueError("unexpected graphs")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--threads", type=int, default=4)
    parser.add_argument("--seeds", type=int, default=5)
    parser.add_argument("--seconds", type=int, default=1)
    parser.add_argument("--cpus", type=int, nargs="+")
    parser.add_argument("--suite", choices=SUITES, default="adaptive",
                        help="quality and diagnostic compare auto selection with fixed modes")
    parser.add_argument("--previous", action="store_true", help="include build/pre-adaptive binaries")
    parser.add_argument("--out", type=Path, default=BUILD / "adaptive.csv")
    parser.add_argument("--check", type=Path)
    args = parser.parse_args()
    if min(args.seeds, args.seconds) <= 0 or args.threads < 2:
        parser.error("use positive budgets and seed counts with at least two threads")
    args.graphs = SUITES[args.suite]
    args.mode = "adaptive" if args.suite == "adaptive" else "auto"
    if not args.check:
        experiment(args)
    check(args.check or args.out, args)
