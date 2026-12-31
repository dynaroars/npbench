"""Task 11/31: build the compact client-side search index from the
canonical catalog (catalog/instances.json) for the new static search UI
under search/. Pure static JSON output — no server, no database."""

import json
import os
import sys

from results import result_credits, result_summary

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    with open(os.path.join(ROOT, "catalog", "instances.json")) as f:
        instances = json.load(f)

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
                    "optimal": optimal,
                    "solver": solver,
                    "proof": proof,
                    "status": row["status"],
                }

    compact = []
    for inst in instances:
        graph = inst["graph"]
        compact.append(
            {
                "id": inst["id"],
                "name": inst["name"],
                "filename": inst["filename"],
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
