"""Recheck saved witnesses and summarize paired trials without rerunning the solvers."""
from collections import Counter, defaultdict
import csv
import hashlib
import json
from statistics import median

from benchmark import BASE, ROOT, SUITES, prepare, verify
from challenge import GRAPHS


def main():
    catalog = json.loads((ROOT / "catalog/instances.json").read_text())
    for problem, baseline in BASE.items():
        groups = defaultdict(list)
        with (ROOT / f"reports/{problem}-trials.csv").open() as stream:
            for row in csv.DictReader(stream):
                groups[row["split"], row["graph"]].append(row)
        for split, names in SUITES[problem].items():
            counts = Counter()
            print(problem, split, "median scores (ours, baseline)")
            for name in names.split():
                n, edges, path = prepare(problem, name)
                digest = hashlib.sha256(path.read_bytes()).hexdigest()
                scores = {problem: {}, baseline: {}}
                targets = set()
                for inst in catalog:
                    if inst["graph"].get("normalized_sha256") != digest or ("maximum-clique" if problem == "clique"
                                                else "graph-coloring") not in inst["problem"]:
                        continue
                    objective = "maximum-clique" if problem == "clique" else "graph-coloring"
                    target = inst["solution"].get("results", {}).get(objective, {}).get("optimum")
                    if target is not None:
                        targets.add(target)
                if len(targets) > 1:
                    raise ValueError(f"conflicting targets on {name}")
                for row in groups.pop((split, name)):
                    solver, seed = row["solver"], int(row["seed"])
                    value = verify(problem, n, edges, json.loads(row["witness"]))
                    if (row["problem"] != problem or row["sha256"] != digest
                            or int(row["value"]) != value or seed in scores[solver]
                            or row["budget_s"] != "1"):
                        raise ValueError(f"incorrect trial record for {name}")
                    scores[solver][seed] = value
                    if targets:
                        counts[solver] += value in targets
                        counts["targets"] += solver == problem
                if any(set(runs) != set(range(1, 6)) for runs in scores.values()):
                    raise ValueError(f"incomplete trials for {name}")
                ours, theirs = (median(runs.values()) for runs in scores.values())
                diff = (ours - theirs) * (1 if problem == "clique" else -1)
                counts["tie" if not diff else "win" if diff > 0 else "loss"] += 1
                print(name, ours, theirs)
            print(dict(counts))
        if groups:
            raise ValueError("unexpected trials")


def check_challenge():
    rows = defaultdict(dict)
    for filename in ("challenge.csv", "ahead.csv"):
        with (ROOT / "reports" / filename).open() as stream:
            for row in csv.DictReader(stream):
                key = (row.get("solver", "AHEAD"), int(row.get("budget_s", 5)), int(row["seed"]))
                group = rows[row["graph"]]
                if key in group:
                    raise ValueError(f"duplicate trial {key}")
                group[key] = row
    for problem, names in GRAPHS.items():
        opponents = [problem + "-v1", BASE[problem]]
        if problem == "clique":
            opponents.append("thirdclique")
        results = defaultdict(Counter)
        for name in names.split():
            n, edges, path = prepare(problem, name)
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            group = rows.pop(name)
            for seconds in (1, 5):
                scores = {}
                for solver in [problem] + opponents:
                    runs = []
                    for seed in range(1, 4):
                        trial = group.pop((solver, seconds, seed))
                        value = verify(problem, n, edges, json.loads(trial["witness"]))
                        if (trial["sha256"] != digest or trial["problem"] != problem
                                or value != int(trial["value"])):
                            raise ValueError(f"incorrect result on {name}")
                        runs.append(value)
                    scores[solver] = median(runs)
                print(name, seconds, scores)
                for solver in opponents:
                    diff = (scores[problem] - scores[solver]) * (1 if problem == "clique" else -1)
                    results[solver, seconds]["tie" if not diff else "win" if diff > 0 else "loss"] += 1
                if seconds == 5 and problem == "coloring":
                    for seed in range(1, 4):
                        trial = group.pop(("AHEAD", seconds, seed))
                        target = scores[problem]
                        if trial["sha256"] != digest or int(trial["target"]) != target:
                            raise ValueError(f"incorrect AHEAD target on {name}")
                        witness = json.loads(trial["witness"])
                        if witness is not None and verify(problem, n, edges, witness) > target:
                            raise ValueError(f"incorrect AHEAD coloring on {name}")
                        results["AHEAD", seconds]["hit" if witness is not None else "miss"] += 1
            if group:
                raise ValueError(f"unexpected trial on {name}")
        for key, counts in results.items():
            print(key, counts)
    if rows:
        raise ValueError("unexpected challenge graphs")


if __name__ == "__main__":
    main()
    check_challenge()
