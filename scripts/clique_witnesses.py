#!/usr/bin/env python3
"""Verify local DIMACS clique certificates and write their lower bounds.

Run ``python3 scripts/clique_witnesses.py`` to regenerate the JSON catalog.
Run ``python3 scripts/clique_witnesses.py --check`` to check it for drift.
Only a verified clique proves a lower bound; a certificate's claim of
optimality does not prove an upper bound.
"""

import argparse
import hashlib
import json
import sys
from pathlib import Path

from parse_graph import load_binary_edges, parse_binary_dimacs


ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "instances/clique/DIMACS_FTP"
OUTPUT = ROOT / "catalog/clique-witnesses.json"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def relative(path):
    return path.relative_to(ROOT).as_posix()


def parse_certificate(path):
    declared = None
    vertices = []
    errors = []
    for number, raw in enumerate(path.read_text(errors="replace").splitlines(), 1):
        fields = raw.split()
        if not fields or fields[0] == "c":
            continue
        if fields[0] == "s":
            if len(fields) != 3 or fields[1] != "cqu" or not fields[2].isdigit() or declared is not None:
                errors.append(f"line {number}: invalid or duplicate status")
            else:
                declared = int(fields[2])
        elif fields[0] == "v":
            if len(fields) != 2 or not fields[1].isdigit():
                errors.append(f"line {number}: invalid vertex")
            else:
                vertices.append(int(fields[1]))
        else:
            errors.append(f"line {number}: unexpected record")
    if declared is None:
        errors.append("missing s cqu status")
    if declared != len(vertices):
        errors.append("declared size differs from vertex record count")
    if len(vertices) != len(set(vertices)):
        errors.append("duplicate vertex")
    return declared, vertices, errors


def verify_one(path, instance_ids):
    graph = SOURCE / (path.stem + ".clq.b")
    declared, vertices, errors = parse_certificate(path)
    item = {
        "certificate": relative(path),
        "certificate_sha256": digest(path),
        "graph": relative(graph) if graph.exists() else None,
        "graph_sha256": digest(graph) if graph.exists() else None,
        "instance_id": instance_ids.get(relative(graph)),
        "declared_size": declared,
        "vertex_records": len(vertices),
        "verified": False,
        "lower_bound": None,
        "upper_bound": None,
        "vertex_id_shift": None,
        "vertices": None,
        "pairs_checked": None,
        "issues": errors,
    }
    if not graph.exists():
        item["issues"].append("matching local graph is missing")
        return item
    if errors:
        return item
    facts = parse_binary_dimacs(str(graph))
    if (facts.get("error") or facts["declared_vertices"] is None
            or facts["actual_body_bytes"] != facts["expected_body_bytes"]):
        item["issues"].append("invalid or truncated binary graph")
        return item
    count, edges, _ = load_binary_edges(str(graph))
    if count != facts["declared_vertices"] or len(edges) != facts["decoded_undirected_edges"]:
        item["issues"].append("binary graph decoders disagree")
        return item
    # These archived certificates number vertices from zero, while the
    # local DIMACS binary decoder numbers them from one. Check both.
    for shift in (0, 1):
        candidate = sorted(vertex + shift for vertex in vertices)
        if not all(1 <= vertex <= count for vertex in candidate):
            continue
        if all(frozenset((u, v)) in edges
               for index, u in enumerate(candidate)
               for v in candidate[index + 1:]):
            item.update(verified=True, lower_bound=len(candidate),
                        vertex_id_shift=shift, vertices=candidate,
                        pairs_checked=len(candidate) * (len(candidate) - 1) // 2)
            return item
    item["issues"].append("no valid clique under zero or one based indexing")
    return item


def generate():
    instances = json.loads((ROOT / "catalog/instances.json").read_text())
    instance_ids = {row["files"]["path"]: row["id"] for row in instances}
    witnesses = [verify_one(path, instance_ids)
                 for path in sorted((SOURCE / "SOLUTIONS").glob("*.sol"))]
    return {
        "schema_version": 1,
        "meaning": "Verified cliques establish lower bounds only; optimality claims in certificates are not upper-bound proofs.",
        "witnesses": witnesses,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail if the saved catalog differs")
    args = parser.parse_args()
    rendered = json.dumps(generate(), indent=2, ensure_ascii=False) + "\n"
    if args.check:
        if not OUTPUT.exists() or OUTPUT.read_text() != rendered:
            print(f"{relative(OUTPUT)} is missing or out of date", file=sys.stderr)
            return 1
    else:
        OUTPUT.write_text(rendered)
    data = json.loads(rendered)["witnesses"]
    print(f"{sum(row['verified'] for row in data)}/{len(data)} certificates verified")
    return 0


if __name__ == "__main__":
    sys.exit(main())
