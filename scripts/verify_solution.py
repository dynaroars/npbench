#!/usr/bin/env python3
"""Task 21: an independent verifier for candidate solutions against a
hosted graph instance -- checks feasibility (is this actually a clique /
independent set / vertex cover / coloring?), not optimality.

Usage:
    python3 scripts/verify_solution.py <graph_file> <solution_file> \
        --problem clique|independent-set|vertex-cover|coloring

A `.sol` file (DIMACS-style `s cqu N` + `v idx` lines) or a plain text
file with one vertex-id (or "vertex:color" for coloring) per line are
both accepted.

Use --shift 1 to check a zero-based certificate against a one-based graph.
"""
import argparse
import json
import re
import sys

from parse_graph import load_graph_edges


def parse_candidate_vertices(path, problem=None):
    if str(path).endswith(".json"):
        with open(path) as stream:
            data = json.load(stream)
        objective = {"coloring": "graph-coloring", "clique": "maximum-clique",
                     "independent-set": "maximum-independent-set", "vertex-cover": "minimum-vertex-cover"}
        if not isinstance(data, dict) or data.get("problem") != objective.get(problem):
            raise ValueError("Wrong objective for JSON witness")
        values = data.get("assignment")
        if (not isinstance(values, list) or any(type(x) is not int for x in values)
                or len(set(values)) != data.get("value")):
            raise ValueError("Invalid JSON assignment or objective value")
        if problem == "coloring":
            return [], dict(enumerate(values, 1))
        if len(values) != len(set(values)):
            raise ValueError("Duplicate vertex")
        return values, {}
    vertices = []
    coloring = {}
    declared = None
    with open(path) as stream:
        for i, raw in enumerate(stream, 1):
            line = raw.strip()
            if not line or line.split()[0] == "c":
                continue
            if match := re.fullmatch(r"s\s+cqu\s+(\d+)", line):
                if declared is not None or vertices or coloring:
                    raise ValueError(f"Unexpected status at line {i}")
                declared = int(match[1])
            elif match := re.fullmatch(r"(?:v\s+)?(\d+)", line):
                vertices.append(int(match[1]))
            elif match := re.fullmatch(r"(\d+)\s*[:,]\s*(\d+)", line):
                vertex = int(match[1])
                if vertex in coloring:
                    raise ValueError(f"Duplicate assignment at line {i}")
                coloring[vertex] = int(match[2])
            else:
                raise ValueError(f"Malformed candidate at line {i}")
    if declared is not None and (coloring or declared != len(vertices)):
        raise ValueError("Invalid declared solution size")
    if len(set(vertices)) != len(vertices) or (vertices and coloring):
        raise ValueError("Duplicate IDs or mixed solution formats")
    return vertices, coloring


def is_clique(vertex_set, edges):
    vs = list(vertex_set)
    for i in range(len(vs)):
        for j in range(i + 1, len(vs)):
            if frozenset((vs[i], vs[j])) not in edges:
                return False, f"missing edge ({vs[i]}, {vs[j]})"
    return True, None


def is_independent_set(vertex_set, edges):
    vs = list(vertex_set)
    for i in range(len(vs)):
        for j in range(i + 1, len(vs)):
            if frozenset((vs[i], vs[j])) in edges:
                return False, f"forbidden edge ({vs[i]}, {vs[j]})"
    return True, None


def is_vertex_cover(vertex_set, edges):
    for e in edges:
        u, v = tuple(e)
        if u not in vertex_set and v not in vertex_set:
            return False, f"uncovered edge ({u}, {v})"
    return True, None


def is_proper_coloring(coloring, edges):
    for e in edges:
        u, v = tuple(e)
        if u not in coloring or v not in coloring:
            return False, "missing endpoint"
        if coloring[u] == coloring[v]:
            return False, f"edge ({u}, {v}) has both endpoints colored {coloring[u]}"
    return True, None


CHECKS = {
    "clique": is_clique,
    "independent-set": is_independent_set,
    "vertex-cover": is_vertex_cover,
}


def try_indexing(vertex_list, shift, num_vertices, edges, problem):
    shifted = {v + shift for v in vertex_list}
    if num_vertices is not None and (min(shifted, default=1) < 1 or max(shifted, default=0) > num_vertices):
        return None  # out of range under this indexing assumption -- not a plausible interpretation
    ok, reason = CHECKS[problem](shifted, edges)
    return {"shift": shift, "vertex_set": sorted(shifted), "size": len(shifted),
            "valid": ok, "reason": reason}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("graph_file")
    ap.add_argument("solution_file")
    ap.add_argument("--problem", required=True,
                     choices=["clique", "independent-set", "vertex-cover", "coloring"])
    ap.add_argument("--shift", type=int, default=0, choices=(-1,0,1), help="Add this offset to candidate vertex IDs")
    args = ap.parse_args()
    try:
        num_vertices, edges, _ = load_graph_edges(args.graph_file, strict=True)
        vertex_list, coloring = parse_candidate_vertices(args.solution_file, args.problem)
    except (ValueError, OSError) as error:
        ap.error(str(error))
    if args.shift:
        coloring = {v+args.shift:c for v,c in coloring.items()}

    if args.problem == "coloring":
        if not coloring:
            print("ERROR: --problem coloring requires 'vertex:color' lines in the solution file.",
                  file=sys.stderr)
            return 2
        if len(coloring) != num_vertices or min(coloring) != 1 or max(coloring) != num_vertices:
            print(f"INVALID: expected exactly vertices 1 through {num_vertices}")
            return 1
        ok, reason = is_proper_coloring(coloring, edges)
        num_colors = len(set(coloring.values()))
        print(f"vertices colored: {len(coloring)}, colors used: {num_colors}")
        print("VALID proper coloring" if ok else f"INVALID: {reason}")
        return 0 if ok else 1

    if not vertex_list:
        print("ERROR: no candidate vertices parsed from solution file.", file=sys.stderr)
        return 2

    result = try_indexing(vertex_list, args.shift, num_vertices, edges, args.problem)
    if result is None:
        ap.error("Vertex IDs outside the graph")
    if not result["valid"]:
        print(f"INVALID: {result['reason']}")
        return 1
    print(f"VALID {args.problem}, size={result['size']}, shift={args.shift}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
