#!/usr/bin/env python3
"""Parser for the Degree-Constrained Spanning Tree instance formats under
instances/spanning_tree/. These are dense edge-weight formats (not DIMACS
sparse-edge-list), so they need their own parser (see
reports/catalog-migration.md's "known gaps" note).

Three sub-formats, per instances/spanning_tree/SHRD-Graphs/README and
direct inspection:

- `crd*`  (SHRD-Graphs): 2D point coordinates, 2 numbers per point ->
  n = word_count / 2. Distances are implicitly Euclidean.
- `sym*`/`shrd*`/`str*` (SHRD-Graphs): 1/2 of the symmetric cost matrix
  (strict lower triangle, i=1..n, j=1..i-1) flattened -> n solves
  n(n-1)/2 = word_count.
- IEEE-Graphs (`R*`, `m*`, `zhou*`): full n x n distance matrix,
  row-major, diagonal holds a large sentinel value -> n = sqrt(word_count).

All of these describe a complete graph on n vertices (weighted, no
declared vertex/edge header the way DIMACS files have one) -- edges are
implicitly all n(n-1)/2 pairs.
"""
import math
import os


def _word_count(path):
    with open(path, "r", errors="replace") as f:
        return len(f.read().split())


def parse_coordinates(path):
    w = _word_count(path)
    n = w / 2
    ok = n.is_integer()
    return {"format": "coordinates-2d", "vertices": int(n) if ok else None,
            "word_count": w, "consistent": ok}


def parse_triangular_matrix(path):
    w = _word_count(path)
    n = (1 + math.sqrt(1 + 8 * w)) / 2
    ok = abs(n - round(n)) < 1e-6
    n = round(n) if ok else None
    return {"format": "triangular-distance-matrix", "vertices": n,
            "word_count": w, "consistent": ok}


def parse_dense_matrix(path):
    w = _word_count(path)
    n = math.sqrt(w)
    ok = abs(n - round(n)) < 1e-6
    n = round(n) if ok else None
    return {"format": "dense-distance-matrix", "vertices": n,
            "word_count": w, "consistent": ok}


def parse_dcst_file(path):
    name = os.path.basename(path)
    if "SHRD-Graphs" in path:
        if name.startswith("crd"):
            return parse_coordinates(path)
        if name.startswith(("sym", "shrd", "str")):
            return parse_triangular_matrix(path)
        return None  # docs/generators (README, *.c, bestSolutions.txt)
    if "IEEE-Graphs" in path:
        return parse_dense_matrix(path)
    return None
