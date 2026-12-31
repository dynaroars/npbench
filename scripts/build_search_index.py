#!/usr/bin/env python3
"""Task 11/31: build the compact client-side search index from the
canonical catalog (catalog/instances.json) for the new static search UI
under search/. Pure static JSON output — no server, no database."""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    with open(os.path.join(ROOT, "catalog", "instances.json")) as f:
        instances = json.load(f)

    compact = []
    for inst in instances:
        graph = inst.get("graph", {})
        legacy = (inst.get("solution") or {}).get("legacy")
        compact.append({
            "id": inst["id"],
            "name": inst["name"],
            "filename": inst["filename"],
            "problem": inst["problem"],
            "collection": inst["collection"],
            "family": inst["family"],
            "vertices": graph.get("vertices_declared"),
            "edges": graph.get("edges_declared") or graph.get("unique_undirected_edges"),
            "format": inst["format"]["variant"],
            "status": (inst.get("solution") or {}).get("status"),
            "bks": ", ".join(f"{k} {v['bks']}" if len(inst['problem']) > 1 else str(v['bks'])
                              for k, v in inst['solution'].get('results', {}).items() if v['bks'] is not None),
            "legacy_value": legacy["raw"] if legacy else None,
            "issues": inst.get("issues", []),
            "path": inst["files"]["path"],
        })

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
        json.dump({
            "problems": sorted(p["id"] for p in problems),
            "collections": sorted(c["id"] for c in collections),
            "families": sorted(fa["id"] for fa in families),
        }, f)

    print(f"Wrote {out_path} ({len(compact)} instances) and facets/stats.", file=sys.stderr)


if __name__ == "__main__":
    main()
