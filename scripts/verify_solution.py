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

Known historical quirk this tool handles explicitly rather than
silently: some DIMACS-era solution certificates are 0-indexed while the
graph files they describe are 1-indexed vertex sets (see clique.org's
own note about an "off-by-one error" in some Additional_cliques
comments). Rather than assume one convention, this tool tries the
candidate set as-is AND shifted by +1, and reports which (if either)
produces a feasible solution.
"""
import argparse
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parse_graph import load_graph_edges  # noqa: E402


def parse_candidate_vertices(path):
    """Parse a .sol-style file or a plain list into a set of vertex ids,
    or (for coloring) a dict vertex -> color."""
    vertices = []
    coloring = {}
    with open(path, "r", errors="replace") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("c"):
                continue
            if line.startswith("v"):
                parts = line.split()
                if len(parts) >= 2:
                    try:
                        vertices.append(int(parts[1]))
                    except ValueError:
                        pass
                continue
            if line.startswith("s"):
                continue
            m = re.match(r"^(\d+)\s*[:,]\s*(\d+)$", line)
            if m:
                coloring[int(m.group(1))] = int(m.group(2))
                continue
            m2 = re.match(r"^\d+$", line)
            if m2:
                vertices.append(int(line))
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
        if u in coloring and v in coloring and coloring[u] == coloring[v]:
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
    args = ap.parse_args()

    num_vertices, edges, self_loops = load_graph_edges(args.graph_file)
    vertex_list, coloring = parse_candidate_vertices(args.solution_file)

    if self_loops:
        print(f"NOTE: graph has {len(self_loops)} self-loop vertices; ignored for verification.",
              file=sys.stderr)

    if args.problem == "coloring":
        if not coloring:
            print("ERROR: --problem coloring requires 'vertex:color' lines in the solution file.",
                  file=sys.stderr)
            return 2
        if num_vertices is None or set(coloring) != set(range(1, num_vertices + 1)):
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

    results = []
    for shift in (0, 1, -1):
        r = try_indexing(vertex_list, shift, num_vertices, edges, args.problem)
        if r is not None:
            results.append(r)

    if not results:
        print("ERROR: candidate vertex ids are out of range for this graph "
              "under every indexing convention tried.", file=sys.stderr)
        return 2

    any_valid = False
    for r in results:
        label = {0: "as-is", 1: "+1 shifted", -1: "-1 shifted"}[r["shift"]]
        status = "VALID" if r["valid"] else f"INVALID ({r['reason']})"
        print(f"[{label}] size={r['size']} {args.problem}: {status}")
        any_valid = any_valid or r["valid"]

    if not any_valid:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
