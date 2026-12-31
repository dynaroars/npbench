"""Reproduce feasible solutions for weighted inputs using cached originals."""

import argparse
import hashlib
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from on_demand import identifier

import npbench

OUTPUT = ROOT / "catalog/weighted-witnesses.json"


def path_tree(data, n, coordinates):
    values = list(map(int, data.split()))
    if coordinates:
        points = list(zip(values[::2], values[1::2]))
        if len(values) != 2 * n:
            raise ValueError("invalid coordinates")

        def cost(u, v):
            x, y = points[u]
            a, b = points[v]
            return round(math.hypot(x - a, y - b))
    else:
        if len(values) != n * (n - 1) // 2:
            raise ValueError("invalid cost matrix")

        def cost(u, v):
            hi, lo = max(u, v), min(u, v)
            return values[hi * (hi - 1) // 2 + lo]

    # A Hamiltonian path respects every archived SHRD degree limit.
    remaining = set(range(1, n))
    path = [0]
    while remaining:
        v = min(remaining, key=lambda v: (cost(path[-1], v), v))
        path.append(v)
        remaining.remove(v)
    if sorted(path) != list(range(n)):
        raise ValueError("invalid spanning path")
    return sum(cost(u, v) for u, v in zip(path, path[1:])), [u + 1 for u in path]


def cut(data, n):
    header, *lines = data.splitlines()
    edges = [tuple(map(int, line.split())) for line in lines]
    if list(map(int, header.split())) != [n, len(edges)]:
        raise ValueError("invalid cut graph")
    earlier = [[] for _ in range(n + 1)]
    for u, v, weight in edges:
        if not (1 <= u <= n and 1 <= v <= n and u != v):
            raise ValueError("invalid edge")
        earlier[max(u, v)].append((min(u, v), weight))
    side = set()
    for v in range(1, n + 1):
        if sum(-w if u in side else w for u, w in earlier[v]) > 0:
            side.add(v)
    return sum(w for u, v, w in edges if (u in side) != (v in side)), sorted(side)


def tour(path, n):
    import tsplib95

    problem = tsplib95.load(path)
    nodes = list(problem.get_nodes())
    if problem.node_coords:
        # Sweep narrow vertical strips in alternating directions.
        width = math.isqrt(n)
        nodes.sort(key=lambda v: problem.node_coords[v][0])
        order = []
        for start in range(0, n, width):
            order.extend(
                sorted(
                    nodes[start : start + width],
                    key=lambda v: problem.node_coords[v][1],
                    reverse=bool(start // width % 2),
                )
            )
    else:
        order = [nodes[0]]
        left = set(nodes[1:])
        while left:
            v = min(left, key=lambda v: (problem.get_weight(order[-1], v), v))
            order.append(v)
            left.remove(v)
    offset = 1 - min(nodes)
    assignment = [v + offset for v in order]
    if sorted(assignment) != list(range(1, n + 1)):
        raise ValueError("invalid tour")
    return problem.trace_tours([order])[0], assignment


def generate(download):
    items = {
        identifier(i): i
        for i in npbench._catalog("on-demand")
        if i["collection"] == "kplib"
    }
    for record in npbench.search():
        collection = record["collection"]
        if collection not in {"shrd-dcst", "kplib", "biqmac", "tsplib"}:
            continue
        key = record["id"]
        info = record["files"]
        path = Path(npbench.path(key)) if download else ROOT / info["path"]
        data = path.read_bytes()
        if hashlib.sha256(data).hexdigest() != info["sha256"]:
            raise ValueError(key)
        graph = record["graph"]
        n = graph.get("vertices_declared")
        if collection == "kplib":
            count, capacity, *pairs = map(int, data.split())
            assignment = items[key]["selected_items"]
            if (
                len(set(assignment)) != len(assignment)
                or not set(assignment) <= set(range(1, count + 1))
                or sum(pairs[2 * v - 1] for v in assignment) > capacity
            ):
                raise ValueError(key)
            value = sum(pairs[2 * v - 2] for v in assignment)
            if value != items[key]["optimum"]:
                raise ValueError(key)
            source = "NPBench dynamic programming"
        elif collection == "biqmac":
            value, assignment = cut(data, n)
            source = "NPBench greedy cut"
        elif collection == "tsplib":
            value, assignment = tour(path, n)
            source = "NPBench strip sweep or nearest neighbor"
        else:
            if graph["degree_bound"] < 2:
                raise ValueError(key)
            value, assignment = path_tree(
                data, n, graph["format_detail"] == "coordinates-2d"
            )
            source = "NPBench nearest-neighbor path"
            if graph["format_detail"] == "coordinates-2d":
                source += " (rounded Euclidean)"
        (problem,) = record["problem"]
        result = record["solution"]["results"][problem]
        if result["optimum"] is not None and (
            value > result["optimum"]
            if collection in {"biqmac", "kplib"}
            else value < result["optimum"]
        ):
            raise ValueError((key, value, result["optimum"]))
        yield (
            key,
            {
                "value": value,
                "assignment": assignment,
                "source": source,
                "sha256": info["sha256"],
                "problem": problem,
            },
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--download", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    records = dict(generate(args.download))
    output = (
        "{\n"
        + ",\n".join(
            json.dumps(k) + ":" + json.dumps(v, separators=(",", ":"))
            for k, v in sorted(records.items())
        )
        + "\n}\n"
    )
    if args.check:
        if OUTPUT.read_text() != output:
            parser.error("Stale weighted witnesses")
    else:
        OUTPUT.write_text(output)
    print(len(records), "weighted assignments")
