"""Check archived runs and compare like configurations against sourced targets."""

import csv
import json
from collections import defaultdict
from itertools import combinations
from statistics import median

from graph_identity import adjacency
from results import CLIQUE, COLOR, ROOT, read

REPORTS = ROOT / "reports"
SOLVERS = {"clique": "cliquefox", "coloring": "colorbee"}


def trials():
    for path in sorted(REPORTS.rglob("*")):
        if path.suffix not in (".csv", ".jsonl"):
            continue
        with path.open() as stream:
            if path.suffix == ".csv":
                rows = csv.DictReader(stream)
                if "witness" not in rows.fieldnames:
                    continue
                first = 2
            else:
                rows, first = map(json.loads, stream), 1
            for line, r in enumerate(rows, first):
                if path.name == "ahead.csv":
                    continue  # Fixed-k feasibility experiment, including failed attempts.
                if isinstance(r["witness"], str):
                    r["witness"] = json.loads(r["witness"])
                r.setdefault("solver", SOLVERS[r["problem"]])
                r["solver"] = {
                    "clique": "cliquefox",
                    "coloring": "colorbee",
                    "thirdclique": "StableSolver",
                    "numvc": "NuMVC",
                }.get(r["solver"], r["solver"])
                r.update(file=str(path.relative_to(ROOT)), line=line)
                if path.suffix == ".jsonl":
                    external = path.stem.endswith("-external")
                    r["threads"] = 1 if external else len(r["cpus"])
                    r["mode"] = "independent" if external else "auto"
                yield r


def verify(p, rows, witness):
    if not witness or any(type(v) is not int for v in witness):
        raise ValueError("invalid witness")
    if p == CLIQUE:
        if not 1 <= min(witness) <= max(witness) < len(rows) or any(
            not rows[u][v] for u, v in combinations(sorted(witness), 2)
        ):
            raise ValueError("invalid clique")
        return len(witness)
    classes = defaultdict(list)
    for u, c in enumerate(witness, 1):
        classes[c].append(u)
    if len(witness) != len(rows) - 1 or any(
        rows[u][v] for vs in classes.values() for u, v in combinations(vs, 2)
    ):
        raise ValueError("invalid coloring")
    return len(classes)


def compare(rec, runs, rows):
    p, bks = rec["problem"], rec["bks"]
    choose = max if p == CLIQUE else min
    sign = 1 if p == CLIQUE else -1
    groups = defaultdict(list)
    for r in runs:
        value = verify(p, rows, r["witness"])
        if value != int(r["value"]) or (
            rec["optimum"] is not None and sign * (value - bks) > 0
        ):
            raise ValueError((r["file"], r["line"], value, bks))
        r["value"] = value
        threads = r.get("threads", 1)
        groups[
            r["file"], r["solver"], r["budget_s"], threads, r.get("mode", "")
        ].append(r)
    for (file, solver, budget, threads, mode), group in groups.items():
        best = choose(group, key=lambda r: r["value"])
        times = []
        for r in group:
            for point in r.get("improvements", []):
                if bks is not None and sign * (point["value"] - bks) >= 0:
                    if (
                        verify(p, rows, point["witness"]) != point["value"]
                        or not 0 <= point["elapsed_s"] <= r["elapsed_s"] + 0.0001
                    ):
                        raise ValueError("invalid target trace")
                    times.append(point["elapsed_s"])
                    break
        gap = sign * (bks - best["value"]) if bks is not None else None
        yield {
            "problem": p,
            "graph": rec["name"],
            "sha256": rec["identity"],
            "solver": solver,
            "mode": mode,
            "threads": threads,
            "budget_s": budget,
            "runs": len(group),
            "bks": bks,
            "best": best["value"],
            "median": median(r["value"] for r in group),
            "gap": gap,
            "hits": sum(sign * (r["value"] - bks) >= 0 for r in group)
            if bks is not None
            else None,
            "fastest_hit_s": min(times, default=None),
            "review": "candidate" if gap is not None and gap < 0 else "",
            "seed": best["seed"],
            "elapsed_s": best.get("elapsed_s", best.get("wall_s")),
            "file": file,
            "line": best["line"],
        }


def main():
    instances = {x["id"]: x for x in read("instances.json")}
    grouped = defaultdict(list)
    for r in trials():
        grouped[
            {"clique": CLIQUE, "coloring": COLOR}[r["problem"]], r["sha256"]
        ].append(r)
    output = []
    for rec in read("results.json"):
        runs = grouped.pop((rec["problem"], rec["identity"]), [])
        if runs:
            x = instances[rec["instances"][0]]
            g = x["graph"]
            rows = adjacency(
                ROOT / x["files"]["path"],
                g["vertices_declared"],
                g["unique_undirected_edges"],
            )
            output.extend(compare(rec, runs, rows))
    if grouped:
        raise ValueError(list(grouped))
    with (REPORTS / "comparisons.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, output[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(output)
    print(sum(r["runs"] for r in output), "verified trials in", len(output), "groups")


if __name__ == "__main__":
    main()
