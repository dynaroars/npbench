"""Task 11/31: build the compact client-side search index from the
canonical catalog (catalog/instances.json) for the new static search UI
under search/. Pure static JSON output — no server, no database."""

import csv
import json
import os
import sys
from collections import defaultdict

from graph_identity import adjacency
from results import ROOT, read, result_credits, result_summary


def main():
    with open(os.path.join(ROOT, "catalog", "instances.json")) as f:
        instances = json.load(f)

    graphs = read("graph-resources.json")
    baselines = read("baselines.json")
    weighted = read("weighted-witnesses.json")
    trials = defaultdict(list)
    with open(os.path.join(ROOT, "reports", "comparisons.csv")) as stream:
        for row in csv.DictReader(stream):
            trials[row["sha256"]].append(row)
    hits = {
        (t["sha256"], t["problem"]): int(t["hits"])
        for group in trials.values()
        for t in group
        if t["solver"] in {"cliquefox", "colorbee"}
        and t["runs"] == "5"
        and t["file"] in {"reports/clique-trials.csv", "reports/coloring-trials.csv"}
        and t["threads"] == t["budget_s"] == "1"
        and t["hits"]
    }
    summaries = {}
    with open(os.path.join(ROOT, "catalog", "results.json")) as f:
        for row in json.load(f):
            if not row["history"]:
                continue
            best, bound, gap, optimal = result_summary(row)
            solver, proof = result_credits(row)
            for instance in row["instances"]:
                summaries[instance, row["problem"]] = {
                    "bks": best,
                    "bound": bound,
                    "gap": gap,
                    "hits": hits.get((row["identity"], row["problem"])),
                    "year": max(
                        (h.get("year") or 0 for h in row["history"]), default=0
                    ),
                    "optimal": optimal,
                    "solver": solver,
                    "proof": proof,
                    "status": row["status"],
                }

    compact = []
    previews = {}
    for inst in instances:
        graph = inst["graph"]
        features = graphs.get(inst["id"], {})
        solution = weighted.get(inst["id"])
        if (
            features
            and features["vertices"] <= 50
            and features["identity"] not in previews
        ):
            matrix = adjacency(
                ROOT / inst["files"]["path"], features["vertices"], features["edges"]
            )
            previews[features["identity"]] = [
                [u, v]
                for u, row in enumerate(matrix)
                for v, adjacent in enumerate(row)
                if adjacent
            ]
        compact.append(
            {
                "id": inst["id"],
                "name": inst["name"],
                "filename": inst["filename"],
                "sha256": inst["files"]["sha256"],
                "features": {k: v for k, v in features.items() if k != "witnesses"},
                "weighted": solution["value"] if solution else None,
                "verified": {
                    p: w["value"] for p, w in features.get("witnesses", {}).items()
                },
                "baselines": {
                    p: w["value"] for p, w in baselines.get(inst["id"], {}).items()
                },
                "problem": inst["problem"],
                "collection": inst["collection"],
                "family": inst["family"],
                "size": graph.get("items", graph.get("vertices_declared")),
                "results": {
                    problem: summaries[inst["id"], problem]
                    for problem in inst["problem"]
                    if (inst["id"], problem) in summaries
                },
            }
        )

    out_dir = os.path.join(ROOT, "search", "assets")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "trials.json"), "w") as stream:
        json.dump(trials, stream, separators=(",", ":"))
    with open(os.path.join(out_dir, "previews.json"), "w") as stream:
        json.dump(previews, stream, separators=(",", ":"))
    out_path = os.path.join(out_dir, "search-index.json")
    with open(out_path, "w") as f:
        json.dump(compact, f, separators=(",", ":"))

    with open(os.path.join(ROOT, "catalog", "collections.json")) as f:
        collections = json.load(f)
    with open(os.path.join(ROOT, "catalog", "problems.json")) as f:
        problems = json.load(f)
    with open(os.path.join(ROOT, "catalog", "families.json")) as f:
        families = json.load(f)

    stats = {
        "instance_count": len(compact),
        "problem_count": len(problems),
        "family_count": len(families),
        "collection_count": len(collections),
    }
    with open(os.path.join(out_dir, "stats.json"), "w") as f:
        json.dump(stats, f)

    with open(os.path.join(out_dir, "facets.json"), "w") as f:
        json.dump(
            {
                "problems": sorted(p["id"] for p in problems),
                "collections": {c["id"]: c["name"] for c in collections},
                "citations": {c["id"]: c.get("citation") for c in collections},
                "familyNames": {f["id"]: f["name"] for f in families},
                "families": sorted({i["family"] for i in compact if i["family"]}),
            },
            f,
        )

    print(
        f"Wrote {out_path} ({len(compact)} instances) and facets/stats.",
        file=sys.stderr,
    )


if __name__ == "__main__":
    main()
