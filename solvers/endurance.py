"""Run and recheck the longer, paired heuristic comparisons on Linux."""
import argparse
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
import hashlib
import json
import math
import os
from pathlib import Path
from statistics import median

from benchmark import BASE, BUILD, SOLVERS, prepare, run, verify

# Seconds, workers per solver, number of seed groups, clique and coloring instances.
SUITES = {
    "minute": (60, 4, 3, "frb59-26-3", "DSJC1000.5"),
    "five": (300, 4, 1, "C2000.9", "wap04a"),
    "thirty": (1800, 2, 1, "frb100-40", "DSJC1000.9"),
}
VARIANTS = ("external", "previous", "auto")


def solver_name(problem, variant):
    if variant == "external":
        return BASE[problem]
    return ("pre-budget/" if variant == "previous" else "") + SOLVERS[problem]


def verify_result(problem, graph, row, traced):
    n, edges, _ = graph
    elapsed = row["elapsed_s"]
    if not math.isfinite(elapsed) or elapsed <= 0:
        raise ValueError("invalid elapsed time")
    if verify(problem, n, edges, row["witness"]) != row["value"]:
        raise ValueError("objective does not match the final solution")
    history = row["improvements"]
    if bool(history) != traced:
        raise ValueError("missing or unexpected history")
    last_time, last_value = 0, None
    for point in history:
        value = verify(problem, n, edges, point["witness"])
        if value != point["value"] or not last_time <= point["elapsed_s"] <= elapsed + 0.0001:
            raise ValueError("invalid solution or timestamp in history")
        if last_value is not None and (value <= last_value if problem == "clique" else value >= last_value):
            raise ValueError("history must strictly improve")
        last_time, last_value = point["elapsed_s"], value
    if traced:
        last = history[-1]["witness"]
        if problem == "clique":
            last = sorted(last)
        if last_value != row["value"] or last != row["witness"]:
            raise ValueError("history disagrees with the final solution")


def worker(job):
    suite, variant, problem, name, cpus = job
    seconds, width, repeats, *_ = SUITES[suite]
    os.sched_setaffinity(0, cpus)
    solver = solver_name(problem, variant)
    graph = prepare(problem, name)
    digest = hashlib.sha256(graph[2].read_bytes()).hexdigest()
    print(name, variant, cpus, "ready", flush=True)
    rows = []
    with ThreadPoolExecutor(width) as pool:
        for i in range(repeats):
            seed = 1 + i * width
            trace = []
            if variant == "external":
                jobs = [pool.submit(run, problem, graph, solver, seconds, seed + j) for j in range(width)]
                results = [job.result() for job in jobs]
            elif variant == "auto":
                path = BUILD / f"{name}-{seed}.trace"
                with path.open("w") as logfile:
                    results = [run(problem, graph, solver, seconds, seed, threads=width, mode="auto",
                                   trace_file=logfile)]
                trace = [json.loads(line) for line in path.read_text().splitlines() if line.startswith("{")]
            else:
                results = [run(problem, graph, solver, seconds, seed, threads=width, mode="auto")]
            for j, (value, wall, witness) in enumerate(results):
                rows.append(dict(graph=name, problem=problem, sha256=digest, cpus=cpus,
                                 solver=solver, seed=seed + j, budget_s=seconds, elapsed_s=wall,
                                 value=value, witness=witness, improvements=trace))
                verify_result(problem, graph, rows[-1], variant == "auto")
            print(name, solver, seed, [r[0] for r in results], flush=True)
    return rows


def experiment(args):
    _, width, _, clique, coloring = SUITES[args.suite]
    cpus = args.cpus or sorted(os.sched_getaffinity(0))[:2 * width]
    if len(cpus) != 2 * width or len(set(cpus)) != len(cpus) or not set(cpus) <= os.sched_getaffinity(0):
        raise ValueError(f"supply {2 * width} distinct available CPUs")
    jobs = [(args.suite, args.variant, "clique", clique, cpus[:width]),
            (args.suite, args.variant, "coloring", coloring, cpus[width:])]
    args.out.mkdir(parents=True, exist_ok=True)
    path = args.out / f"{args.suite}-{args.variant}.jsonl"
    with ProcessPoolExecutor(2) as pool:
        batches = list(pool.map(worker, jobs))
    with path.open("w") as stream:
        for batch in batches:
            for row in batch:
                print(json.dumps(row, separators=(",", ":")), file=stream)


def check(suite, directory, previous):
    seconds, width, repeats, clique, coloring = SUITES[suite]
    variants = VARIANTS if previous else ("external", "auto")
    rows = {}
    for variant in variants:
        with (directory / f"{suite}-{variant}.jsonl").open() as stream:
            for line in stream:
                row = json.loads(line)
                key = variant, row["graph"], row["seed"]
                if key in rows:
                    raise ValueError(f"duplicate trial {key}")
                rows[key] = row
    for problem, name in (("clique", clique), ("coloring", coloring)):
        graph = prepare(problem, name)
        digest = hashlib.sha256(graph[2].read_bytes()).hexdigest()
        take = max if problem == "clique" else min
        for variant in variants:
            scores, placements, best_times = [], set(), []
            count = width if variant == "external" else 1
            for i in range(repeats):
                batch = []
                for j in range(count):
                    key = variant, name, 1 + i * width + j
                    if key not in rows:
                        raise ValueError(f"missing trial {key}")
                    row = rows.pop(key)
                    if (row["solver"] != solver_name(problem, variant) or row["problem"] != problem
                            or row["budget_s"] != seconds or row["sha256"] != digest
                            or len(row["cpus"]) != width or len(set(row["cpus"])) != width):
                        raise ValueError(f"inconsistent metadata for {key}")
                    placements.add(tuple(row["cpus"]))
                    verify_result(problem, graph, row, variant == "auto")
                    batch.append(row["value"])
                    if variant == "auto":
                        best_times.append(round(row["improvements"][-1]["elapsed_s"], 3))
                scores.append(take(batch))
            if len(placements) != 1:
                raise ValueError(f"inconsistent placement for {name}")
            print(name, variant, scores, "median", median(scores),
                  f"seconds to best {best_times}" if best_times else "")
        del graph
    if rows:
        raise ValueError("unexpected trials")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("suite", choices=SUITES)
    parser.add_argument("variant", choices=VARIANTS, nargs="?")
    parser.add_argument("--out", type=Path, default=BUILD / "endurance")
    parser.add_argument("--cpus", nargs="+", type=int)
    parser.add_argument("--check", type=Path, help="verify this directory offline")
    parser.add_argument("--previous", action="store_true", help="also check the previous binaries' results")
    args = parser.parse_args()
    if args.check and not args.variant:
        check(args.suite, args.check, args.previous)
    elif args.variant and not args.check and not args.previous:
        experiment(args)
    else:
        parser.error("specify a variant to run, or --check DIRECTORY [--previous] to verify")
