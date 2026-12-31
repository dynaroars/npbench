"""Test whether AHEAD can match each archived five-second median color count."""
import argparse
import csv
from concurrent.futures import ProcessPoolExecutor
import hashlib
import json
import os
from pathlib import Path
from statistics import median
import time

from benchmark import BUILD, ROOT, SOLVERS, prepare, verify
from build_color_baseline import run_fixed
from challenge import GRAPHS


def targets(trials):
    with trials.open() as stream:
        rows = [row for row in csv.DictReader(stream)
                if row["solver"] in ("coloring", SOLVERS["coloring"]) and row["budget_s"] == "5"]
    return {name: median(int(row["value"]) for row in rows if row["graph"] == name)
            for name in GRAPHS["coloring"].split()}


def worker(job):
    cpu, name, k = job
    if cpu is not None:
        os.sched_setaffinity(0, {cpu})
    n, edges, path = prepare("coloring", name)
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    rows = []
    for seed in range(1, 4):
        start = time.monotonic()
        witness = run_fixed(path, 5, seed, k)
        elapsed = round(time.monotonic() - start, 4)
        if witness is not None and verify("coloring", n, edges, witness) > k:
            raise ValueError(name)
        rows.append((name, digest, seed, k, elapsed, json.dumps(witness)))
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trials", type=Path, default=ROOT / "reports/challenge.csv")
    parser.add_argument("--cpus", nargs="+", type=int)
    parser.add_argument("--out", type=Path, default=BUILD / "fixed.csv")
    args = parser.parse_args()
    cpus = args.cpus or [None]
    jobs = [(cpus[i % len(cpus)], name, k)
            for i, (name, k) in enumerate(targets(args.trials).items())]
    with ProcessPoolExecutor(len(cpus)) as pool, args.out.open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow("graph sha256 seed target elapsed_s witness".split())
        for rows in pool.map(worker, jobs):
            writer.writerows(rows)
