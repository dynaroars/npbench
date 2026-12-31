"""Measure solution quality and CPU consumption on one graph at a time."""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import random
import re
import resource
from statistics import median
import subprocess
import time

from benchmark import BUILD, SOLVERS, prepare, verify

GRAPHS = {
    "clique": ["brock400_1", "frb50-23-4", "frb59-26-5"],
    "coloring": ["DSJC1000.9", "queen15_15", "DSJR500.1c"],
}
FIELDS = ("problem graph sha256 seed threads mode budget_s value wall_s cpu_s imports witness").split()


def configurations(counts, seconds, adaptive=False):
    yield 1, "independent", seconds
    for count in counts:
        if count > 1:
            for mode in ("independent", "cooperative"):
                yield count, mode, seconds
            if adaptive:
                yield count, "adaptive", seconds
    if 8 in counts:
        # Approximate the core-second budget of eight parallel workers.
        yield 1, "independent", 8 * seconds


def cpu_time():
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    return usage.ru_utime + usage.ru_stime


def run(problem, graph, seed, count, mode, seconds):
    n, edges, path = graph
    cmd = [BUILD / SOLVERS[problem], path, "--time", str(seconds), "--seed", str(seed),
           "--threads", str(count), "--mode", mode]
    cpu = cpu_time()
    start = time.monotonic()
    proc = subprocess.run(cmd, capture_output=True, text=True, check=True, timeout=seconds + 5)
    elapsed = time.monotonic() - start
    cpu = cpu_time() - cpu
    imports = 0
    if count > 1:
        match = re.fullmatch(rf"workers={count} imports=(\d+)", proc.stderr.strip())
        if not match:
            raise ValueError(proc.stderr)
        imports = int(match[1])
    data = json.loads(proc.stdout)
    witness = data["vertices" if problem == "clique" else "colors"]
    value = verify(problem, n, edges, witness)
    if value != data["value"] or (mode == "independent" and imports):
        raise ValueError(f"incorrect trial for {cmd}")
    return value, round(elapsed, 5), round(cpu, 5), imports, json.dumps(witness, separators=(",", ":"))


def experiment(args):
    configs = list(configurations(args.threads, args.seconds, args.adaptive))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(FIELDS)
        for problem, names in GRAPHS.items():
            for name in names:
                graph = prepare(problem, name)
                digest = hashlib.sha256(graph[2].read_bytes()).hexdigest()
                for i in range(args.seeds):
                    seed = 1 + i * max(args.threads)
                    random.Random(name + str(seed)).shuffle(configs)
                    for count, mode, seconds in configs:
                        result = run(problem, graph, seed, count, mode, seconds)
                        writer.writerow((problem, name, digest, seed, count, mode, seconds, *result))
                        stream.flush()
                    print(name, seed, "checked", flush=True)


def check(args):
    configs = list(configurations(args.threads, args.seconds, args.adaptive))
    seeds = {1 + i * max(args.threads) for i in range(args.seeds)}
    with args.check.open() as stream:
        rows = list(csv.DictReader(stream))
    if len(rows) != len(configs) * len(seeds) * sum(map(len, GRAPHS.values())):
        raise ValueError("unexpected trial count, check --seeds, --seconds and --threads")
    print("graph", *(f"{t}/{m}/{s}s" for t, m, s in configs))
    for problem, names in GRAPHS.items():
        for name in names:
            n, edges, path = prepare(problem, name)
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            groups = {}
            for row in rows:
                if row["graph"] != name:
                    continue
                value = verify(problem, n, edges, json.loads(row["witness"]))
                if row["problem"] != problem or row["sha256"] != digest or value != int(row["value"]):
                    raise ValueError(name)
                key = int(row["threads"]), row["mode"], float(row["budget_s"])
                scores = groups.setdefault(key, {})
                seed = int(row["seed"])
                if not all(math.isfinite(float(row[f])) and float(row[f]) >= 0
                           for f in ("wall_s", "cpu_s")):
                    raise ValueError("invalid timing")
                if seed in scores or (key[1] == "independent" and int(row["imports"])):
                    raise ValueError(row)
                scores[seed] = value
            if groups.keys() != set(configs) or any(set(v) != seeds for v in groups.values()):
                raise ValueError(f"incomplete trials on {name}")
            print(name, *(median(groups[key].values()) for key in configs))
    for t, m, s in configs:
        trials = [row for row in rows if (int(row["threads"]), row["mode"],
                                          float(row["budget_s"])) == (t, m, s)]
        print(t, m, s, "median wall / CPU / imports",
              *(median(float(row[f]) for row in trials) for f in ("wall_s", "cpu_s", "imports")))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seconds", type=float, default=0.5)
    parser.add_argument("--threads", type=int, nargs="+", default=[1, 2, 4, 8, 16, 24])
    parser.add_argument("--seeds", type=int, default=3)
    parser.add_argument("--adaptive", action="store_true", help="also measure adaptive search")
    parser.add_argument("--out", type=Path, default=BUILD / "scaling.csv")
    parser.add_argument("--check", type=Path)
    args = parser.parse_args()
    if min(args.seconds, args.seeds, *args.threads) <= 0:
        parser.error("budgets and counts must be positive")
    if not math.isfinite(args.seconds) or len(set(args.threads)) != len(args.threads):
        parser.error("use a finite budget and distinct thread counts")
    if args.check:
        check(args)
    else:
        experiment(args)
